import bpy,bmesh,numpy as np
from mathutils import Vector
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,dijkstra
A=np.array
def arr(o):
    me=o.data;n=len(me.vertices);co=np.zeros(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);E=np.zeros(len(me.edges)*2,int);me.edges.foreach_get('vertices',E);return co,E.reshape(-1,2)
def color(o):
    me=o.data;im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
    L=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',L);uv=np.zeros(len(L)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2);t=uv.reshape(-1,3,2);uv=(t*.8+t.mean(1,keepdims=True)*.2).reshape(-1,2)
    c=px[(uv[:,1]*h).astype(int)%h,(uv[:,0]*w).astype(int)%w,:3];n=len(me.vertices);col=np.zeros((n,3));k=np.bincount(L,minlength=n)
    for i in range(3):col[:,i]=np.bincount(L,c[:,i],n)/np.maximum(k,1)
    return col
def graph(co,E,pen=None):
    L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1)
    if pen is not None:L=L*pen
    return coo_matrix((L,(E[:,0],E[:,1])),(len(co),len(co))).tocsr()
def comps(E,m):
    e=E[m[E[:,0]]&m[E[:,1]]];return cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(m),len(m))),False)[1]
def corta(o,a,b,liso=6):
    """separa o conjunto de vertices a do conjunto b: apaga as faces mistas e tampa os dois lados"""
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();uvl=bm.loops.layers.uv.active
    kill=[f for f in bm.faces if any(a[v.index] for v in f.verts) and any(b[v.index] for v in f.verts)];nk=len(kill)
    old={e for e in bm.edges if len(e.link_faces)==1};bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]:bm.edges.remove(e)
    bd=[e for e in bm.edges if len(e.link_faces)==1 and e not in old];nt=tampa(bm,uvl,bd,liso)
    for v in [v for v in bm.verts if not v.link_faces]:bm.verts.remove(v)
    bm.to_mesh(o.data);bm.free();print('corte: faces',nk,'tampas',nt)
def tampa(bm,uvl,bd,liso=6,bico=None):
    seen=set();nt=0;S=set(bd)
    for e0 in bd:
        if e0 in seen:continue
        st=[e0];seen.add(e0);lp=[]
        while st:
            e=st.pop();lp.append(e)
            for v in e.verts:
                for g in v.link_edges:
                    if g not in seen and g in S:seen.add(g);st.append(g)
        nb={}
        for e in lp:
            p,q=e.verts;nb.setdefault(p,[]).append(q);nb.setdefault(q,[]).append(p)
        for _ in range(liso):
            nw={v:v.co*.5+sum((q.co for q in g),v.co*0)/len(g)*.5 for v,g in nb.items()}
            for v,p in nw.items():v.co=p
        if len(lp)<3:continue
        c=sum((v.co for v in nb),Vector())/len(nb);d=bico(c,list(nb)) if bico else Vector()
        vc=bm.verts.new(c+d);l0=lp[0].link_loops[0][uvl].uv.copy();nt+=1
        for e in lp:
            l=e.link_loops[0];f=bm.faces.new((l.link_loop_next.vert,l.vert,vc));f.smooth=True;f.material_index=0
            u=(l.link_loop_next[uvl].uv.copy(),l[uvl].uv.copy())
            for q,w in zip(f.loops,(u[0],u[1],(u[0]+u[1])/2)):q[uvl].uv=w
    return nt
def seg(p,a,b):
    d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1),t
def rotula(co,E,seeds,pen=None):
    G=graph(co,E,pen);K=list(seeds);D=np.stack([dijkstra(G,False,np.where(seeds[k])[0],min_only=True) if seeds[k].any() else np.full(len(co),np.inf) for k in K]);l=D.argmin(0);bad=np.isinf(D.min(0))
    if bad.any():
        from scipy.spatial import cKDTree
        l[bad]=l[~bad][cKDTree(co[~bad]).query(co[bad])[1]]
    return K,l,D
def limpa(E,W,rig=None,mn=25):
    n=len(W)
    for _ in range(4):
        dm=W.argmax(1);e=E[dm[E[:,0]]==dm[E[:,1]]];l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1];sz=np.bincount(l);cr=E[l[E[:,0]]!=l[E[:,1]]];cr=np.r_[cr,cr[:,::-1]];k=0
        for c in np.where(sz<mn)[0]:
            q=cr[l[cr[:,0]]==c]
            if len(q):
                b=max(q[:,1],key=lambda v:sz[l[v]])
                if sz[l[b]]>sz[c]:W[l==c]=W[b];k+=1
        if not k:break
    return W
def suaviza(E,W,it,rig):
    n=len(W);M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();M=diags(1/np.maximum(A(M.sum(1)).ravel(),1))@M
    it=np.broadcast_to(it,(n,))
    for k in range(int(it.max())):
        N=.5*W+.5*(M@W);h=rig|(it<=k);N[h]=W[h];W=N
    return W
def quatro(W):
    W=W.copy();np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W[W<.015]=0;return W/W.sum(1)[:,None]
def monta(o,B,W,BN,nome,saida):
    o.parent=None;o.modifiers.clear();o.vertex_groups.clear()
    for k in list(bpy.data.objects):
        if k is not o:bpy.data.objects.remove(k)
    for a in list(bpy.data.armatures):bpy.data.armatures.remove(a)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    ar=bpy.data.armatures.new(nome+'_Rig');rg=bpy.data.objects.new(nome+'_Rig',ar);bpy.context.scene.collection.objects.link(rg)
    bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
    for n,p,h,t in B:
        e=ar.edit_bones.new(n);e.head=h;e.tail=t
        if p:e.parent=ar.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for j,n in enumerate(BN):
        vg=o.vertex_groups.new(name=n)
        for i in np.where(W[:,j]>0)[0]:vg.add([int(i)],float(W[i,j]),'REPLACE')
    o.name=o.data.name=nome;o.parent=rg;o.modifiers.new('Armature','ARMATURE').object=rg
    for p in o.data.polygons:p.use_smooth=True
    print('validate',o.data.validate(verbose=False),len(o.data.vertices),'v',len(o.data.polygons),'t');bpy.ops.wm.save_as_mainfile(filepath=saida)
def pose_teste(rg,P):
    from mathutils import Euler
    for b in rg.pose.bones:b.matrix_basis.identity()
