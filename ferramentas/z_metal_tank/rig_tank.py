# rig do Z-Metal Tank: canhoes separados no pescoco (tampa), corpo e as duas laterais (esteira+para-lama) rigidos,
# conexoes corpo-lateral com peso suave. Os paineis azuis viram tampas com dobradica e guardam os canhoes do X-Head Cannon (tank/canhao.blend).
# uso (em /root/w): python rig_tank.py  -> tank/rig.blend
import bpy,sys,numpy as np
sys.path.insert(0,'/root/w')
from riglib import arr,corta,comps,monta
A=np.array
bpy.ops.wm.open_mainfile(filepath='tank/a.blend')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices))
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def eixo(q):
    p=A([.086*q,.008,.371]);a=A([.036*q,.055,.101]);a/=np.linalg.norm(a);return p,a
T0=-.015  # pescoco (raio ~1 cm)
def canhao(co,q,folga=0.):
    p,a=eixo(q);v=co-p;t=v@a;r=np.linalg.norm(v-t[:,None]*a,axis=1);return (t>T0+folga)&(r<.05)&(t<.30)
co,E=arr(o);g=canhao(co,1)|canhao(co,-1);print('canhao',g.sum())
corta(o,g,~g,liso=2)
# ---- paineis azuis: contorno na vista pela normal (pixels do mapa da textura, 1 px = 0,0004), recorte, tampa com espessura e poco
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
PX=A([(430,135),(728,273),(600,555),(499,738),(425,804),(330,775),(255,725),(205,665),(187,610),(205,540),(250,440),(330,290)],float)
PROF=.088;ESP=.007
def quadro(q):  # origem, normal, frente e lado do painel
    C=A([.317*q,-.093,.345]);N=A([.12*q,-.42,.9]);N/=np.linalg.norm(N);V=A([0,-1,0.])-N*(-N[1]);V/=np.linalg.norm(V);return C,N,V,np.cross(V,N)
