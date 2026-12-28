# pele esticada: python estica.py CLIPE q -> arestas que mais crescem, por par de ossos e cor
import sys;C_,F_=sys.argv[1],int(sys.argv[2]);sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_touro.py').read().split("exec(open('/root/w/fx_touro")[0])
z_=np.load('/root/w/touro/w.npz');W=z_['W'];BN=[str(k) for k in z_['BN']];col=np.load('/root/w/touro/d.npz')['col'];E=np.array([e.vertices[:] for e in o.data.edges]);lb=W.argmax(1)
def pele(P):
    Q,X,S=solve(P)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    r=np.zeros((len(co),3))
    for i,b in enumerate(BN):
        m=W[:,i]>0
        if m.any():r[m]+=W[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return r
if __name__!='x':
    p=pele(CL[C_][0](F_));l0=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);l1=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1);k=l1/np.maximum(l0,.003);b=(k>2.2)&(l1>.012);print('arestas >2,2x',b.sum(),'max',k.max().round(1))
    ou=(col[:,0]>.35)&(col[:,1]>col[:,0]*.55)&(col[:,2]<col[:,0]*.45)
    from collections import Counter
    print(Counter((BN[lb[i]],BN[lb[j]],bool(ou[i]),bool(ou[j])) for i,j in E[b]).most_common(14));q=co[E[b]].mean(1);print('caixa',q.min(0).round(3),q.max(0).round(3))
