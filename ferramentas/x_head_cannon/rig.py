# separa as pecas nas juntas, fecha as tampas, pesos rigidos: a.blend -> rig.blend
import bpy,bmesh,numpy as np,sys
from collections import Counter
bpy.ops.wm.open_mainfile(filepath='a.blend')
NZ=np.load('a.npz');COL=NZ['col'];o=[x for x in bpy.data.objects if x.type=='MESH'][0];me=o.data;A=np.array
co=A([v.co for v in me.vertices]);E=A([e.vertices[:] for e in me.edges]);n=len(co)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def comps(mask):
    p=np.arange(n)
    def f(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for a,b in E:
        if mask[a] and mask[b]:
            a,b=f(a),f(b)
            if a!=b:p[a]=b
    l=A([f(i) if mask[i] else -1 for i in range(n)]);return l
BN=['Root','Body','Head','Ball','Cannon.L','Cannon.R','UpperArm.L','UpperArm.R','Forearm.L','Forearm.R'];ix={b:i for i,b in enumerate(BN)}
lab=np.full(n,ix['Body']);hose={};info={}
P=dict(elb=A([.318,.035,.335]),sh=A([.225,.070,.455]),ball=A([0,-.055,.315]),neck=A([0,-.02,.50]))
for s,q in(('L',1),('R',-1)):
    c=co*[q,1,1];x,y,z=c.T
    # canhao
    v6=NZ['cn'+s];piv=v6[:3]*[q,1,1];ax=v6[3:]*[q,1,1]
    t=(c-piv)@ax;r=np.linalg.norm(c-piv-t[:,None]*ax,axis=1);t0=-.0009
    can=(t>t0)&(r<.043)&(x>.08)&(x<.24)
    l=comps(can);big=Counter(l[l>=0]).most_common(4);print(s,'canhao eixo',ax.round(3),'pivo',piv.round(3),big);can=l==big[0][0]
    near=(x>.08)&(x<.2)&(z>.527)&(z<.66)&(y>-.02)&(y<.075)&~can
    l2=comps(near);tch=Counter();
    for a,b_ in E:
        for u,v in((a,b_),(b_,a)):
            if can[u] and near[v]:tch[l2[v]]+=1
    hh={}
    for k,_ in tch.most_common(8):
        w=np.where(l2==k)[0];print('  mangueira?',k,len(w),co[w].min(0).round(3),co[w].max(0).round(3))
    lab[can]=ix['Cannon.'+s];hose[s]=(near,l2,tch)
    # braco
    am=(COL[:,0]-COL[:,2]>.06);arm=(x>.262)|((x>.212)&(z>.30)&am)|((x>.214)&((z>.50)|(z<.387)))|((x>.17)&(z<.30)&(y<.1)&~((np.linalg.norm(c-[0,.04,.17],axis=1)<.185)))
    arm&=(z<.86)&~can
    bz=(x>.2)&(x<.285)&(z>.30)&(z<.6)
    for _ in range(6):
        sm=np.zeros(n);ct=np.zeros(n);np.add.at(sm,E[:,0],arm[E[:,1]]);np.add.at(sm,E[:,1],arm[E[:,0]]);np.add.at(ct,E.ravel(),1);arm=np.where(bz,(sm+arm*.5)/(ct+.5)>.5,arm)
    d=np.linalg.norm(c-P['elb'],axis=1);l=comps(arm&(d>.058));print('  braco comps',[(k,v,co[l==k].min(0).round(2).tolist(),co[l==k].max(0).round(2).tolist()) for k,v in Counter(l[l>=0]).most_common(6)])
    L=A([-1]*n)
    for k,v in Counter(l[l>=0]).items():
        zz=c[l==k];L[l==k]=0 if zz[:,2].max()>.6 or zz[:,2].mean()>.37 and zz[:,0].mean()<.33 else 1
    nd=arm&(L<0);L[nd]=np.where(z[nd]>.352,0,1)
    lab[arm&(L==0)]=ix['UpperArm.'+s];lab[arm&(L==1)]=ix['Forearm.'+s]
    info[s]=(piv*[q,1,1],ax*[q,1,1])
# bola
x,y,z=co.T;db=np.linalg.norm(co-[0,.04,.17],axis=1)
ba=(abs(x)<.17)&(z<.318)&(lab==ix['Body'])&(db<.2)&~((z>.30)&(y<-.02));lab[ba]=ix['Ball']
# cabeca com pescoco macio
W=np.zeros((n,len(BN)));W[np.arange(n),lab]=1
hd=(lab==ix['Body'])&(z>.485)&(abs(x)<.075)&(y<.034)
hd|=(lab==ix['Body'])&(z>.548)&(abs(x)<.125)&(y<.05)&(np.abs(co[:,2]-.548)>=0)
l=comps(hd);k=Counter(l[l>=0]).most_common(5);print('cabeca',[(v,co[l==a].min(0).round(3).tolist(),co[l==a].max(0).round(3).tolist()) for a,v in k])
np.savez('lab.npz',lab=lab,hd=l,top=A([a for a,_ in k]))
w=ss(z,.49,.535)
rr=np.zeros(n,bool)
for a,v in k:
    q=co[l==a]
    if q[:,2].max()>.6 and abs(q[:,0].mean())<.03:rr|=l==a
W[rr,ix['Head']]=w[rr];W[rr,ix['Body']]=1-w[rr];lab[rr&(w>.5)]=ix['Head']
# mangueiras: do piso (Body) ate o canhao
for s in'LR':
    near,l2,tch=hose[s];m=np.zeros(n,bool)
    for kk,_ in tch.items():
        g=l2==kk
        if co[g][:,2].max()>.58:m|=g&(co[:,2]>.55)&(co[:,1]<.07)
    m&=lab==ix['Body']
    ww=ss(z,.555,.605);W[m,ix['Cannon.'+s]]=ww[m];W[m,ix['Body']]=1-ww[m];print('mangueira',s,m.sum());hose[s]=m
soft=rr|hose['L']|hose['R']
part=lab.copy()
for s in'LR':part[hose[s]]=-2
# corta entre pecas (menos partes macias) e tampa
bm=bmesh.new();bm.from_mesh(me);fi=bm.faces.layers.int.new('p');dl=bm.verts.layers.int.new('id')
for v in bm.verts:v[dl]=v.index
uvl=bm.loops.layers.uv.active
def fl(f):
    c=Counter(int(part[v.index]) for v in f.verts if part[v.index]!=-2);h=any(part[v.index]==-2 for v in f.verts)
    c2=c.most_common(1)[0][0] if c else ix['Body'];
    if h:return -2
    if c2==ix['Head']:c2=ix['Body']
    return c2
FL={f:fl(f) for f in bm.faces}
CB=[ix['Cannon.L'],ix['Cannon.R'],ix['Body'],-2]
cut=[]
for e in bm.edges:
    if len(e.link_faces)==2:
        a,b=(FL[f] for f in e.link_faces)
        if a!=b and -2 not in(a,b):cut.append(e)
for f in bm.faces:f[fi]=FL[f]+5
print('arestas de corte',len(cut));bmesh.ops.split_edges(bm,edges=cut);bm.verts.index_update()
bm.verts.ensure_lookup_table()
W2=[];PV=[]
for v in bm.verts:
    i=v[dl];fs={f[fi]-5 for f in v.link_faces};g=[k for k in fs if k!=-2]
    if soft[i] or -2 in fs or not g:W2.append(W[i])
    else:r=np.zeros(len(BN));r[g[0]]=1;W2.append(r)
bd=[e for e in bm.edges if len(e.link_faces)==1];nf=len(bm.faces)
# tampa: leque ate o centro de cada contorno
seen=set();caps=0;newW=[]
for e0 in bd:
    if e0 in seen:continue
    st=[e0];seen.add(e0);lp=[]
    while st:
        e=st.pop();lp.append(e)
        for v in e.verts:
            for g in v.link_edges:
                if g not in seen and len(g.link_faces)==1:seen.add(g);st.append(g)
    if len(lp)<3:continue
    if len(lp)>20 and not BN[int(sum(W2[v.index] for e in lp for v in e.verts).argmax())].startswith('Cannon') and not all(abs(v.co.z-.54)<.03 for e in lp for v in e.verts):
        nb={}
        for e in lp:
            a,b=e.verts;nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
        for _ in range(14):
            nw={v:v.co*.4+sum((q.co for q in g),v.co*0)/len(g)*.6 for v,g in nb.items()}
            for v,p in nw.items():v.co=p
    vs={v for e in lp for v in e.verts};c=sum((v.co for v in vs),__import__('mathutils').Vector())/len(vs)
    # uv: a do vertice mais escuro/medio -> usa um so ponto
    ld=min((l for e in lp for l in e.link_loops),key=lambda l:COL[l.vert[dl]].sum())[uvl].uv.copy();c=c+(__import__('mathutils').Vector(info['L' if c.x>0 else 'R'][1])*-.022 if BN[int(sum(W2[v.index] for v in vs).argmax())].startswith('Cannon') and len(lp)>20 else c*0);vc=bm.verts.new(c);w=sum(W2[v.index] for v in vs)/len(vs);r=np.zeros(len(BN));r[w.argmax()]=1;newW.append(r);caps+=1
    print('  tampa',BN[w.argmax()],len(lp),[round(q,3) for q in c])
    for e in lp:
        l0=e.link_loops[0];f=bm.faces.new((l0.link_loop_next.vert,l0.vert,vc));f.smooth=False
        for l in f.loops:l[uvl].uv=ld
W2=A(W2+newW);bm.to_mesh(me);bm.free();print('final',len(me.vertices),len(me.polygons),'tampas',caps)
o.name=me.name='X_Head_Cannon'
B=[('Root',None,(0,0,0),(0,0,.08)),('Body','Root',(0,.03,.42),(0,.03,.52)),('Head','Body',(0,-.02,.50),(0,-.02,.60)),('Ball','Body',(0,-.055,.315),(0,-.02,.2))]
for s,q in(('L',1),('R',-1)):
    pv,ax=info[s];f=A([q,1,1]);e=P['elb']*f;sh=P['sh']*f
    B+=[('Cannon.'+s,'Body',pv,pv+ax*.2),('UpperArm.'+s,'Body',sh,e),('Forearm.'+s,'UpperArm.'+s,e,A([.262,-.11,.07])*f)]
ar=bpy.data.armatures.new('X_Head_Cannon_Rig');rg=bpy.data.objects.new('X_Head_Cannon_Rig',ar);bpy.context.scene.collection.objects.link(rg)
bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for nme,p,h,tl in B:
    b=ar.edit_bones.new(nme);b.head=h;b.tail=tl
    if p:b.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for j,nme in enumerate(BN):
    vg=o.vertex_groups.new(name=nme)
    for i in np.where(W2[:,j]>.005)[0]:vg.add([int(i)],float(W2[i,j]),'REPLACE')
o.parent=rg;o.modifiers.new('Armature','ARMATURE').object=rg
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024)
    im.pack()
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend')
bpy.ops.export_scene.gltf(filepath='../vis/m/r.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=88)