oco=A([v.co for v in o.data.vertices]);ono=A([v.normal for v in o.data.vertices]);oF=A([p.vertices[:] for p in o.data.polygons]);ORI=BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
bm=bmesh.new();bm.from_mesh(o.data);pt=bm.verts.layers.int.new('pt');uvl=bm.loops.layers.uv.active
aco=bpy.data.materials.new('aco');aco.use_nodes=True;bs=[n for n in aco.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];bs.inputs['Base Color'].default_value=(.045,.050,.058,1);bs.inputs['Metallic'].default_value=.55;bs.inputs['Roughness'].default_value=.55
pist=bpy.data.materials.new('pistao');pist.use_nodes=True;bs=[n for n in pist.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];bs.inputs['Base Color'].default_value=(.55,.57,.60,1);bs.inputs['Metallic'].default_value=.9;bs.inputs['Roughness'].default_value=.28
o.data.materials.append(aco);o.data.materials.append(pist);PN={}
for q,s in((1,'L'),(-1,'R')):
    C,N,V,U=quadro(q);k=10 if q==1 else 20;P=PX.copy();P[:,0]=P[:,0] if q==1 else 900-P[:,0];P=(P-450)*.0004;cc=P.mean(0);P=P+(P-cc)/np.linalg.norm(P-cc,axis=1)[:,None]*.0022  # na borda de fora do vinco preto
    if q==-1:P=P[::-1]
    c2=P.mean(0);f2=lambda v:A([(A(v)-C)@U,(A(v)-C)@V])
    perto=lambda f:abs((A(f.calc_center_median())-C)@N)<.05 and f.normal.dot(Vector(N))>.05
    m=len(P)
    for i in range(m):
        a,b=P[i],P[(i+1)%m];lo,hi=np.minimum(a,b)-.004,np.maximum(a,b)+.004;fs=[]
        for f in bm.faces:
            if not perto(f):continue
            w=A([f2(v.co) for v in f.verts])
            if (w.max(0)>lo).all() and (w.min(0)<hi).all():fs.append(f)
        e=b-a;nr=U*e[1]-V*e[0];geo=list({x for f in fs for x in(*f.verts,*f.edges)})+fs
        bmesh.ops.bisect_plane(bm,geom=geo,dist=2e-5,plane_co=Vector(C+U*a[0]+V*a[1]),plane_no=Vector(nr))
    def dentro(p):
        r=[(P[(i+1)%m]-P[i])[0]*(p-P[i])[1]-(P[(i+1)%m]-P[i])[1]*(p-P[i])[0] for i in range(m)];return min(r)>-1e-6 or max(r)<1e-6
    pf=[f for f in bm.faces if perto(f) and dentro(f2(f.calc_center_median()))];ar=sum(f.calc_area() for f in pf)
    r=bmesh.ops.split(bm,geom=pf);pf=[x for x in r['geom'] if isinstance(x,bmesh.types.BMFace)];pv={v for f in pf for v in f.verts}
    for v in pv:v[pt]=k
    # poco: paredes para dentro e fundo
    bd=[e for e in bm.edges if len(e.link_faces)==1 and not e.verts[0][pt] and not e.verts[1][pt] and abs((A(e.verts[0].co)-C)@N)<.05 and np.linalg.norm(f2(e.verts[0].co)-c2)<.20]
    vs={v for e in bd for v in e.verts};nv={}
    assert all(sum(v in e.verts for e in bd)==2 for v in vs),'contorno aberto'
    for v in vs:
        w=f2(v.co);w=c2+(w-c2)*.93;d=(A(v.co)-C)@N;nv[v]=bm.verts.new(Vector(C+U*w[0]+V*w[1]+N*(d*.35-PROF)))
    top={v:bm.verts.new(v.co) for v in vs}
    ce=bm.verts.new(sum((v.co for v in nv.values()),Vector())/len(nv))
    for e in bd:
        l=e.link_loops[0];a,b=l.vert,l.link_loop_next.vert
        for fv in((top[b],top[a],nv[a],nv[b]),(nv[b],nv[a],ce)):f=bm.faces.new(fv);f.material_index=len(o.data.materials)-2;f.smooth=False
    # tampa: lado de dentro e borda
    be=[e for f in pf for e in f.edges if len(e.link_faces)==1];vn={v:v.normal.copy() for v in pv};iv={}
    for v in pv:
        w=c2+(f2(v.co)-c2)*.985;iv[v]=bm.verts.new(v.co-vn[v]*ESP);iv[v][pt]=k
    for f in pf:g=bm.faces.new([iv[v] for v in reversed(f.verts)]);g.material_index=len(o.data.materials)-2;g.smooth=True
    for e in be:l=e.link_loops[0];a,b=l.vert,l.link_loop_next.vert;r_=[bm.verts.new(x.co) for x in(b,a,iv[a],iv[b])];[x.__setitem__(pt,k) for x in r_];g=bm.faces.new(r_);g.material_index=len(o.data.materials)-2
    # eixo da dobradica: borda de tras; direcao do canhao guardado: centro de tras -> centro da frente
    sup=lambda w:A(ORI.ray_cast(Vector(C+U*w[0]+V*w[1]+N*.2),Vector(-N))[0])
    i0=[i for i in range(m) if abs((P[(i+1)%m]-P[i])[1])<.09 and P[i][1]<-.05 and P[(i+1)%m][1]<-.05][0];h1,h2=sup(c2+(P[i0]-c2)*.97),sup(c2+(P[(i0+1)%m]-c2)*.97)
    if (h2-h1)[0]<0:h1,h2=h2,h1
    PN[s]=dict(C=C,N=N,h1=h1,h2=h2,k=k);print('painel',s,len(pf),'faces, area',round(ar,4),'contorno',len(bd),len(vs),'dobradica',h1.round(3),h2.round(3))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-6)
