import bpy,sys,numpy as np,json,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
S=sys.argv[1];d=np.load(S+'/w/d.npz');nm=list(d['names']);dm=d['W'].argmax(1);FR=json.load(open(S+'/w/fr.json'))
bpy.ops.wm.open_mainfile(filepath=S+'/w/a.blend');o=bpy.data.objects['blue eyes ultimate'];me=o.data
co=d['co'].copy();F=d['F'];nz=lambda v:v/np.linalg.norm(v)
UV=np.array([[me.uv_layers.active.data[l].uv[:] for l in p.loop_indices] for p in me.polygons])
HB={'C':('Head','Jaw',1),'L':('LeftHead','LeftHeadJaw',-1),'R':('RightHead','RightHeadJaw',1)}
nv,nf,nu,ntag=[],[],[],[];base=len(co);TV,TF,TB=[],[],[]
def visf(fi,dr):  # faces vistas a partir de dr
    t=BVHTree.FromPolygons([V(x) for x in co],[tuple(F[i]) for i in fi]);A,B,C=co[F[fi]].transpose(1,0,2);c=(A+B+C)/3;n=np.cross(B-A,C-A);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    ok=np.array([ (n[i]@dr>.05) and t.ray_cast(V(c[i]+dr*2e-4),V(dr),.012)[0] is None for i in range(len(fi))]);return fi[ok],c[ok],t
def outline(P,sid,T,s0):
    # largura por estacao (lado bom), simetrizada
    s=np.linspace(s0,T,26);w=[]
    for a in s:
        m=abs(P[:,0]-a)<.0022;w.append(np.percentile(np.abs(P[m,1]),97) if m.sum()>2 else np.nan)
    w=np.array(w);k=np.isnan(w);w[k]=np.interp(s[k],s[~k],w[~k]);w=np.convolve(np.r_[w[0],w,w[-1]],[.25,.5,.25],'valid');w[-1]=0
    return s,w
b_=None
def cones(k,part,s,w,T,ax,f,l,O,tree,inset,sp,hgt,rad):
    # curva fechada na ponta: usa parametro ao longo do contorno
    p=np.c_[np.r_[s,s[::-1][1:]],np.r_[w,-w[::-1][1:]]];ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    u=np.linspace(0,ln[-1],200);q=np.c_[np.interp(u,ln,p[:,0]),np.interp(u,ln,p[:,1])]
    from scipy.ndimage import gaussian_filter1d as g
    q=g(q,5,axis=0,mode='nearest');t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nrm=np.c_[-t[:,1],t[:,0]]
    if (nrm[100]@[1,0])<0:nrm=-nrm
    qi=q-nrm*inset;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(qi,axis=0),axis=1))];N=int(L[-1]/sp);n0=0
    order=sorted(range(N),key=lambda i:abs(i+.5-N/2));last={}
    for i in order:
        a=(i+.5)*L[-1]/N;c0=np.array([np.interp(a,L,qi[:,j]) for j in(0,1)]);nn=np.array([np.interp(a,L,nrm[:,j]) for j in(0,1)]);sd=i+.5>N/2;h=[None]
        for ex in(0,.0012,.0024,.0036,.0048):
            c=c0-nn*ex;pt=O+f*c[0]+l*c[1];h=tree.ray_cast(V(pt+ax*hz[k,part]),V(-ax),.08)
            if h[0] is None:continue
            hh=(np.array(h[0])-O)@ax
            if sd in last and abs(hh-last[sd])>(.0052 if part==b_ else .003):h=[None];continue
            last[sd]=hh;break
        if h[0] is None:continue
        b=np.array(h[0]);out=nz(f*nn[0]+l*nn[1]);fr=abs(a/L[-1]-.5)*2   # 0 na ponta
        sc=(1.0+.45*np.exp(-((fr-.17)/.07)**2))*(1-.35*max(0,fr-.7)/.3);H=hgt*sc;r=rad*(sc**.6);d_=nz(ax+out*.12);b=b-ax*r*.7
        e1=nz(np.cross(d_,out));e2=np.cross(e1,d_);b0=len(TV)
        for z_,rr in((0,1.),(.5,.74)):
            for j in range(6):
                an=j*np.pi/3;TV.append(b+d_*H*z_+(e1*np.cos(an)+e2*np.sin(an)*1.1)*r*rr-out*H*.05*z_)
        TV.append(b+d_*H-out*H*.16);n0+=1
        for j in range(6):
            j2=(j+1)%6;TF.extend([(b0+j,b0+j2,b0+6+j2),(b0+j,b0+6+j2,b0+6+j),(b0+6+j,b0+6+j2,b0+12)])
        TB.extend([part]*13)
    return n0
