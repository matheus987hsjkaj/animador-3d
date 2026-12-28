# cabeca: aplaina a boca antiga, repinta, poe dentes, lingua e olhos novos
import bpy,numpy as np,json,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from scipy.ndimage import gaussian_filter1d as g1,gaussian_filter as gf
from scipy.sparse import coo_matrix,diags
S=__import__('sys').argv[1];A=np.array
bpy.ops.wm.open_mainfile(filepath=S+'/w/a.blend');o=[x for x in bpy.data.objects if x.type=='MESH' and len(x.data.vertices)>1000][0];me=o.data
d=np.load(S+'/w/d.npz');co=d['co'].copy();F=d['F'];E=d['E'];nm=list(d['names']);dm=d['W'].argmax(1);FR=json.load(open(S+'/w/fr.json'));f,l,u,O=[A(FR[k]) for k in 'fluO'];B3=np.stack([f,l,u])
n=len(co);nz=lambda v:v/np.linalg.norm(v)
an=np.radians(-64);FJ=A([np.cos(an),0,np.sin(an)]);UJ=A([-np.sin(an),0,np.cos(an)]);HG=A([.065,0,-.012])
hd=np.isin(dm,[nm.index('Head'),nm.index('Jaw')])
Ad=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();Ad=diags(1/np.asarray(Ad.sum(1)).ravel())@Ad
def part(q,low):  # coordenadas (s ao longo, l, h na direcao dos dentes)
    if low:r=q-HG;return np.c_[r@FJ,r[:,1],r@UJ]
    return np.c_[q[:,0],q[:,1],-q[:,2]]
RG={0:(.112,.243),1:(.030,.128)}
def vis(q,low):
    p=part(q,low);A_,B_,C_=p[F].transpose(1,0,2);c=(A_+B_+C_)/3;nn=np.cross(B_-A_,C_-A_);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    if low:nn=nn if True else nn
    k=hd[F].all(1)&(c[:,0]>RG[low][0]-.02)&(c[:,0]<RG[low][1])&(abs(c[:,1])<.075)
    k&=(c[:,2]>-.045)&(c[:,2]<-.002) if not low else (c[:,2]>-.012)&(c[:,2]<.04)
    fi=np.where(k)[0];t=BVHTree.FromPolygons(p.tolist(),F[fi].tolist())
    sg=np.sign(np.linalg.det(B3))*(1 if low else -1)
    ok=(nn[fi,2]*sg>.05);return fi,ok,c,p,nn*sg
def outline(low):
    fi,ok,c,p,_=vis(q0,low);fi=fi[ok];s=np.linspace(RG[low][0],RG[low][1],30);R_=[]
    for sg in(1,-1):
        w=[]
        for a in s:
            m=(abs(c[fi,0]-a)<.004)&(c[fi,1]*sg>-.012);w.append(np.percentile(c[fi][m,1]*sg,95) if m.sum()>3 else np.nan)
        w=A(w);k=np.isnan(w);w[k]=np.interp(s[k],s[~k],w[~k]);R_.append(np.minimum.accumulate(g1(w,1.2,mode='nearest')))
    return s,R_[0],R_[1]
def rel(low,s_,l_):  # posicao lateral relativa: +-1 = borda do labio; devolve tambem a meia largura
    s,a,b=OL[low];wa,wb=np.interp(s_,s,a),np.interp(s_,s,b);m=(wa-wb)/2;hw=(wa+wb)/2;return (l_-m)/hw,hw,m
q0=(co-O)@B3.T;OL={k:outline(k) for k in(0,1)}
for k in OL:print('contorno',k,np.c_[OL[k][0],OL[k][1],OL[k][2]][::5].round(4).tolist())
# 1) aplaina dentes velhos
q=q0.copy()
for low in(0,1):
    p=part(q0,low);s=OL[low][0];rl,hw,_m=rel(low,p[:,0],p[:,1]);ins=hd&(p[:,0]>s[0]-.012)&(p[:,0]<s[-1]-.004)&(abs(rl)*hw<hw-.0022)
    ins&=(p[:,2]>-.028)&(p[:,2]<.004) if not low else (p[:,2]>-.002)&(p[:,2]<.045)
    for _ in range(250):q[ins]=(Ad@q)[ins]
    print('aplainados',low,ins.sum(),'maior mudanca',np.linalg.norm(q-q0,axis=1).max().round(4))
