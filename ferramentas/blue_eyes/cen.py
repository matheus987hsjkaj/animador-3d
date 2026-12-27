import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
S=__import__('sys').argv[1]
d=np.load(S+'/w/d.npz');co=d['co'];E=d['E'];n=len(co);nm=list(d['names']);dm=d['W'].argmax(1)
L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);G=coo_matrix((L,(E[:,0],E[:,1])),(n,n)).tocsr()
near=lambda p:np.linalg.norm(co-np.array(p),axis=1).argmin()
is_=lambda *k:np.array([any(q in x for q in k) for x in nm])[dm]
T={'cauda':(np.where(is_('Tail'))[0][co[is_('Tail')][:,0].argmin()],1.15,.05,is_('Tail','Hips')),
'pescoco':(np.where(is_('Head'))[0],.42,.03,is_('Neck','Chest','Head')&~is_('Wing')),
'bracoL':(near((.33,-.2,.5)),.55,.03,is_('LeftHand','LeftI','LeftM','LeftR','LeftT','LeftUpperA','LeftLowerA','LeftSh')),
'bracoR':(near((-.24,-.33,.29)),.55,.03,is_('RightHand','RightI','RightM','RightR','RightT','RightUpperA','RightLowerA','RightSh')),
'pernaL':(near((.25,.03,.01)),.6,.035,is_('LeftFoot','LeftToes','LeftUpperL','LeftLowerL')),
'pernaR':(near((-.2,-.13,.02)),.6,.035,is_('RightFoot','RightToes','RightUpperL','RightLowerL'))}
o={}
for k,(s,mx,st,m) in T.items():
    D=dijkstra(G,False,s,min_only=True) if not np.isscalar(s) and np.ndim(s) else dijkstra(G,False,int(s));o[k]=D
    print(k)
    for a in np.arange(0,mx,st):
        q=m&(D>=a)&(D<a+st)
        if q.sum()>4:c=(co[q].min(0)+co[q].max(0))/2;print('  %.3f'%(a+st/2),q.sum(),c.round(3),'ext',np.ptp(co[q],axis=0).round(3))
for s in('Left','Right'):
    m=is_(s+'Wing');p=co[m];print(s,'asa')
    for lo in np.arange(-.3,.4,.05):
        q=p[(p[:,1]>=lo)&(p[:,1]<lo+.05)]
        if len(q):t=q[q[:,2].argmax()];b=q[q[:,2].argmin()];print('  y%.2f'%(lo+.025),len(q),'topo',t.round(3),'base',b.round(3))
np.savez(S+'/w/geo.npz',**o)