# ---- canhoes: base e cano (cano entra na base), pistao que sobe do fundo do poco
CP=2.65e-1
with bpy.data.libraries.load('/root/w/tank/canhao.blend') as (de,pa):pa.objects=['canhao']
cn=pa.objects[0];cm=cn.data;cuv=cm.uv_layers.active.data;o.data.materials.append(cm.materials[0]);mi=len(o.data.materials)-1
cy=A([v.co for v in cm.vertices]);TC=.150;SL,SR=.62,.92  # corte base/cano (no eixo), escala no comprimento e no raio
LB=TC*SL;LC=(-cy[:,1].min()-TC)*SL
for q,s in((1,'L'),(-1,'R')):
    p=PN[s];C,N=p['C'],p['N'];c0=(p['h1']+p['h2'])/2;_,_,V,U=quadro(q);fr=(PX[[4,5,6,7]].mean(0)-450)*.0004*[q if q==1 else 1,1]
    if q==-1:fr[0]=-(PX[[4,5,6,7]].mean(0)[0]-450)*.0004
    c1=C+U*fr[0]+V*fr[1];L=(c1-c0);L-=N*(L@N);L/=np.linalg.norm(L);la=np.cross(L,N)
    # eixo guardado: LC de comprimento, centrado no painel, a .046 da superficie
    mp=C+U*0;mp=(c0+c1)/2;mp=mp-N*((mp-C)@N)-N*(.034);ini=mp-L*(LC/2)  # traseira do canhao guardado
    p.update(L=L,ini=ini,piv=ini+L*LB*.5);k=p['k'];mapa={}
    def poe(v,dy):t=-v[1]*SL-dy;return ini+L*t+la*(v[0]*SR)+N*(v[2]*SR)
    for f in cm.polygons:
        t=-np.mean([cy[i][1] for i in f.vertices]);cano=t>TC;vv=[]
        for i in f.vertices:
            key=(i,cano)
            if key not in mapa:mapa[key]=bm.verts.new(Vector(poe(cy[i],TC*SL if cano else 0)));mapa[key][pt]=k+(3 if cano else 2)
            vv.append(mapa[key])
        try:g=bm.faces.new(vv)
        except ValueError:continue  # face dupla da reducao
        g.material_index=mi;g.smooth=True
        for l,li in zip(g.loops,f.loop_indices):l[uvl].uv=cuv[li].uv
    # tampa de tras do canhao
    an=np.linspace(0,2*np.pi,17)[:-1];d0=[[bm.verts.new(Vector(ini+L*z_+la*np.cos(t)*r_+N*np.sin(t)*r_)) for t in an] for z_,r_ in((-.0015,.0255),(-.0015,.0305),(.007,.0315))]
    for w in d0:
        for v in w:v[pt]=k+2
    fv=[(d0[0][0],d0[0][i+1],d0[0][i]) for i in range(1,15)]+[(d0[j][i],d0[j][(i+1)%16],d0[j+1][(i+1)%16],d0[j+1][i]) for j in(0,1) for i in range(16)]
    for x in fv:g=bm.faces.new(x);g.material_index=mi-2;g.smooth=False
    # pistao: do meio da base para baixo
    e1,e2=la,L;R0,R1=.0135,.019
    for r0,z0,z1 in((R0,-.125,-.012),(R1,-.030,-.010)):
        an=np.linspace(0,2*np.pi,11)[:-1];a=[bm.verts.new(Vector(p['piv']+N*z0+(e1*np.cos(t)+e2*np.sin(t))*r0)) for t in an];b=[bm.verts.new(Vector(p['piv']+N*z1+(e1*np.cos(t)+e2*np.sin(t))*r0)) for t in an]
        for v in a+b:v[pt]=k+4
        for i in range(10):j=(i+1)%10;g=bm.faces.new((a[i],a[j],b[j],b[i]));g.material_index=mi-1;g.smooth=True
        for w in(b,a[::-1]):
            for i in range(1,9):g=bm.faces.new((w[0],w[i],w[i+1]));g.material_index=mi-1;g.smooth=False
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.verts.ensure_lookup_table();bm.verts.index_update();PT=A([v[pt] for v in bm.verts]);bm.normal_update();bm.verts.layers.int.remove(pt);bm.to_mesh(o.data);bm.free()
co,E=arr(o);n=len(co);x,y,z=co.T;ax=abs(x)
# canhao = componente conexo que tem o pescoco para cima
lab=np.zeros(n,int);cl=comps(E,np.ones(n,bool))
for q,k in((1,3),(-1,4)):
    m=canhao(co,q,-.004);ids,ct=np.unique(cl[m],return_counts=True)
    for i,c in zip(ids,ct):
        if c>.5*(cl==i).sum():lab[cl==i]=k
    print('canhao',q,(lab==k).sum())
