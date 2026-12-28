# braco que fura a casca da ombreira, por clipe (sem contar a tampa de baixo): python ombro.py [PADF]
import sys,os;os.environ['SEMFX']='1';A_=sys.argv;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_jack.py').read().split("if __name__")[0])
from mathutils.bvhtree import BVHTree
z_=np.load('/root/w/jack/w.npz');W=z_['W'];BN=[str(k) for k in z_['BN']];FC=A([p.vertices[:] for p in o.data.polygons]);grau=np.bincount(A([e.vertices[:] for e in o.data.edges]).ravel(),minlength=len(co));cen=grau>40
def pele(P,t,N):
    Q,X,S=solve(P,t,N)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    arruma(Q,X);r=np.zeros((len(co),3))
    for i,b in enumerate(BN):
        m=W[:,i]>0
        if m.any():r[m]+=W[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return r
def sub(m):f=FC[m];u,i=np.unique(f,return_inverse=True);return u,i.reshape(-1,3).tolist()
is_=lambda *b:np.isin(dm,b)[FC].all(1);sem=~cen[FC].any(1)
SB={}
for s in 'LR':SB['casca'+s]=sub(is_('Pad.'+s)&sem);SB['braco'+s]=sub(is_('UpperArm.'+s,'Forearm.'+s,'Hand.'+s))
SB['tronco']=sub(is_('Chest')&sem);SB['cab']=sub(is_('Head','Hair1','Hair2','Mecha.L','Mecha.R')&sem)
def med(p):
    T_={k:BVHTree.FromPolygons(p[u].tolist(),f) for k,(u,f) in SB.items()};c=lambda a,b:len(T_[a].overlap(T_[b]));return [c('cascaL','bracoL'),c('cascaR','bracoR'),c('cascaL','tronco'),c('cascaR','tronco'),c('cascaL','cab'),c('cascaR','cab')]
if __name__!='x':
    print('repouso',med(co))
    for pf in [float(v) for v in (A_[1:] or ['.5'])]:
        PADF=pf
        for c,(fn,N,_) in CL.items():
            if c in('Idle','Defense_Idle'):fr=[0]
            else:fr=range(0,N+1,3)
            r=A([med(pele(fn(f),f,N)) for f in fr]);print('OMB',pf,c,'casca x braco L/R, x tronco L/R, x cabeca L/R: max',r.max(0).tolist(),'q',[list(fr)[i] for i in r.argmax(0)])
