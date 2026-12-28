# Jack's Knight: separa cabeca+cabelo, ombreiras, bracos, cabo da espada, saiote e pernas (a malha do Tripo veio toda fundida). uso: python corte_jack.py [ver]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='jack/a.blend');o=bpy.data.objects['Jack'];me=o.data
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=np.maximum(col.T,.01);ax=abs(x)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
nrm=np.zeros(n*3);me.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3);el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml
ouro=(g>r*.70)&(b<r*.62)&(r>.22);pele=(g<r*.74)&(b<r*.62)&(r>.24)
cl=np.where(ouro,1,np.where(pele,2,0));pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)+10*(cl[E[:,0]]!=cl[E[:,1]])
tr=ax<.085
sd={'Cab':(z>.80)|ouro&tr&(z>.70)&(y>.0)|ouro&(ax<.07)&(z>.735)|(ax<.02)&(z>.785),
 'Tronco':(tr&(z<.66)&(z>.40))|(ax<.02)&(y<0)&(z<.755)&(z>.4)|tr&~ouro&(z<.715)&(z>.4)|((ax>.088)&(ax<.108)&(z>.70)&~ouro)|(ax<.105)&(z>.625)&(z<.68)}
for s,q in(('L',1),('R',-1)):
    X=x*q;sd['Omb'+s]=(X>.128)&(z>.695)|(X>.175)&(z>.645)&~pele;sd['Bra'+s]=pele&(X>.13)&(X<.19)&(z>.60)&(z<.652)&(y>-.01)&(y<.07)|(X>.13)&(z<.59)&((z>.30)|(X>.22))&((X>.15)|(z>.47))
K,l,D=rotula(co,E,sd,pen);L=A(K)[l]
print({k:int((L==k).sum()) for k in K},'repetidas',int((sum(v.astype(int) for v in sd.values())>1).sum()))
if 'ver' in sys.argv:np.save('jack/lab.npy',l+1);sys.exit()

# ---- vira malha solta: rotulo por face, borda lisa e separada sem fresta
cabo=(x<-.128)&(x>-.166)&(z>.474)&(z<.56)&(y<.02)&(ouro|(r>g*1.6)|(x>-.158));L=np.where(cabo,'Cabo',L);KS=sorted(set(L));li=A([KS.index(k) for k in L])
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();uvl=bm.loops.layers.uv.active
fl={};
for f in bm.faces:
    q=[li[v.index] for v in f.verts];fl[f]=max(set(q),key=q.count)
for _ in range(6):   # tira dentes: a face segue a maioria das vizinhas
    nv={}
    for f in bm.faces:
        q=[fl[g_] for e in f.edges for g_ in e.link_faces if g_ is not f];m=max(set(q),key=q.count)
        if m!=fl[f] and q.count(m)>=2:nv[f]=m
    if not nv:break
    fl.update(nv)
for k in range(len(KS)):   # cada rotulo fica com o maior pedaco
    S={f for f in bm.faces if fl[f]==k};pcs=[]
    while S:
        st=[S.pop()];c=[st[0]]
        while st:
            for e in st.pop().edges:
                for g_ in e.link_faces:
                    if g_ in S:S.remove(g_);st.append(g_);c.append(g_)
        pcs.append(c)
    pcs.sort(key=len)
    for c in pcs[:-1]:
        q=[fl[g_] for f in c for e in f.edges for g_ in e.link_faces if fl[g_]!=k];m=max(set(q),key=q.count)
        for f in c:fl[f]=m
cut=[e for e in bm.edges if len(e.link_faces)==2 and fl[e.link_faces[0]]!=fl[e.link_faces[1]]];nb={}
for e in cut:
    p,q=e.verts;nb.setdefault(p,[]).append(q);nb.setdefault(q,[]).append(p)
for _ in range(4):
    nw={v:v.co*.6+sum((q.co for q in w),v.co*0)/len(w)*.4 for v,w in nb.items() if len(w)==2}
    for v,p in nw.items():v.co=p
bmesh.ops.split_edges(bm,edges=cut)
# ---- pernas: corte reto logo abaixo da barra; o fundo do saiote sai e a barra vira pano aberto
ZC=.366;T=[f for f in bm.faces if KS[fl.get(f,0)]=='Tronco'];ge=set(T)|{e for f in T for e in f.edges}|{v for f in T for v in f.verts}
R_=bmesh.ops.bisect_plane(bm,geom=list(ge),plane_co=(0,0,ZC),plane_no=(0,0,1),dist=1e-5)
tronco=set()
seed=max((f for f in bm.faces if abs(f.calc_center_median().x)<.05 and .5<f.calc_center_median().z<.56),key=lambda f:f.calc_center_median().z);st=[seed];tronco.add(seed)
while st:
    for e in st.pop().edges:
        for g_ in e.link_faces:
            if g_ not in tronco:tronco.add(g_);st.append(g_)