NM={'L':10,'R':20};PCS=('Hatch',0),('Cannon',2),('Barrel',3),('Mount',4)
BN=['Root','Body','Pod.L','Pod.R','Gun.L','Gun.R']+[f'{b}.{s}' for s in'LR' for b,_ in PCS];W=np.zeros((n,len(BN)))
for k,b in((3,4),(4,5)):W[lab==k,b]=1
for s in'LR':
    for b,d in PCS:W[PT==NM[s]+d]=0;W[PT==NM[s]+d,BN.index(f'{b}.{s}')]=1
rest=(lab==0)&(PT==0)
w=ss(ax,.118,.152)  # 0 = corpo, 1 = lateral
w[(z<.11)&(ax>.13)]=1
W[rest,1]=1-w[rest];W[rest&(x>0),2]=w[rest&(x>0)];W[rest&(x<=0),3]=w[rest&(x<=0)]
print('mistos',((W[:,1]>.02)&(W[:,1]<.98)).sum())
NZ={}
for q,s in((1,'L'),(-1,'R')):
    p,a=eixo(q);pv=p+a*T0;m=lab==(3 if q==1 else 4);t=(co[m]-p)@a;NZ[s]=(pv,a,t.max()-T0)
    print(s,'pivo',pv.round(3),'comprimento',round(t.max()-T0,3))
B=[('Root',None,(0,0,0),(0,0,.08)),('Body','Root',(0,-.02,.21),(0,-.02,.31)),('Pod.L','Root',(.30,0,.13),(.30,0,.23)),('Pod.R','Root',(-.30,0,.13),(-.30,0,.23))]
for s in'LR':pv,a,L=NZ[s];B.append(('Gun.'+s,'Body',tuple(pv),tuple(pv+a*L)))
for s in'LR':
    p=PN[s];t=lambda a,d,l=.08:(tuple(a),tuple(A(a)+A(d)*l));hx=p['h2']-p['h1'];hx=hx/np.linalg.norm(hx)
    B+=[('Hatch.'+s,'Root',*t((p['h1']+p['h2'])/2,hx)),('Cannon.'+s,'Root',*t(p['piv'],p['L'])),('Barrel.'+s,'Root',*t(p['piv'],p['L'])),('Mount.'+s,'Root',*t(p['piv'],p['N']))]
    print('canhao',s,'pivo',p['piv'].round(3),'dir',p['L'].round(3),'base',round(LB,3),'cano',round(LC,3))
monta(o,B,W,BN,'Z_Metal_Tank','tank/rig.blend')
# normais da superficie original na borda do recorte (para o painel fechado parecer inteirico)
me=o.data;nl=A([c.vector for c in me.corner_normals]);me.calc_loop_triangles();ct=0
for f in me.polygons:
    if f.material_index:continue
    for l in f.loop_indices:
        v=A(me.vertices[me.loops[l].vertex_index].co)
        for q in(1,-1):
            C,N,_,_=quadro(q)
            if np.linalg.norm(v-C)<.17 and nl[l]@N>-.2:
                h,_,i,d=ORI.find_nearest(Vector(v))
                if d<.0015:
                    t=oco[oF[i]];M_=np.c_[t.T,];w=np.linalg.lstsq(np.r_[M_,np.ones((1,3))],np.r_[A(h),1],rcond=None)[0];n_=w@ono[oF[i]];nl[l]=n_/np.linalg.norm(n_);ct+=1
me.normals_split_custom_set([tuple(x) for x in nl]);print('normais originais',ct);bpy.ops.wm.save_as_mainfile(filepath='tank/rig.blend')
np.savez('tank/canhao.npz',LB=LB,LC=LC,**{f'{k}{s}':PN[s][k] for s in'LR' for k in('N','L','piv','ini')})
np.save('tank/lab.npy',np.where(lab>0,lab-1,(W[:,1]<.5).astype(int)))
