# La Jinn: limpa, reduz, solta o punho da cauda, abre a boca e refaz o esqueleto. uso: python rig_genio.py (em /root/w, modelo em in/genio.glb)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
import pesos_genio as PG
TR=27000;SC=1.;DX=.03
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='in/genio.glb')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;o.select_set(True);o.parent=None;o.modifiers.clear();me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free()
eu=lambda c:np.c_[c[:,0],c[:,2],-c[:,1]]@PG.GIRO
P=eu(arr(o)[0]);g=o.vertex_groups.new(name='p')
for i,p in enumerate(P):g.add([i],.25 if p[2]>.27 and p[1]>.56 and abs(p[0]-.04)<.11 else .6 if p[1]<.2 else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear()
im=[i for i in bpy.data.images if any(n.type=='TEX_IMAGE' and n.image==i and any(l.to_socket.name=='Base Color' for l in n.outputs[0].links) for n in me.materials[0].node_tree.nodes)][0];im.name='BaseColor'
for i in bpy.data.images:
    if i.size[0]>1024:i.scale(1024,1024);i.pack()
# punho esquerdo solto da cauda
co,E=arr(o);P=eu(co);_,pt,_,_=PG.pesos(P,E,color(o));corta(o,pt==7,pt==1,4)
# --- boca: corte seguindo a linha pintada dos labios, bolsa escura e dentes de cima
me.vertices.foreach_set('co',(lambda q:np.c_[q[:,0],-q[:,2],q[:,1]])(eu(arr(o)[0])).ravel())   # agora x lado, -y frente, z altura
LX,LY=[-.012,-.004,.022,.030,.055,.068,.082],[.6372,.6378,.6402,.6382,.6390,.6428,.6450];X0,X1=-.006,.080
h=lambda c:c[2]-float(np.interp(c[0],LX,LY));cx=lambda c:c[0]
bm=bmesh.new();bm.from_mesh(me);lay=bm.verts.layers.int.new('boca');uvl=bm.loops.layers.uv.active
reg=lambda v:v.co.y<-.30 and X0-.004<v.co.x<X1+.004 and abs(h(v.co))<.03
for v in bm.verts:   # vertice quase em cima da linha encosta nela
    if reg(v) and abs(h(v.co))<.0011:v.co.z-=h(v.co)
on=lambda v:abs(h(v.co))<2e-5
for e in list(bm.edges):
    a,b=e.verts
    if reg(a) and reg(b) and not on(a) and not on(b) and h(a.co)*h(b.co)<0:
        lo,hi=0.,1.
        for _ in range(40):
            t=(lo+hi)/2;c=a.co.lerp(b.co,t)
            if h(c)*h(a.co)>0:lo=t
            else:hi=t
        _,nv=bmesh.utils.edge_split(e,a,(lo+hi)/2)
for f in list(bm.faces):
    k=[v for v in f.verts if on(v) and v.co.y<-.30 and X0-.01<v.co.x<X1+.01]
    if len(k)==2 and not any(k[1] is e.other_vert(k[0]) for e in k[0].link_edges if k[1] in e.verts):bmesh.utils.face_split(f,k[0],k[1])
ce=[e for e in bm.edges if all(on(v) and v.co.y<-.30 and X0<=v.co.x<=X1 for v in e.verts)]
# so a cadeia principal
S=set(ce);best=[];seen=set()
for e0 in ce:
    if e0 in seen:continue
    st=[e0];seen.add(e0);lp=[]
    while st:
        e=st.pop();lp.append(e)
        for v in e.verts:
            for q in v.link_edges:
                if q in S and q not in seen:seen.add(q);st.append(q)
    if len(lp)>len(best):best=lp
print('labios: arestas',len(ce),'cadeia',len(best),'x',round(min(v.co.x for e in best for v in e.verts),3),round(max(v.co.x for e in best for v in e.verts),3))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bmesh.ops.split_edges(bm,edges=[e for e in best if e.is_valid])
bd=[e for e in bm.edges if len(e.link_faces)==1 and all(on(v) and X0-.002<=v.co.x<=X1+.002 and v.co.y<-.30 for v in e.verts)]
print('borda da boca',len(bd))
# cor escura (bigode) e clara (olho) para o UV da bolsa e dos dentes
uvp=lambda c,rad,pick:pick([l[uvl].uv.copy() for f in bm.faces for l in f.loops if (l.vert.co-Vector(c)).length<rad])
w_,h_=im.size;px=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h_,w_,4);lum=lambda u:float(px[int(u.y*h_)%h_,int(u.x*w_)%w_,:3].sum())
UE=uvp((-.066,-.335,.57),.05,lambda L:min(L,key=lum));UC=uvp((.07,-.33,.71),.03,lambda L:max(L,key=lambda u:(lambda c:float(c.min()-2*np.ptp(c)))(px[int(u.y*h_)%h_,int(u.x*w_)%w_,:3])));print('uv escuro',lum(UE),'claro',px[int(UC.y*h_)%h_,int(UC.x*w_)%w_,:3])
cima={};lado={}
for e in bd:
    f=e.link_faces[0];s=1 if sum(h(v.co) for v in f.verts)>0 else -1
    for v in e.verts:lado.setdefault(v,s)
