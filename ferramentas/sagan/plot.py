# vistas ortograficas da nuvem com cor, com grade para ler coordenadas
import numpy as np
from PIL import Image,ImageDraw
d=np.load('w/d.npz');co,F,fc=d['co'],d['F'],d['fc']
def view(ax,sg,rng,mask=None,S=900,name='x'):
    """ax=(horiz,vert,prof) sg: sinal da profundidade (maior=perto)"""
    (h0,h1),(v0,v1)=rng;k=S/(h1-h0);H=int((v1-v0)*k);im=Image.new('RGB',(S,H),(200,205,215));dr=ImageDraw.Draw(im)
    f=F if mask is None else F[mask];c=fc if mask is None else fc[mask];p=co[f];z=(p[:,:,ax[2]].mean(1)*sg);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;sh=.55+.45*np.clip(n[:,ax[2]]*sg,0,1)
    for i in np.argsort(z):
        q=[((a[ax[0]]-h0)*k,H-(a[ax[1]]-v0)*k) for a in p[i]];dr.polygon(q,fill=tuple(int(255*min(1,x**.45*sh[i])) for x in c[i]))
    st=.05
    for g in np.arange(np.ceil(h0/st)*st,h1,st):dr.line([((g-h0)*k,0),((g-h0)*k,H)],fill=(90,90,255));dr.text(((g-h0)*k+2,2),f'{g:.2f}',fill=(255,255,255))
    for g in np.arange(np.ceil(v0/st)*st,v1,st):dr.line([(0,H-(g-v0)*k),(S,H-(g-v0)*k)],fill=(90,90,255));dr.text((2,H-(g-v0)*k),f'{g:.2f}',fill=(255,255,255))
    return im
c=co[F].mean(1)
A=[view((0,2,1),-1,((-.5,.5),(0,.85))),view((1,2,0),1,((-.35,.5),(0,.85)),c[:,0]>.0),view((1,2,0),1,((-.35,.5),(0,.85)),c[:,0]<.0),view((0,1,2),-1,((-.5,.5),(-.35,.35)))]
W=sum(a.width for a in A[:2]);H=max(a.height for a in A[:2])+max(a.height for a in A[2:]);S=Image.new('RGB',(W,H));S.paste(A[0],(0,0));S.paste(A[1],(900,0));S.paste(A[2],(0,H//2+60));S.paste(A[3],(900,H//2+60));S.save('w/plot.png')
view((1,2,0),1,((-.32,.0),(.05,.45)),c[:,0]<.0).save('w/mouth.png')
