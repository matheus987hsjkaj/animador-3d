import numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
S=sys.argv[1];d=np.load(S+'/w/d.npz');co=d['co'];nm=list(d['names']);dm=d['W'].argmax(1);E=d['E'];n=len(co)
L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);G=coo_matrix((L,(E[:,0],E[:,1])),(n,n)).tocsr()
ty=np.array([('wing' if 'Wing' in x else 'x') for x in nm])[dm]
HB={'C':('Head','Jaw'),'L':('LeftHead','LeftHeadJaw'),'R':('RightHead','RightHeadJaw')}
D={k:dijkstra(G,False,np.where(np.isin(dm,[nm.index(q) for q in v]))[0],min_only=True) for k,v in HB.items()}
M=np.stack(list(D.values())).argmin(0)
for i,k in enumerate(D):
    print(k)
    for a in np.arange(0.0,.24,.015):
        m=(M==i)&(D[k]>a)&(D[k]<=a+.015)&(ty!='wing')
        if m.sum()>3:c=co[m].mean(0);print(round(a+.0075,4),m.sum(),c.round(3),'raio',np.linalg.norm(co[m]-c,axis=1).mean().round(3))
tl=np.char.startswith(np.array(nm)[dm],'Tail');tip=np.where(tl)[0][np.argmin(co[tl][:,0])];T=dijkstra(G,False,tip)
print('cauda')
for a in np.arange(0,1.2,.05):
    m=tl&(T>a)&(T<=a+.05)
    if m.sum()>3:c=co[m].mean(0);print(round(a+.025,3),m.sum(),c.round(3),np.linalg.norm(co[m]-c,axis=1).mean().round(3))
np.savez(S+'/w/geo.npz',DC=D['C'],DL=D['L'],DR=D['R'],T=T)