xm=(X0+X1)/2   # 1 = de cima (cabeca), 2 = de baixo (queixo), 3 = fundo
novo={}
for v,s in lado.items():
    r=[v]
    for d,k in((.012,1),(.034,.72),(.050,.45)):
        c=v.co.copy();u=bm.verts.new((xm+(c.x-xm)*k,c.y+d,.6395+(c.z-.6395)*k+s*(.0035 if d<.02 else .010 if d<.04 else .0)));u[lay]=1 if s>0 else 2
        if d>.04:u[lay]=3
        r.append(u)
    novo[v]=r
for e in bd:
    a,b=e.verts
    l=e.link_loops[0];a,b=l.vert,l.link_loop_next.vert
    for i in range(3):
        q=[novo[b][i],novo[a][i],novo[a][i+1],novo[b][i+1]]
        if len(set(q))==4:
            f=bm.faces.new(q);f.smooth=True;f.material_index=0
            for l2 in f.loops:l2[uvl].uv=UE
# dentes de cima: faixa curva logo atras do labio
up=sorted([v for v,s in lado.items() if s>0 and X0+.008<v.co.x<X1-.008],key=lambda v:v.co.x);tv=[]
for v in up:
    r=[]
    for dy,dz in((.004,.004),(.004,-.0045),(.008,-.0045)):u=bm.verts.new((v.co.x*.96+xm*.04,v.co.y+dy,v.co.z+dz));u[lay]=1;r.append(u)
    tv.append(r)
for a,b in zip(tv[:-1],tv[1:]):
    for i in range(2):
        f=bm.faces.new([a[i],a[i+1],b[i+1],b[i]]);f.smooth=True
        for l2 in f.loops:l2[uvl].uv=UC
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.verts.ensure_lookup_table();mk=A([v[lay] for v in bm.verts]);sb=np.zeros(len(mk),int)
for v,s in lado.items():sb[v.index]=1 if s>0 else 2
bm.verts.index_update();mk=A([v[lay] for v in bm.verts]);sb=np.zeros(len(mk),int)
for v,s in lado.items():sb[v.index]=1 if s>0 else 2
bm.verts.layers.int.remove(lay);bm.to_mesh(me);bm.free()
# --- pesos
co,E=arr(o);P=np.c_[co[:,0],co[:,2],-co[:,1]];n=len(P);col=color(o);W,pt,rg_,_=PG.pesos(P,E,col);ix=PG.ix
hh=A([h(c) for c in co]);x=co[:,0]
# corte da boca: fora do corte o queixo se mistura; no corte cada labio segue o seu osso, com os cantos presos
face=(pt==3)&(mk==0)&(P[:,2]>.285);cn=PG.ss(x,X0,X0+.018)*(1-PG.ss(x,X1-.018,X1));W[(mk>0)|(sb>0)]=0
def poe(m,j):W[m]=0;W[m,ix['Jaw']]=j[m];W[m,ix['Head']]=1-j[m]
abx=PG.ss(-hh,-.0004+.0*x,.0004+.016*(1-cn));base=np.where(hh<0,abx,0.)
poe(face,np.where(hh<0,cn*1.+(1-cn)*PG.ss(-hh,0,.03),0.))
poe(sb==1,np.zeros(n));poe(sb==2,cn);poe(mk==1,np.zeros(n));poe(mk==2,cn);poe(mk==3,.5*cn)
W=quatro(W)
Tf=lambda p:((p[0]-DX)*SC,-p[2]*SC,p[1]*SC);B=[(a,b,Tf(h_),Tf(t_)) for a,b,h_,t_ in PG.B];B[0]=('Root',None,(0,0,0),(0,0,.08))
me.vertices.foreach_set('co',((co-[DX,0,0])*SC).ravel());me.materials[0].name='LaJinn'
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
np.savez('genio/w.npz',W=W,pt=pt);monta(o,B,W,PG.BN,'La_Jinn','genio/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B),rg_)
