# pesos do Sagan (python 3.12 com scipy): w/d.npz -> w/W.npz (ossos, pesos)
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra,connected_components as cc
A=np.array;d=np.load('w/d.npz');co,F,E,fc,col=d['co'],d['F'],d['E'],d['fc'],d['col'];s=np.load('w/seg.npz');l=s['l'];vl=s['vl'];n=len(co)
Lw=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);G=coo_matrix((Lw,(E[:,0],E[:,1])),(n,n)).tocsr()
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();M=diags(1/np.maximum(A(M.sum(1)).ravel(),1))@M
geo=lambda m:dijkstra(G,False,np.where(m)[0],min_only=True)
st=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
B=[('Root',None,(0,0,0),(0,.0,.1)),('Hips','Root',(0,.02,.25),(0,.02,.36)),('Body','Hips',(0,.02,.36),(0,.02,.70)),('Jaw','Body',(0,-.085,.375),(0,-.20,.305)),
 ('Eye.C','Body',(0,-.185,.652),(0,-.255,.652)),('Eye.L','Body',(.118,-.190,.498),(.118,-.260,.498)),('Eye.R','Body',(-.118,-.190,.498),(-.118,-.260,.498)),
 ('Fur.B','Body',(0,.20,.42),(0,.22,.25)),('Fur.L','Body',(.25,.05,.42),(.27,.05,.25)),('Fur.R','Body',(-.25,.05,.42),(-.27,.05,.25))]
for q,S in((1,'L'),(-1,'R')):
    p=lambda x,y,z:(x*q,y,z)
    B+=[('UpperArm.'+S,'Body',p(.238,-.088,.558),p(.360,-.122,.462)),('Forearm.'+S,'UpperArm.'+S,p(.360,-.122,.462),p(.400,-.185,.335)),('Hand.'+S,'Forearm.'+S,p(.400,-.185,.335),p(.425,-.225,.280)),
     ('Fingers.'+S,'Hand.'+S,p(.425,-.225,.280),p(.440,-.243,.232)),('Tips.'+S,'Fingers.'+S,p(.440,-.243,.232),p(.440,-.235,.172)),('Thumb.'+S,'Hand.'+S,p(.375,-.205,.300),p(.322,-.250,.225)),
     ('Thigh.'+S,'Hips',p(.148,.004,.255),p(.172,-.020,.176)),('Shin.'+S,'Thigh.'+S,p(.172,-.020,.176),p(.142,.036,.108)),('Foot.'+S,'Shin.'+S,p(.142,.036,.108),p(.188,-.028,.046)),('Toes.'+S,'Foot.'+S,p(.188,-.028,.046),p(.245,-.092,.012))]
BN=[b[0] for b in B];ix={b:i for i,b in enumerate(BN)};SG={b[0]:(A(b[2],float),A(b[3],float)) for b in B};W=np.zeros((n,len(BN)))
def seg(p,a,b):
    e=b-a;t=np.clip(((p-a)@e)/(e@e),0,1);return np.linalg.norm(p-a-t[:,None]*e,axis=1)
sz=np.bincount(l);big=np.argsort(-sz)[:4];lim=np.zeros(n,int)
nl=~np.isin(l,big);e2=E[nl[E].all(1)];cb=cc(coo_matrix((np.ones(len(e2)),(e2[:,0],e2[:,1])),(n,n)),False)[1];mb=np.bincount(cb[nl]).argmax();solto=nl&(cb!=mb);print('garras soltas',solto.sum())
Dq=np.stack([geo(l==q) for q in big],1);l=l.copy();l[solto]=big[Dq[solto].argmin(1)]   # pontas de garra claras voltam para o membro
for q in big:
    i=l==q;c=co[i].mean(0);S='L' if c[0]>0 else 'R';arm=c[2]>.25;idx=np.where(i)[0];P=co[idx];lim[idx]=1 if arm else 2
    if arm:
        D=geo(i&(co[:,2]>.565)&(abs(co[:,0])<.27))[idx]
        # ao longo do braco pela distancia geodesica media (do ombro)
        ks=['UpperArm','Forearm','Hand','Fingers','Tips'];lb=np.searchsorted([.175,.318,.395,.452],D)
        th=(abs(P[:,0])<.372)&(P[:,2]<.312)|(abs(P[:,0])<.358)&(P[:,2]<.325)
        # polegar = parte que termina na garra de dentro
        for a,k in enumerate(ks):W[idx[(lb==a)&~th],ix[k+'.'+S]]=1
        W[idx[th],ix['Thumb.'+S]]=1;print(S,'polegar',th.sum(),[int((lb==a).sum()) for a in range(5)])
    else:
        X=np.stack([seg(P,*SG[k+'.'+S]) for k in('Thigh','Shin','Foot','Toes')],1)
        x,y,z=abs(P[:,0]),P[:,1],P[:,2]
        lb=np.where(z>.168,0,np.where(z>.108,1,2));f=(P-SG['Toes.'+S][0])@((SG['Toes.'+S][1]-SG['Toes.'+S][0])/np.linalg.norm(SG['Toes.'+S][1]-SG['Toes.'+S][0]));lb[(lb==2)&(f>-.004)]=3
        for a,k in enumerate(('Thigh','Shin','Foot','Toes')):W[idx[lb==a],ix[k+'.'+S]]=1
        print(S,'perna',[int((lb==a).sum()) for a in range(4)])
