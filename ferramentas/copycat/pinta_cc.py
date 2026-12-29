# tira da textura as manchas que o Tripo projetou atras do espelho e da mao, e reduz para ~30 mil tris. b.blend -> c.blend
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.ndimage import binary_dilation,gaussian_filter1d,distance_transform_edt as edt
bpy.ops.wm.open_mainfile(filepath='cc/b.blend');o=bpy.data.objects['Copycat'];me=o.data;K=open('cc/pecas.txt').read().split();kx={k:i for i,k in enumerate(K)}
co,E=arr(o);n=len(co);lab=np.zeros(n,np.int32);me.attributes['peca'].data.foreach_get('value',lab)
im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];S=im.size[0];px=np.empty(S*S*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(S,S,4)
L=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',L);uv=np.zeros(len(L)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
ls=np.zeros(len(me.polygons),int);me.polygons.foreach_get('loop_start',ls);T=np.stack([ls,ls+1,ls+2],1)
P=np.full((S,S,3),np.nan);LB=np.full((S,S),-1)
for t in T:
    u=uv[t]*S-.5;v=L[t];x0,y0=np.floor(u.min(0)-.5).astype(int);x1,y1=np.ceil(u.max(0)+.5).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S-1),min(y1,S-1)
    if x1<x0 or y1<y0:continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));a,b,c=u;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9:continue
    w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2;ok=(np.minimum(np.minimum(w0,w1),w2)>-.12)
    q=w0[...,None]*co[v[0]]+w1[...,None]*co[v[1]]+w2[...,None]*co[v[2]];yy,xx=Y[ok],X[ok];nv=np.isnan(P[yy,xx,0]);P[yy[nv],xx[nv]]=q[ok][nv];LB[yy[nv],xx[nv]]=np.bincount(lab[v]).argmax()
x,y,z=P[...,0],P[...,1],P[...,2];C=px[...,:3].copy();r,g,b=[C[...,i] for i in range(3)];is_=lambda k:LB==kx[k]
azul=(b>r*1.7)&(b>g*1.7);rox=(r>g*.95)|((b>g*1.12)&(r>.18))
def perfil(m,sg,st=.002):
    h=np.arange(np.nanmin(z[m]),np.nanmax(z[m])+st,st);k=((z[m]-h[0])/st).astype(int);f=np.full((len(h),3),np.nan)
    for i in range(len(h)):
        q=C[m][k==i]
        if len(q)>5:f[i]=np.median(q,0)
    ok=~np.isnan(f[:,0]);f=np.stack([np.interp(h,h[ok],f[ok,j]) for j in range(3)],1);f=gaussian_filter1d(f,sg,axis=0) if sg else f
    return lambda v:np.stack([np.interp(v,h,f[:,j]) for j in range(3)],-1)
tot=0
# barriga: so onde a cor foge da faixa daquela altura
m=is_('tronco')&(y<.03)&(z>.340)&(z<.53)&(abs(x)<.095);lim=m&(abs(x)>.055);F=perfil(lim&~rox,0);dif=np.linalg.norm(C-np.where(m[...,None],F(np.nan_to_num(z)),0),axis=-1)
s=m&(abs(x)<.066)&((dif>.10)|rox);s=binary_dilation(s,iterations=3)&m;C[s]=F(z[s]);tot+=s.sum();print('barriga',s.sum(),'de',m.sum())
# rosto vazio: passa liso do lilas ao escuro, sem o risco e sem a borda recortada
m=(is_('bola'))&(y<-.010)&(z>.63)&(z<.835)&~((b>r*2.6)&(b>.35))&(np.hypot(x,y-.08)<.165);cn=m&(abs(x)<.13);F=perfil(cn&(abs(x)<.10),7);w=np.clip((-.012-y)/.03,0,1)*np.clip((.145-abs(x))/.03,0,1);w=np.where(m,w,0)[...,None]
C=np.where(m[...,None],C*(1-w)+F(np.nan_to_num(z))*w,C);print('rosto',int((w>0).sum()))
# margem: texel vazio copia o vizinho pintado
vz=LB<0;ix=edt(vz,return_distances=False,return_indices=True);d=edt(vz);q=vz&(d<4);C[q]=C[ix[0][q],ix[1][q]]
px[...,:3]=C;im.pixels.foreach_set(px.ravel());im.update();im.pack()
bpy.context.view_layer.objects.active=o;o.select_set(True);md=o.modifiers.new('d','DECIMATE');md.ratio=29850/len(me.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
at=o.data.attributes.get('peca')
if at:o.data.attributes.remove(at)
print('tris',len(o.data.polygons));bpy.ops.wm.save_as_mainfile(filepath='cc/c.blend')
