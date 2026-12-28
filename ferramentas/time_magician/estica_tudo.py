# pele esticada em todos os clipes: pior quadro por clipe, com os ossos das arestas mais longas
import sys;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_tempo.py').read().split("if os.path.exists('/root/w/fx_tempo")[0])
z_=np.load('/root/w/tempo/w.npz');W=z_['W'];BN=[str(k) for k in z_['BN']];E=np.array([e.vertices[:] for e in o.data.edges]);lb=W.argmax(1);l0=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1)
from collections import Counter
for c,(fn,N,_) in CL.items():
    r=[]
    for f in range(0,N+1,3):
        Q,X,S=solve(fn(f),f,N)
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
        p=np.zeros((len(co),3))
        for i,b in enumerate(BN):
            m=W[:,i]>0
            if m.any():p[m]+=W[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
        l1=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1);k=l1/np.maximum(l0,.003);b=(k>2.2)&(l1>.015);r.append((int(b.sum()),f,round(float((l1-l0).max()),3),Counter(tuple(sorted((BN[lb[i]],BN[lb[j]]))) for i,j in E[b]).most_common(4)))
    print('ESTICA',c,max(r,key=lambda q:q[0]))