body=lim==0;x,y,z=co.T
h=st((z-.17)/.22);W[body,ix['Hips']]=(1-h)[body];W[body,ix['Body']]=h[body]
for _ in range(7):   # juntas macias, inclusive ombro e virilha
    W=.5*W+.5*(M@W)
W0=W.copy()
# --- boca
zl=.313+.077*(x/.18)**2;fr=body&(y<-.165)
lo=fr&(abs(z-zl+.006)<.014)&(abs(x)<.155);up=fr&(abs(z-.402)<.010)&(abs(x)<.155);print('labios',lo.sum(),up.sum())
dL,dU=geo(lo),geo(up);r=dU/(dU+dL+1e-9);jw=st((r-.30)/.40)*(1-st((dL-.045)/.13));jw[~body]=0
ey=np.zeros(n)
for _ in range(5):jw=np.where(body,.5*jw+.5*(M@jw),0)
# dentes rigidos com a arcada: branco
wh=body&(col.min(1)>.30);E1=E[wh[E].all(1)];lw=cc(coo_matrix((np.ones(len(E1)),(E1[:,0],E1[:,1])),(n,n)),False)[1]
for k in np.unique(lw[wh]):
    i=wh&(lw==k)
    if i.sum()>300:jw[i]=0;continue
    jw[i]=jw[i].mean()
print('mandibula',(jw>.5).sum(),jw.max())
W*=(1-jw)[:,None];W[:,ix['Jaw']]+=jw
# --- olhos
yl=(col[:,0]>.55)&(col[:,1]>.35)&(col[:,2]<.25)
for k in('Eye.C','Eye.L','Eye.R'):
    c=SG[k][0];r=np.linalg.norm(co-c,axis=1);m=body&(r<.082)&(y<c[1]-.0);w=m*st((.0-(y-(c[1]-.004)))/.022);print(k,'n',(w>.5).sum(),'raio',r[(w>.5)&yl].mean().round(4),co[(w>.5)&yl].mean(0).round(3));W*=(1-w)[:,None];W[:,ix[k]]+=w
# --- franja: pontas de baixo, longe das pernas e do rosto
dp=geo(lim==2);f=st((.40-z)/.17)*st((dp-.02)/.07)*st((y+.12)/.10)*body*.9;an=np.arctan2(x,y-.0)   # 0=costas, +-90=lados
wB=np.clip(np.cos(an),0,1)**2;wL=np.clip(np.sin(an),0,1)**2;wR=np.clip(-np.sin(an),0,1)**2;t=wB+wL+wR+1e-6
W*=(1-f*(wB+wL+wR)/np.maximum(t,1))[:,None]
for k,w in(('Fur.B',wB),('Fur.L',wL),('Fur.R',wR)):W[:,ix[k]]+=f*w/np.maximum(t,1)
W/=W.sum(1)[:,None];np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W[W<.015]=0;W/=W.sum(1)[:,None]
np.savez('w/W.npz',W=W,names=BN,heads=A([b[2] for b in B]),tails=A([b[3] for b in B]),par=[b[1] or '' for b in B])
