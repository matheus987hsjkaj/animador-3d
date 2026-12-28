import bpy,sys,numpy as np,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
S=sys.argv[1];d=np.load(S+'/w/d.npz');co=d['co'];nm=list(d['names']);dm=d['W'].argmax(1);FR=json.load(open(S+'/w/fr.json'))
bpy.ops.wm.open_mainfile(filepath=S+'/w/a.blend');o=bpy.data.objects['blue eyes ultimate'];me=o.data
im=bpy.data.images['blue eyes ultimate_0_BaseColor'];w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
F=d['F'];uv=np.array([[me.uv_layers.active.data[l].uv[:] for l in p.loop_indices] for p in me.polygons])
nz=lambda v:v/np.linalg.norm(v)
HB={'C':('Head','Jaw'),'L':('LeftHead','LeftHeadJaw'),'R':('RightHead','RightHeadJaw')};rows=[]
for k,(a,b) in HB.items():
    f,l,u,O=[np.array(FR[k][q]) for q in('f','l','u','o')]
    ims=[]
    for low in(1,0):
        # mandibula de baixo: vertices do osso Jaw ; direcao estimada pela ponta mais distante
        bn=[nm.index(b)] if low else [nm.index(a)]
        fm=np.isin(dm[F],[nm.index(a),nm.index(b)]).all(1);fi=np.where(fm)[0]
        if low:
            p=co[dm==nm.index(b)];r=p-O;tip=p[np.argmax(r@f*.8-r@u*.7)];fj=nz((tip-O)-((tip-O)@l)*l);uj=np.cross(l,fj);uj=uj if uj@u>0 else -uj
            FR[k]['fj']=fj.tolist();FR[k]['uj']=uj.tolist();T=(tip-O)@fj;hf,hu=fj,uj;start=.0;dirr=-uj
            tree=BVHTree.FromPolygons([V(x) for x in co],[tuple(F[i]) for i in fi])
        else:hf,hu=f,u;dirr=u;p=co[dm==nm.index(a)];T=((p-O)@f).max()
        R=300;img=np.zeros((R,R,3));hm=np.full((R,R),np.nan)
        for i in range(R):
            s=T+.004-i/R*.13
            for j in range(R):
                q=O+hf*s+l*((j/R-.5)*.1)
                # origem do raio no vao da boca: a meio caminho entre maxilas
                st=q+hu*(.0+ (0.045 if low else -.045)*max(s,0)/T*1.0) if True else q
                r=tree.ray_cast(V(st),V(dirr),.09)
                if r[0] is None:continue
                fi0=fi[r[2]];A,B,C=co[F[fi0]];M=np.linalg.lstsq(np.c_[A-C,B-C],np.array(r[0])-C,rcond=None)[0];t=uv[fi0][0]*M[0]+uv[fi0][1]*M[1]+uv[fi0][2]*(1-M.sum())
                img[i,j]=px[int(t[1]*h)%h,int(t[0]*w)%w,:3];hm[i,j]=(np.array(r[0])-O)@hu
        img=np.clip(img*1.4,0,1)
        g=(hm-np.nanpercentile(hm,2))/(np.nanpercentile(hm,98)-np.nanpercentile(hm,2));g=np.nan_to_num(np.clip(g,0,1));ims+=[img,np.repeat(g[...,None],3,2)]
        FR[k]['T'+'ul'[low]]=float(T)
    rows.append(np.concatenate(ims,1))
A=np.concatenate(rows,0);H,W_=A.shape[:2];bi=bpy.data.images.new('m',W_,H);pp=np.ones((H,W_,4));pp[...,:3]=A[::-1];bi.pixels=pp.ravel();bi.filepath_raw=S+'/v/out/maps.png';bi.file_format='PNG';bi.save()
json.dump(FR,open(S+'/w/fr.json','w'))
W=d['W'];E=d['E']
par={x.name:x.parent.name for x in bpy.data.objects['Armature'].data.bones if x.parent}
for c,p in par.items():
    if c in nm and p in nm:
        e=E[((dm[E]==nm.index(c)).any(1))&((dm[E]==nm.index(p)).any(1))]
        if len(e):print(c,'<',p,len(e),co[e].reshape(-1,3).mean(0).round(3))
        else:print(c,'<',p,'sem fronteira')
for i,x in enumerate(nm):print(x,(dm==i).sum(),end='; ')
