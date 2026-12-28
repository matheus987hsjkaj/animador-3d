import numpy as np,json
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from PIL import Image,ImageDraw
S=__import__('sys').argv[1]
d=np.load(S+'/w/d.npz');co=d['co'];F=d['F'];nm=list(d['names']);dm=d['W'].argmax(1);D=np.load(S+'/w/geo.npz')['pescoco']
nz=lambda v:v/np.linalg.norm(v)
m=np.isin(dm,[nm.index('Head')])&(co[:,1]<-.36);p=co[m];t=cKDTree(co[np.isin(dm,[nm.index('Head'),nm.index('Jaw')])])
f0=nz(np.array([-.10,-.19,-.17]));best=None
l0=nz(np.cross(f0,[0,0,1]));u0=np.cross(l0,f0)
for an in np.linspace(-.6,.6,7):
    n0=l0*np.cos(an)+u0*np.sin(an)
    def J(x):
        n=nz(x[:3]);r=p-2*((p@n)-x[3])[:,None]*n;return np.minimum(t.query(r)[0],.012).mean()
    r=minimize(J,[*n0,p.mean(0)@n0],method='Nelder-Mead',options=dict(maxiter=300,xatol=1e-5,fatol=1e-8))
    if best is None or r.fun<best[0]:best=(r.fun,r.x)
n=nz(best[1][:3]);c=best[1][3]
if n[0]<0:n=-n;c=-c
f=nz(f0-(f0@n)*n);u=np.cross(f,n);u=u if u[2]>0 else -u
O=np.array([0,-.33,.62]);O=O-((O@n)-c)*n
print('sim',best[0],'f',f,'l',n,'u',u,'O',O);json.dump(dict(f=f.tolist(),l=n.tolist(),u=u.tolist(),O=O.tolist()),open(S+'/w/fr.json','w'))
q=(co-O)@np.stack([f,n,u]).T;fm=np.isin(dm[F],[nm.index("Head"),nm.index("Jaw")]).any(1);s=2600
nn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;c_=q[F].mean(1);I=Image.new('RGB',(1900,1500))
jw=(dm[F]==nm.index('Jaw')).any(1)
for k,(ax,sg,yy) in enumerate(((1,1,0),(1,-1,0))):
    x0,x1,y0,y1=-.12,.245,-.2,.1;W,H=int((x1-x0)*s),int((y1-y0)*s);im=Image.new('RGB',(W,H),(40,48,60));dr=ImageDraw.Draw(im)
    for i in np.argsort(c_[:,ax]*sg):
        if not fm[i] or nn[i,ax]*sg<=0:continue
        v=int(60+180*abs(nn[i]@np.array([.5,.7,.5])));dr.polygon([((a-x0)*s,(y1-b)*s) for a,b in q[F[i]][:,[0,2]]],fill=(v,v,v//2) if jw[i] else (v,v,v))
    for g in np.arange(-.2,.3,.02):
        X=(g-x0)*s;dr.line([(X,0),(X,H)],fill=(130,60,60));dr.text((X+2,2),f'{g:.2f}',fill=(255,255,0));Y=(y1-g)*s;dr.line([(0,Y),(W,Y)],fill=(130,60,60));dr.text((2,Y),f'{g:.2f}',fill=(255,255,0))
    I.paste(im,((k%2)*950,0))
# corte pelo plano medio e a l=+-.02
from PIL import Image as Im
for k,l in enumerate((0.,.025)):
    im=Image.new('RGB',(949,780),(20,20,30));dr=ImageDraw.Draw(im)
    for i in np.where(fm)[0]:
        a=q[F[i]];h=a[:,1]-l
        P=[a[j]+(a[(j+1)%3]-a[j])*h[j]/(h[j]-h[(j+1)%3]) for j in range(3) if h[j]*h[(j+1)%3]<0]
        if len(P)==2:dr.line([((x[0]+.12)*s,(.1-x[2])*s) for x in P],fill=(255,255,0) if jw[i] else (255,255,255),width=2)
    for g in np.arange(-.2,.3,.02):dr.text(((g+.12)*s,2),f'{g:.2f}',fill=(0,255,255));dr.text((2,(.1-g)*s),f'{g:.2f}',fill=(0,255,255))
    I.paste(im.resize((830,680)),(k*950,790))
I.save(S+'/w/head.png')
