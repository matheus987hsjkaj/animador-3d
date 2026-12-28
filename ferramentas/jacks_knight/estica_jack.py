# pele esticada em todos os clipes: python estica_jack.py -> pior quadro por clipe e quais pares de ossos esticam
import sys,os;os.environ['SEMFX']='1';sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_jack.py').read().split("if __name__")[0])
from collections import Counter
z_=np.load('/root/w/jack/w.npz');W=z_['W'];BN=[str(k) for k in z_['BN']];E=np.array([e.vertices[:] for e in o.data.edges]);lb=W.argmax(1);l0=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1)
def pele(P,t,N):
    Q,X,S=solve(P,t,N)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    arruma(Q,X);r=np.zeros((len(co),3))
    for i,b in enumerate(BN):
        m=W[:,i]>0
        if m.any():r[m]+=W[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return r
for c,(fn,N,_) in CL.items():
    best=(0,)
    for f in range(0,N+1,3):
        p=pele(fn(f),f,N);l1=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1);k=l1/np.maximum(l0,.003);b=(k>2.2)&(l1>.012)
        if b.sum()>best[0]:q=co[E[b]].mean(1);best=(int(b.sum()),f,round(float(k.max()),1),round(float(l1[b].max()),3),Counter(tuple(sorted((BN[lb[i]],BN[lb[j]]))) for i,j in E[b]).most_common(5))
    print('ESTICA',c,best)
