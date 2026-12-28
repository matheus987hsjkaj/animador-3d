# Versago: FBX do Tripo -> malha limpa. gira para a frente do jogo, fecha os furos, refaz o trecho rasgado da faixa e reduz. python prep_versago.py in.fbx pasta tris
import bpy,bmesh,sys,numpy as np
from mathutils import Matrix,Vector
SRC,D,TR=sys.argv[1],sys.argv[2],int(sys.argv[3]);A=np.array;NM='Versago_the_Destroyer';SOBE=.5
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
o.data.transform(Matrix.Translation((0,0,SOBE))@Matrix.Rotation(-np.pi/2,4,'Z')@o.matrix_world);o.matrix_world=Matrix();bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
im=[i for i in bpy.data.images if i.size[0]][0];im.name='BaseColor';w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
cor=lambda u:px[int(u[1]*h)%h,int(u[0]*w)%w,:3]
bm=bmesh.new();bm.from_mesh(o.data);uvl=bm.loops.layers.uv.active
def ilhas():
    seen=set();R=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];seen.add(v);c=[]
        while st:
            x=st.pop();c.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen:seen.add(y);st.append(y)
        R.append(c)
    return sorted(R,key=len,reverse=True)
def soltas():
    I=ilhas();bmesh.ops.delete(bm,geom=[v for c in I[1:] for v in c],context='VERTS');return len(I)-1
print('ilhas soltas apagadas',soltas())
verde=lambda f:(lambda c:c[1]>c[0]*1.2 and c[1]>c[2]*1.1)(cor(sum((l[uvl].uv for l in f.loops),Vector((0,0)))/len(f.loops)))
def borda():return [e for e in bm.edges if len(e.link_faces)==1]
def lacos(bd):
    S=set(bd);seen=set();R=[]
    for e0 in bd:
        if e0 in seen:continue
        st=[e0];seen.add(e0);lp=[]
        while st:
            e=st.pop();lp.append(e)
            for v in e.verts:
                for g in v.link_edges:
                    if g in S and g not in seen:seen.add(g);st.append(g)
        R.append(lp)
    return R
# faixa da frente, lado esquerdo dele: trecho rasgado entre dois cortes, refeito com aneis novos
P0,P1=Vector((.083,-.172,-.175+SOBE)),Vector((.128,-.156,-.292+SOBE));d=(P1-P0).normalized();LG=(P1-P0).length
perto=lambda c:(lambda t:-.03<t<LG+.03 and (c-P0-d*t).length<.040)((c-P0).dot(d))
def zona():return [f for f in bm.faces if perto(f.calc_center_median())]
# so a faixa: cresce por faces verdes a partir do eixo
def cresce():
    z=set(zona());s=[f for f in z if verde(f)];seen=set(s);st=list(s)
    while st:
        f=st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g in z and g not in seen:seen.add(g);st.append(g)
    return seen
def corte(p):
    z=cresce();g=list(z)+list({e for f in z for e in f.edges})+list({v for f in z for v in f.verts});r=bmesh.ops.bisect_plane(bm,geom=g,dist=1e-5,plane_co=p,plane_no=d)
    L=max(lacos([e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]),key=len);gr={}
    for e in L:
        for v in e.verts:gr[v]=gr.get(v,0)+1
    return set(gr.values())=={2} and np.ptp(A([v.co for v in gr]),0).max()>.03
P0b=P0.copy()
for q in np.arange(.016,-.012,-.002):
    if corte(P0b+d*q):P0=P0b+d*q;LG=(P1-P0).length;print('corte de cima em',round(float(q),3));break
assert corte(P1)
antes=set(borda());z=cresce();kill=[f for f in z if 1e-6<(f.calc_center_median()-P0).dot(d)<LG-1e-6]
print('faixa: faces refeitas',len(kill),'nao verdes entre elas',sum(not verde(f) for f in kill));bmesh.ops.delete(bm,geom=kill,context='FACES')
sl=lambda p:[e for e in borda() if all(abs((v.co-p).dot(d))<2e-5 and (v.co-p).length<.05 for v in e.verts)]
aneis=[]
for p in(P0,P1):
    L=max(lacos(sl(p)),key=len);nb={}
    for e in L:
        a,b=e.verts;nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    print('corte',len(L),'graus',sorted({len(k) for k in nb.values()}));cam=[next((v for v in nb if len(nb[v])==1),L[0].verts[0])];ant=None
    while True:
        q=[x for x in nb[cam[-1]] if x is not ant and x is not cam[0]]
        q=[x for x in q if x not in cam]
        if not q:break
        ant=cam[-1];cam.append(q[0])
    aneis.append((L,A([v.co for v in cam])))