co=O+q@B3;me.vertices.foreach_set('co',co.ravel())
# 2) pintura da boca
IM={k:[i for i in bpy.data.images if k in i.name][0] for k in('BaseColor','Metallic','Normal')}
PX={k:A(i.pixels[:],np.float32).reshape(i.size[1],i.size[0],4) for k,i in IM.items()};H,W=PX['BaseColor'].shape[:2]
UV=A([[me.uv_layers.active.data[i].uv[:] for i in p.loop_indices] for p in me.polygons]);inner=set()
for low in(0,1):
    s=OL[low][0];fi,ok,c,p,nn=vis(q,low);rl,hw,_m=rel(low,c[:,0],c[:,1])
    for i in np.where(hd[F].all(1)&(c[:,0]>s[0]-.045)&(c[:,0]<s[-1]-.003))[0]:
        if nn[i,2]<=.03 or abs(rl[i])*hw[i]>hw[i]-.0008:continue
        if not((-.045<c[i,2]<-.004) if not low else (-.012<c[i,2]<.04)):continue
        inner.add((i,low))
        P=UV[i]*[W,H];lo=np.floor(P.min(0)-3).astype(int);hi=np.ceil(P.max(0)+3).astype(int);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));pt=np.c_[X.ravel()+.5,Y.ravel()+.5]
        M=np.c_[P[0]-P[2],P[1]-P[2]]
        if abs(np.linalg.det(M))<1e-6:continue
        ab=np.linalg.solve(M,(pt-P[2]).T).T;b=np.c_[ab,1-ab.sum(1)];D_=abs(np.linalg.det(M));hh=A([D_/max(np.linalg.norm(P[(j+1)%3]-P[(j+2)%3]),1e-6) for j in range(3)]);k=(b*hh).min(1)>-1.3
        if not k.any():continue
        ps=b[k]@p[F[i]];x=np.clip((ps[:,0]-(s[0]-.03))/(s[-1]-s[0]+.03),0,1);e=np.clip(abs(rel(low,ps[:,0],ps[:,1])[0]),0,1)
        cor=A([.20,.03,.05])+(A([.62,.20,.24])-A([.20,.03,.05]))*(x**.7)[:,None];cor=cor*(.80+.35*e**2)[:,None]*(1+.10*np.sin(ps[:,0]*900))[:,None]
        yy,xx=Y.ravel()[k]%H,X.ravel()[k]%W;PX['BaseColor'][yy,xx,:3]=cor;PX['Metallic'][yy,xx,1]=.42;PX['Metallic'][yy,xx,2]=0;PX['Normal'][yy,xx,:3]=(.5,.5,1)
print('faces pintadas',len(inner))
for k,i in IM.items():
    j=bpy.data.images.new('tmp'+k,W,H);j.pixels.foreach_set(PX[k].ravel());j.scale(1024,1024);j.filepath_raw=S+f'/w/{k}.jpg';j.file_format='JPEG';j.save();bpy.data.images.remove(j)
    j=bpy.data.images.load(S+f'/w/{k}.jpg');j.colorspace_settings.name=i.colorspace_settings.name
    for nd in me.materials[0].node_tree.nodes:
        if nd.type=='TEX_IMAGE' and nd.image==i:nd.image=j
    bpy.data.images.remove(i);j.name=k;j.pack()
# 3) pecas novas: um so material com atlas
TV,TF,TU,TB=[],[],[],[]
def back(p,low):  # -> mundo
    p=np.atleast_2d(p);r=HG+p[:,:1]*FJ+p[:,1:2]*A([0,1,0])+p[:,2:]*UJ if low else np.c_[p[:,0],p[:,1],-p[:,2]];return O+r@B3
