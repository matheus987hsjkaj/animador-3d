# pele esticada: python estica.py -> por clipe, pior quadro e arestas que passam de 2,2x (e de 0,012), por par de ossos
import sys,os;sys.argv=['x','/tmp/z'];os.environ['SEMFX']='1';exec(open('/root/w/anim_versago.py').read().split("if __name__=='__main__'")[0]);prepara()
from collections import Counter
z_=np.load('/root/w/versago/w.npz');W=z_['W'];BN=[str(k) for k in z_['BN']];E=np.array([e.vertices[:] for e in o.data.edges]);lb=W.argmax(1);l0=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1)
def pele(nm,f):
    Q,X=quadro(nm,f);r=np.zeros((len(co),3))
    for i,b in enumerate(BN):
        m=W[:,i]>0
        if m.any():r[m]+=W[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return r
for nm in ORDER:
    R_=[];T_=Counter()
    for f in range(0,CL[nm][1]+1,4):
        p=pele(nm,f);l1=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1);k=l1/np.maximum(l0,.003);b=(k>2.2)&(l1>.012);R_.append((int(b.sum()),f,round(float(k.max()),1)));T_.update((BN[lb[i]],BN[lb[j]]) for i,j in E[b])
    print('ESTICA',nm,max(R_),T_.most_common(5))