def reamostra(c,K,lado):
    m=c.mean(0);i=int(((c-m)@lado).argmin());c=np.roll(c,-i,0);n=np.cross(lado,A(d))
    if ((c[len(c)//4]-m)@n)<((c[-len(c)//4]-m)@n):c=np.r_[c[:1],c[1:][::-1]]
    q=np.r_[c,c[:1]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,s[-1],K,endpoint=False);return np.stack([np.interp(t,s,q[:,k]) for k in range(3)],1)
u_,s_,vt=np.linalg.svd(aneis[0][1]-aneis[0][1].mean(0));lado=vt[0];K=22;a,b=[reamostra(c,K,lado) for _,c in aneis];print('largura da faixa',np.ptp(a@lado).round(3),np.ptp(b@vt[0]).round(3))
# cor da faixa nova: um ponto de verde liso perto do corte
cand=[(l[uvl].uv.copy()) for f in bm.faces if verde(f) and (f.calc_center_median()-P0).length<.09 for l in f.loops];alvo=A([.15,.52,.22]);UVV=min(cand,key=lambda u:np.abs(cor(u)-alvo).sum());print('verde usado',cor(UVV).round(2))
novos=[];R=[]
for t in np.linspace(0,1,9)[1:-1]:
    k=t*t*(3-2*t);R.append([bm.verts.new(p) for p in a*(1-t)+b*t])
for x,y in zip(R[:-1],R[1:]):
    for i in range(K):novos.append(bm.faces.new((x[i],x[(i+1)%K],y[(i+1)%K],y[i])))
bm.edges.ensure_lookup_table();ed=lambda r:[bm.edges.get((r[i],r[(i+1)%K])) for i in range(K)]
for (L,_),r in((aneis[0],R[0]),(aneis[1],R[-1])):novos+=bmesh.ops.bridge_loops(bm,edges=[e for e in L if e.is_valid]+ed(r))['faces']
for f in novos:
    f.smooth=True;f.material_index=0
    for l in f.loops:l[uvl].uv=UVV
print('ilhas apos a faixa',soltas())
# fecha todos os furos que sobram
def limpa():
    k=[e for e in bm.edges if not e.link_faces];[bm.edges.remove(e) for e in k];[bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]
tot=0
for volta in range(12):
    bm.normal_update();L=lacos(borda())
    if not L:break
    ruim={v for lp in L for e in lp for v in e.verts if sum(len(g.link_faces)==1 for g in v.link_edges)>2}
    if ruim:bmesh.ops.delete(bm,geom=list(ruim),context='VERTS');limpa();soltas();continue
    for lp in L:
        base={}
        for e in lp:
            for l in e.link_loops:base[l.vert]=l[uvl].uv.copy();base[l.link_loop_next.vert]=l.link_loop_next[uvl].uv.copy()
        q=A([u[:] for u in base.values()]);cs=A([cor(u) for u in q]);md_=np.median(cs,0);u0=Vector(q[np.abs(cs-md_).sum(1).argmin()]);junto=np.ptp(q,0).max()<.06 and np.abs(cor(q.mean(0))-md_).max()<.12 and np.abs(cs-md_).max()<.25
        n0=set(bm.faces);r=bmesh.ops.triangle_fill(bm,edges=lp,use_beauty=True)
        fs=[g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)]
        if len(fs)!=len(lp)-2:
            for f in fs:bm.faces.remove(f)
            c=sum((v.co for v in base),Vector())/len(base);vc=bm.verts.new(c);fs=[]
            for e in lp:l=e.link_loops[0];fs.append(bm.faces.new((l.link_loop_next.vert,l.vert,vc)))
            base[vc]=Vector(q.mean(0)) if junto else None
        for f in fs:
            f.smooth=True;f.material_index=0;tot+=1
            for l in f.loops:l[uvl].uv=base[l.vert] if junto else u0
    limpa()
resto=borda();fs=bmesh.ops.holes_fill(bm,edges=resto,sides=0)['faces'] if resto else []
for f in fs:
    us=[l2[uvl].uv.copy() for l in f.loops for l2 in l.vert.link_loops if l2.face is not f];cs=A([cor(u) for u in us]);u0=us[int(np.abs(cs-np.median(cs,0)).sum(1).argmin())]
    f.smooth=True
    for l in f.loops:l[uvl].uv=u0
print('resto',len(resto),'->',len(borda()),[tuple(round(x,3) for x in e.verts[0].co) for e in borda()][:6]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);print('voltas',volta,'faces de tampa',tot,'bordas que sobram',len(borda()),'nao-manifold',sum(len(e.link_faces)>2 for e in bm.edges))
bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();print('tris antes',len(o.data.polygons))
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
for p in o.data.polygons:p.use_smooth=True
from PIL import Image
g=Image.fromarray((np.clip(px[::-1,:,:3],0,1)*255).round().astype(np.uint8)).resize((1024,1024),Image.LANCZOS);g.save(D+'/BaseColor.png');im2=bpy.data.images.load(D+'/BaseColor.png');im2.name='BaseColor_1024';im2.pack()
for n in o.data.materials[0].node_tree.nodes:
    if n.type=='TEX_IMAGE':n.image=im2
im=im2
for i in list(bpy.data.images):
    if i is not im:bpy.data.images.remove(i)
mt=o.data.materials[0];mt.name=NM;mt.use_backface_culling=False
for n in list(mt.node_tree.nodes):
    if n.type=='NORMAL_MAP':mt.node_tree.nodes.remove(n)
o.name=o.data.name=NM;co=A([v.co for v in o.data.vertices]);print(NM,len(co),'v',len(o.data.polygons),'t','caixa',co.min(0).round(3),co.max(0).round(3));bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend')