alto=[f for f in tronco if f.calc_center_median().z>ZC];baixo=[f for f in tronco if f.calc_center_median().z<=ZC]
px=lambda f:(lambda u:PX[int(u.y*SZ)%SZ,int(u.x*SZ)%SZ])(sum((l_[uvl].uv for l_ in f.loops),Vector((0,0)))/len(f.loops))
im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];SZ=im.size[0];PX=np.empty(SZ*SZ*4,np.float32);im.pixels.foreach_get(PX);PX=PX.reshape(SZ,SZ,4)
kill=[]
for f in alto:
    c=f.calc_center_median()
    if c.z>.452:continue
    f.normal_update();nn=f.normal;rd=Vector((c.x/.115**2,(c.y-.003)/.085**2,0)).normalized();q=px(f);sk=q[1]<q[0]*.74 and q[2]<q[0]*.62 and q[0]>.2
    if sk or nn.z<-.45 and (c.z<.405 or abs(c.x)<.05 and abs(c.y)<.045) or nn.dot(rd)<.05 and c.z<.448 and (abs(c.x)<.05 and abs(c.y)<.045):kill.append(f)
bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
for _ in range(3):   # dentes na barra: tira face pendurada por uma aresta so
    d_=[f for f in alto if f.is_valid and f.calc_center_median().z<.42 and sum(len(e.link_faces)==1 for e in f.edges)>=2]
    bmesh.ops.delete(bm,geom=d_,context='FACES_ONLY')

for e in [e for e in bm.edges if not e.link_faces]:bm.edges.remove(e)
def ilhas():
    seen=set();o_=[]
    for v0 in bm.verts:
        if v0 in seen:continue
        st=[v0];seen.add(v0);c=[]
        while st:
            v=st.pop();c.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen:seen.add(w);st.append(w)
        o_.append(c)
    return sorted(o_,key=len,reverse=True)
q=ilhas();bmesh.ops.delete(bm,geom=[v for c in q if len(c)<60 for v in c],context='VERTS')
def lacos(vs):   # bordas abertas de um pedaco, como listas ordenadas de vertices
    S={e for v in vs for e in v.link_edges if len(e.link_faces)==1};o_=[]
    while S:
        e=S.pop();c=[e.verts[0],e.verts[1]]
        while True:
            k=[e for e in c[-1].link_edges if e in S]
            if not k:break
            e=k[0];S.remove(e);c.append(e.other_vert(c[-1]))
            if c[-1] is c[0]:break
        if c[-1] is c[0]:c.pop()
        o_.append(c)
    return sorted(o_,key=len,reverse=True)
def aro(v,w):   # orientacao: face nova contraria a existente na aresta v-w
    e=bm.edges.get((v,w));l_=e.link_loops[0];return l_.vert is v
