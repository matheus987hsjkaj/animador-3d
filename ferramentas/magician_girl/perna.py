import sys;sys.argv=['x','/tmp/z','x'];import os;os.environ['SEMFX']='1'
exec(open('/root/w/anim_mg.py').read().split("for _k,_l in DV")[0]);from mathutils.bvhtree import BVHTree;import time
w_=np.load('mg/w.npz');W=w_['W'];BN=[str(k) for k in w_['BN']];dm2=A(BN)[W.argmax(1)];FC=A([p.vertices[:] for p in o.data.polygons]);S={}
for k,b in dict(L=['Shin.L','Foot.L'],R=['Shin.R','Foot.R'],cL=['Thigh.L'],cR=['Thigh.R'],saia=[f'Skirt{i}b' for i in range(NC)]).items():
    f=FC[np.isin(dm2,b)[FC].all(1)];u,inv=np.unique(f,return_inverse=True);S[k]=(u,inv.reshape(-1,3).tolist())
def arv(k,Q,X):
    u,f=S[k];p=np.zeros((len(u),3))
    for j,b in enumerate(BN):
        m=W[u,j]>0
        if m.any():p[m]+=W[u[m],j,None]*(X[b]+Q[b].apply(co[u[m]]-H[b]))
    return BVHTree.FromPolygons(p.tolist(),f),p
def av(K,det=0):
    P={k:np.atleast_1d(A(v,float)).copy() for k,v in {**BASE,**K}.items()};err.clear();Q,X,s=solve(P)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*s.get(b,I)
    T={k:arv(k,Q,X) for k in S};n=[len(T[a][0].overlap(T[b][0])) for a,b in(('L','R'),('cL','cR'),('cL','R'),('cR','L'),('cL','saia'),('cR','saia'))];return n,min(T['R'][1][:,2].min(),0),err.get('pernaR',0)
rng=np.random.default_rng(2)
for nm,K,z_ in(('RODA',RODA,.135),('PK',PK,.135),('ACENO',{**PK,**ACENO},.0)):
    b=np.r_[A(K['kR'][1:]),A(K['jo'])];b0=b.copy();sc_=A([.05,.05,.03,15,.12,.12])
    def c(v):
        n,z,e=av({**K,'kR':(1.,*v[:4]),'jo':tuple(v[4:])});return sum(n)+4000*max(e,0)+3000*(-z)+6*(((v-b0)/sc_)**2).sum()
    cb=c(b);i0=cb;t0=time.time();sg=.7
    while time.time()-t0<14:
        v=b+rng.normal(size=6)*sc_*sg*(rng.random(6)<.6);q=c(v)
        if q<cb:b,cb=v,q;sg=min(sg*1.2,1.2)
        else:sg=max(sg*.97,.06)
    print(nm,round(i0),'->',round(cb,1),av({**K,'kR':(1.,*b[:4]),'jo':tuple(b[4:])}),'kR',b[:4].round(3).tolist(),'jo',b[4:].round(2).tolist(),flush=True)