hz={}
kill=set()
for k,(a,b,g) in HB.items():
    b_=b;O,f,l,u,fj,uj=[np.array(FR[k][q]) for q in('o','f','l','u','fj','uj')];ia,ib=nm.index(a),nm.index(b);T=FR[k]['Tl'];Tu=FR[k]['Tu']
    jf=np.where(np.isin(dm[F],[ia,ib]).all(1))[0];c=co[F[jf]].mean(1)-O
    # mandibula = abaixo do plano da boca aberta (bissetriz)
    bis=nz(f+fj);nb=nz(np.cross(l,bis));nb=nb if nb@u>0 else -nb
    low=jf[((c@nb<0)|((dm[F[jf]]==ib).sum(1)>1))&(c@fj>T-.058)];upp=jf[(c@nb>0)&(c@f>Tu-.062)]
    vi,vc,t=visf(low,uj);r=vc-O;s=r@fj;y=r@l;H_=r@uj
    ins=s>T-.043
    good=ins&(y*g>-.0004);P=np.c_[s[good],y[good]*g]
    # remendo espelhado
    gf=vi[good];M=np.eye(3)-2*np.outer(l,l);vs=np.unique(F[gf]);mp={v:base+len(nv)+i for i,v in enumerate(vs)}
    # altura do lado ruim baixa para nao furar o remendo
    tg=BVHTree.FromPolygons([V(O+M@(x-O)) for x in co],[tuple(F[i]) for i in gf])
    bad=np.unique(F[vi[ins&(y*g<.0004)]]);cnt=0
    for v in bad:
        h=tg.ray_cast(V(co[v]+uj*.03),V(-uj),.06)
        if h[0] is not None:
            dh=(np.array(h[0])-co[v])@uj
            if dh<.0022:co[v]+=uj*(dh-.0022);cnt+=1
    nv+= [O+M@(co[v]-O)+uj*.0002 for v in vs];nf+=[tuple(mp[v] for v in F[i][::-1]) for i in gf];nu+=[UV[i][::-1] for i in gf];ntag+=[b]*len(vs)
    allc=np.r_[co,np.array(nv)];tree=BVHTree.FromPolygons([V(x) for x in allc],[tuple(F[i]) for i in low]+[q for q in nf if q[0]>=base+len(nv)-len(vs)])
    s_,w_=outline(P,g,T,T-(.031 if k=='L' else .040));hz[k,b]=np.percentile(H_,99)+.012
    n1=cones(k,b,s_,w_,T,uj,fj,l,O,tree,.0030,.0043,.0050,.00165)
    vi,vc,t=visf(upp,-u);r=vc-O;s=r@f;y=r@l;hz[k,a]=-(np.percentile(r@u,1))+.012
    s_,w_=outline(np.c_[s,y],1,Tu,Tu-.052);n2=cones(k,a,s_,w_,Tu,-u,f,l,O,t,.0026,.0043,.0050,.0017)
    print(k,'remendo',len(gf),'rebaixados',cnt,'dentes baixo/cima',n1,n2)
# monta malha final
names=nm;Vn=np.r_[co,np.array(nv)]
me2=bpy.data.meshes.new('corpo');me2.from_pydata(Vn.tolist(),[],[tuple(map(int,x)) for x in F]+[tuple(map(int,q)) for q in nf])
ul=me2.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.r_[UV.reshape(-1,2),np.array(nu).reshape(-1,2)].ravel());me2.materials.append(me.materials[0])
print('validate',me2.validate())
ob=bpy.data.objects.new('Corpo',me2);bpy.context.scene.collection.objects.link(ob)
tm=bpy.data.meshes.new('Dentes');tm.from_pydata([tuple(x) for x in TV],[],TF);tm.validate();bm=bmesh.new();bm.from_mesh(tm);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(tm);bm.free()
mt=bpy.data.materials.new('Dentes');mt.use_nodes=True;bs=mt.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.80,.81,.80,1);bs.inputs['Roughness'].default_value=.35;tm.materials.append(mt)
to=bpy.data.objects.new('Dentes',tm);bpy.context.scene.collection.objects.link(to)
for x in(me2,tm):
    for p in x.polygons:p.use_smooth=True
Wn=np.r_[dm,[nm.index(x) for x in ntag]].astype(int)
np.savez(S+'/w/t.npz',dm=Wn,TB=np.array(TB),nbase=base)
for x in list(bpy.data.objects):
    if x not in(ob,to):bpy.data.objects.remove(x)
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/t.blend')
# versao de visualizacao com um osso
ar=bpy.data.objects.new('A',bpy.data.armatures.new('A'));bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT');e=ar.data.edit_bones.new('r');e.tail=(0,0,.1);bpy.ops.object.mode_set(mode='OBJECT')
for x in(ob,to):x.vertex_groups.new(name='r').add(list(range(len(x.data.vertices))),1,'REPLACE');x.parent=ar;x.modifiers.new('a','ARMATURE').object=ar
bpy.ops.export_scene.gltf(filepath=S+'/v/m/t.glb',export_format='GLB',export_image_format='JPEG')