def pinta(f,uv):
    for i,l_ in enumerate(f.loops):l_[uvl].uv=uv+Vector((.0008*(i%2),.0008*(i//2)))
    f.smooth=True;f.material_index=0
def tubo(lp,J,aneis,uv,fim):
    c=sum((v.co for v in lp),Vector())/len(lp);J=Vector(J);d=J-c;u=d.normalized();fwd=aro(lp[0],lp[1]);ant=lp
    for t,s in aneis:
        an=[]
        for v in lp:w=v.co-c;w=w-u*(w@u)*min(1,t*2);an.append(bm.verts.new(c+d*t+w*s))
        for i in range(len(lp)):
            j=(i+1)%len(lp);k=(ant[i],ant[j],an[j],an[i]);f=bm.faces.new(k[::-1] if fwd else k);pinta(f,uv)
        ant=an
    a=bm.verts.new(c+d*fim)
    for i in range(len(lp)):j=(i+1)%len(lp);f=bm.faces.new((ant[j],ant[i],a) if fwd else (ant[i],ant[j],a));pinta(f,uv)
def fecha(lp,bico=(0,0,0),uv=None):
    c=sum((v.co for v in lp),Vector())/len(lp)+Vector(bico);fwd=aro(lp[0],lp[1]);a=bm.verts.new(c)
    if uv is None:uv=lp[0].link_loops[0][uvl].uv.copy()
    for i in range(len(lp)):j=(i+1)%len(lp);f=bm.faces.new((lp[j],lp[i],a) if fwd else (lp[i],lp[j],a));pinta(f,uv)
MRI=[i for i in bpy.data.images if i.size[0]==SZ and i is not im and not i.name.lower().startswith('normal')];MR_=np.empty(SZ*SZ*4,np.float32);[i for i in bpy.data.images if i.name.startswith('tripo_image')][0].pixels.foreach_get(MR_);MR_=MR_.reshape(SZ,SZ,4)
def mr(f):u=sum((l_[uvl].uv for l_ in f.loops),Vector((0,0)))/len(f.loops);q=MR_[int(u.y*SZ)%SZ,int(u.x*SZ)%SZ];return float(max(.75-q[1],0)+max(q[2]-.25,0))
def uvde(alvo,p,raio):   # ponto da textura com cor perto de alvo, tirado de perto de p
    b=(9,None)
    for f in bm.faces:
        if (f.calc_center_median()-Vector(p)).length<raio:
            q=px(f)[:3];d_=float(np.linalg.norm(q-A(alvo)))+.5*mr(f)
            if d_<b[0]:b=(d_,sum((l_[uvl].uv for l_ in f.loops),Vector((0,0)))/len(f.loops))
    return b[1]
PELE=(.48,.285,.20);ESC=(.10,.10,.12)
uP=uvde(PELE,(.14,0,.63),.05);uC=uvde(PELE,(.08,0,.33),.06);uE=uvde(ESC,(0,.05,.60),.16);uS=uvde((.10,.09,.25),(0,.08,.42),.05)
nome=lambda c:(lambda m,lo,hi:'Perna'+('L' if m.x>0 else 'R') if hi.z<.40 else 'Cab' if hi.z>.9 else 'Braco'+('L' if m.x>0 else 'R') if lo.z<.33 and abs(m.x)>.1 else 'Omb'+('L' if m.x>0 else 'R') if lo.z>.55 else 'Tronco')(sum((v.co for v in c),Vector())/len(c),Vector([min(v.co[i] for v in c) for i in range(3)]),Vector([max(v.co[i] for v in c) for i in range(3)]))
for c in ilhas():   # aba de pele que subia por dentro da axila: corte reto no alto do braco
    if nome(c)[:5]=='Braco':
        s_=1 if nome(c)[-1]=='L' else -1;S_=Vector((.124*s_,.030,.712));u=(S_-Vector((.172*s_,.028,.600))).normalized();c=set(c);fs={f for v in c for f in v.link_faces};es={e for v in c for e in v.link_edges}
        bmesh.ops.bisect_plane(bm,geom=list(fs)+list(es)+list(c),plane_co=S_-u*.052,plane_no=u,dist=1e-5,clear_outer=True)
for e in [e for e in bm.edges if not e.link_faces]:bm.edges.remove(e)
q=ilhas();bmesh.ops.delete(bm,geom=[v for c in q if len(c)<60 for v in c],context='VERTS')
PT={}
for c in ilhas():
    k='Cabo' if len(c)<200 and max(v.co.z for v in c)<.57 and min(v.co.z for v in c)>.4 else nome(c);PT.setdefault(k,[]).append(c);ls=lacos(c);print(k,len(c),'bordas',[(len(q),[round(t,3) for t in sum((v.co for v in q),Vector())/len(q)]) for q in ls])

CB=[]
for k,cs in PT.items():
    for c in cs:
        s_=1 if k[-1]=='L' else -1
        for lp in lacos(c):
            m=sum((v.co for v in lp),Vector())/len(lp)
            if len(lp)<8:fecha(lp);continue
            if k[:5]=='Braco' and m.z>.6:
                nn=Vector((.92*s_,0,.39))
                mv=set()   # aba e lasca que encostavam na ombreira: recolhe para o braco e pinta de pele
                for v in c:
                    if v.is_valid and v.co.z>.614:
                        q=(v.co-Vector((.124*s_,.030,.712))).dot(nn)
                        if q>.021:v.co-=nn*(q-.021);mv.add(v)
                for f in {f for v in mv for f in v.link_faces}:pinta(f,uP)
                tubo(lp,(.122*s_,.030,.712),[(.3,1.),(.65,.95),(1.,.75),(1.2,.45)],uP,1.28)
            elif k[:5]=='Perna':tubo(lp,(.060*s_,.006,.452),[(.22,.95),(.5,.80),(.75,.62),(1.,.42)],uC,1.13)
            elif k=='Cab':fecha(lp,(0,-.005,-.035),uE)
            elif k=='Tronco' and m.z<.45:
                sv=[]   # forro escuro por dentro do saiote
                for i in range(28):a=2*np.pi*i/28;sv.append(bm.verts.new((.088*np.cos(a),.003+.058*np.sin(a),.463)))
                a=bm.verts.new((0,.003,.468))
                for i in range(28):pinta(bm.faces.new((sv[(i+1)%28],sv[i],a)),uS)
            else:fecha(lp,uv=uE if k!='Cabo' and k[:5]!='Braco' else None)
for v in [v for v in bm.verts if not v.link_faces]:bm.verts.remove(v)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.normal_update();bm.to_mesh(me);me.validate();bm.free();
for p in me.polygons:p.use_smooth=True
print('fim',len(me.vertices),len(me.polygons));bpy.ops.wm.save_as_mainfile(filepath='/root/w/jack/b.blend')