def emit(v,fs,uv,b):k=len(TV);TV.extend(v);TF.extend([tuple(j+k for j in x) for x in fs]);TU.extend(uv);TB.extend([b]*len(v))
IV,RD=(.625,.75),(.625,.25)
for low,(hgt,rad,sp,inset) in {0:(.0145,.0032,.0098,.0040),1:(.0125,.0029,.0092,.0036)}.items():
    s,wa,wb=OL[low];wa,wb=wa.copy(),wb.copy();wa[-1]=(wa[-1]-wb[-1])/2;wb[-1]=-wa[-1]
    c=np.r_[np.c_[s,wa],np.c_[s,-wb][::-1][1:]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];x=np.linspace(0,L[-1],300);c=np.c_[np.interp(x,L,c[:,0]),np.interp(x,L,c[:,1])];c=g1(c,6,axis=0,mode='nearest')
    t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.c_[-t[:,1],t[:,0]];nn*=np.sign(nn[150,0]);c=c-nn*inset;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];N=int(L[-1]/sp);N-=N%2
    p=part(q,low);tr=BVHTree.FromPolygons(p.tolist(),F.tolist());k=0
    for i in range(N):
        a=(i+.5)*L[-1]/N;y=A([np.interp(a,L,c[:,j]) for j in(0,1)]);no=nz(A([np.interp(a,L,nn[:,j]) for j in(0,1)]));fr=abs(a/L[-1]-.5)*2
        h=tr.ray_cast(V((*y,.045 if not low else .03)),V((0,0,-1)),.09)
        if h[0] is None:print('sem base',low,i,y.round(3));continue
        sc=(.92+.42*np.exp(-((fr-.22)/.09)**2)+.10*(i%2))*(1-.42*max(0,fr-.55)/.45);H_=hgt*sc;r=rad*sc**.6;b=A(h[0])-[0,0,r*.8];out=A([*no,0]);e1=nz(np.cross([0,0,1.],out));k+=1;v=[]
        for z,rr in((0,1.),(.45,.80),(.8,.38)):
            for j in range(6):
                th=j*np.pi/3;v.append(b+A([0,0,H_*z])+(e1*np.cos(th)+out*np.sin(th))*r*rr+out*H_*(.16*np.sin(z*np.pi*.8)-.10*z)-A([H_*.10*z*z,0,0]))
        v.append(b+A([0,0,H_])-out*H_*.12-A([H_*.12,0,0]));fs=[]
        for a_ in(0,6):
            for j in range(6):fs+=[(a_+j,a_+(j+1)%6,a_+6+(j+1)%6,a_+6+j)]
        fs+=[(12+j,12+(j+1)%6,18) for j in range(6)]
        emit(list(back(v,low)),fs,[(IV[0],IV[1]-.18+.30*z) for z in [0]*6+[.45]*6+[.8]*6+[1]],'Jaw' if low else 'Head')
    print('dentes',low,k)
# lingua
p=part(q,1);tr=BVHTree.FromPolygons(p.tolist(),F.tolist());v=[];fs=[];uv=[];st=np.linspace(.018,.092,10);zs=[]
for a in np.linspace(.034,.092,30):
    h=tr.ray_cast(V((a,0,.045)),V((0,0,-1)),.09);zs.append(h[0][2] if h[0] else np.nan)
print('lingua z',np.round(zs[::4],4));zs=A(zs);K_=np.isnan(zs);zs[K_]=np.interp(np.where(K_)[0],np.where(~K_)[0],zs[~K_])
for i,a in enumerate(st):
    x=i/9;z=np.interp(a,np.linspace(.034,.092,30),zs)+.0005+.008*x**2.2-.024*max(0,1-x*4);wd=.0150*(1-x**3.5*.82)*(1-.45*max(0,1-x*4));th=.0055*(1-.6*x)
    for j in range(8):t=2*np.pi*j/8;zz=np.sin(t)*th-(.0022*np.exp(-(np.cos(t)/.35)**2) if np.sin(t)>0 else 0);v.append((a,rel(1,a,0)[2]+np.cos(t)*wd,z+zz));uv.append((RD[0],.06+.36*x))
for i in range(9):
    for j in range(8):fs.append((8*i+j,8*i+(j+1)%8,8*i+8+(j+1)%8,8*i+8+j))
fs.append(tuple(range(72,80)));emit(list(back(v,1)),fs,uv,'Jaw')
# olhos: placa abaulada que segue a superficie
C=A([.1285,.0655]);T0=np.radians(-33);ax=A([np.cos(T0),np.sin(T0)]);ay=A([-np.sin(T0),np.cos(T0)]);RX,RY=.0185,.0108
def lid(x):return np.interp(x,[-1,-.6,0,.5,1],[0,.74,.72,.42,0]),-np.interp(x,[-1,-.5,0,.6,1],[0,.72,1,.80,0])
tq=BVHTree.FromPolygons(q.tolist(),F.tolist())
for sg in(1,-1):
    v=[];uv=[];nx,ny=15,8
    for i in range(nx):
        x=-1+2*i/(nx-1);x=np.sin(x*np.pi/2);hi,lo_=lid(x)
        for j in range(ny):
            y=lo_+(hi-lo_)*j/(ny-1);pq=C+ax*x*RX+ay*y*RY;hs=[]
            for dx in(-.004,0,.004):
                for dy in(-.004,0,.004):
                    r=tq.ray_cast(V((pq[0]+dx,sg*.2,pq[1]+dy)),V((0,-sg,0)),.3);hs.append(abs(r[0][1]))
            e=max(0,1-(x*x))*(1-abs(2*j/(ny-1)-1)**2.5);r0=max(hs[4],np.mean(hs));v.append((pq[0],sg*(r0-.0008*(e<=1e-6)+.0010*(e>1e-6)+.0042*e**.6),pq[1]));uv.append((.25+.235*x,.5+.47*y))
    fs=[(i*ny+j,i*ny+ny+j,i*ny+ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]
    if sg<0:fs=[x[::-1] for x in fs]
    emit([O+A(x)@B3 for x in v],fs,uv,'Head')
# atlas 512x256: olho (metade esquerda), marfim e vermelho
aw,ah=512,256;yy,xx=np.mgrid[0:ah,0:aw];U=(xx+.5)/aw;Vv=(yy+.5)/ah;P=np.ones((ah,aw,4));EM=np.zeros((ah,aw,4));EM[...,3]=1
x=(U-.25)/.235;y=(Vv-.5)/.47;hi=np.interp(x[0],np.linspace(-1,1,50),[lid(k)[0] for k in np.linspace(-1,1,50)]);lo_=np.interp(x[0],np.linspace(-1,1,50),[lid(k)[1] for k in np.linspace(-1,1,50)])
X=x*RX;Y=y*RY;R=np.hypot(X-.0010,Y+.0002)/.0092;th=np.arctan2(Y,X);ss=lambda t,a,b:np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1))
c=np.ones((ah,aw,3))*A([.74,.83,.93]);iris=A([.02,.16,.70])+(A([.20,.68,1.])-A([.02,.16,.70]))*(ss(-Y/.0092,-.7,.9))[...,None];iris=iris*(1+.16*np.sin(th*26)*ss(R,.3,.7))[...,None]
k=1-ss(R,.92,1.0);c=c*(1-k[...,None])+iris*k[...,None];rim=np.exp(-((R-.95)/.10)**2)[...,None];c=c*(1-rim*.9)+A([.01,.03,.18])*rim*.9
pu=1-ss(np.hypot((X-.0010)/.62,Y+.0002)/.0062,.85,1.);c=c*(1-pu[...,None])+A([.0,.005,.03])*pu[...,None]
hl=(1-ss(np.hypot(X+.0016,Y-.0034)/.0025,.75,1.))+.8*(1-ss(np.hypot(X-.0044,Y+.0046)/.0013,.7,1.));hl=np.clip(hl,0,1);c=c*(1-hl[...,None])+hl[...,None]
up=hi[None]-y;dn=y-lo_[None];ed=np.minimum(up*.75,dn);bd=1-ss(ed,.10,.24);c=c*(1-.35*(1-ss(up,.1,.6)))[...,None];c=c*(1-bd[...,None])+A([.01,.03,.08])*bd[...,None]
gl=(k*(1-pu)*.95+hl*.8)*(1-bd);L_=U<.5;P[...,:3]=np.where(L_[...,None],np.clip(c,0,1),0);EM[...,:3]=np.where(L_[...,None],np.clip(c*gl[...,None],0,1),0)
iv=(U>=.5)&(Vv>=.5);z=ss(Vv,.56,.88);col=A([.80,.70,.52])+(A([.99,.98,.94])-A([.80,.70,.52]))*z[...,None];P[...,:3]=np.where(iv[...,None],col,P[...,:3]);EM[...,:3]=np.where(iv[...,None],col*.10,EM[...,:3])
rd=(U>=.5)&(Vv<.5);col=A([.42,.07,.10])+(A([.85,.33,.36])-A([.42,.07,.10]))*ss(Vv,.05,.42)[...,None];P[...,:3]=np.where(rd[...,None],col,P[...,:3])
def img(nme,p):i=bpy.data.images.new(nme,aw,ah);i.pixels.foreach_set(p.astype(np.float32).ravel());i.filepath_raw=S+f'/w/{nme}.png';i.file_format='PNG';i.save();i.pack();return i
mt=bpy.data.materials.new('Dentes_Olhos');mt.use_nodes=True;N_=mt.node_tree;b=[x for x in N_.nodes if x.type=='BSDF_PRINCIPLED'][0];b.inputs['Roughness'].default_value=.22;b.inputs['Metallic'].default_value=0
for i,s_ in((img('det_cor',P),'Base Color'),(img('det_luz',EM),'Emission Color')):t=N_.nodes.new('ShaderNodeTexImage');t.image=i;N_.links.new(t.outputs[0],b.inputs[s_])
b.inputs['Emission Strength'].default_value=.9
tm=bpy.data.meshes.new('Detalhes');tm.from_pydata([tuple(x) for x in TV],[],TF);uvl=tm.uv_layers.new(name='UVMap')
for p_ in tm.polygons:
    p_.use_smooth=True
    for li in p_.loop_indices:uvl.data[li].uv=TU[tm.loops[li].vertex_index]
tm.materials.append(mt);to=bpy.data.objects.new('Detalhes',tm);bpy.context.scene.collection.objects.link(to)
bm=bmesh.new();bm.from_mesh(tm);bmesh.ops.recalc_face_normals(bm,faces=[x for x in bm.faces if len(x.verts)!=4 or TB[0]] );bm.to_mesh(tm);bm.free()
# olhos: normal para fora
dd=A([x.co for x in tm.vertices]);bm=bmesh.new();bm.from_mesh(tm)
for x in bm.faces:
    c_=(A(x.calc_center_median())-O)@B3.T
    if c_[2]>.045 and (A(x.normal)@l)*c_[1]<0:x.normal_flip()
bm.to_mesh(tm);bm.free()
print('tris detalhes',sum(len(p.vertices)-2 for p in tm.polygons))
np.savez(S+'/w/t.npz',TB=A(TB),co=co)
for x in list(bpy.data.objects):
    if x.name.startswith('Ico'):bpy.data.objects.remove(x)
o.name=o.data.name='Corpo';o.parent=None;o.modifiers.clear();o.data.materials[0].name='BlueEyes'
bpy.data.objects.remove(bpy.data.objects['Armature'])
for p_ in me.polygons:p_.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/t.blend')
ar=bpy.data.objects.new('A',bpy.data.armatures.new('A'));bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT');e=ar.data.edit_bones.new('r');e.tail=(0,0,.1);bpy.ops.object.mode_set(mode='OBJECT')
for x in(o,to):x.vertex_groups.clear();x.vertex_groups.new(name='r').add(list(range(len(x.data.vertices))),1,'REPLACE');x.parent=ar;x.modifiers.new('a','ARMATURE').object=ar
bpy.ops.export_scene.gltf(filepath=S+'/v2/m/t.glb',export_format='GLB')
