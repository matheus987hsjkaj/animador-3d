# busca uma pose sem cruzamento perto da pose pedida: python aj.py monstro nome_da_pose segundos
import sys,time,json
MON,POSE,SEG=sys.argv[1],sys.argv[2],float(sys.argv[3]);EX=json.loads(sys.argv[4]) if len(sys.argv)>4 else {};sys.argv=['x','/tmp/z'];exec(open(f'/root/w/anim_{MON}.py').read().split("if __name__")[0])
from mathutils.bvhtree import BVHTree
SH_=open('/root/w/col%s.sh'%MON[0]).read();import re
G=json.loads(re.search(r"G='(.*?)'",SH_).group(1));PR=json.loads(re.search(r"P='(.*?)'",SH_).group(1))
n=len(co);W=np.zeros((n,len(gn)))
for v in o.data.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
FC=A([p.vertices[:] for p in o.data.polygons]);ST={}
for k,b in G.items():
    f=FC[np.isin(dm,b)[FC].all(1)];u,inv=np.unique(f,return_inverse=True);ST[k]=(u,inv.reshape(-1,3).tolist())
us=[i for i,g in enumerate(gn) if W[:,i].any()]
def pele(P):
    Q,X,S=solve(P)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    r=np.zeros((n,3))
    for i in us:
        m=W[:,i]>0;b=gn[i];r[m]+=W[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return r-[0,0,P['rz'][0]]
def cruz(p):
    T_={k:BVHTree.FromPolygons(p[u].tolist(),f) for k,(u,f) in ST.items()};return A([len(T_[a].overlap(T_[b])) for a,b in PR],float)
b0=cruz(co);PES=A([2.5 if 'lanca' in q or 'cabeca' in q else 1. for q in PR])

from scipy.optimize import minimize
PS=[{k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**d}.items()} for d in(KN,DWN,GUARD)]+[ATK(32),ATK(29),DST(41),DST(22),ATK(18)]
iq=[i for i,q in enumerate(PR) if q==['saia','coxas']][0]
def c(v):
    SK[:]=list(v);r=[cruz(pele(P))[iq] for P in PS];return float(np.sqrt(r).sum())+.4*np.abs(v-x0).sum(),r
x0=A([.72,.25,.7,.12,0.,.55]);print('antes',c(x0));rg_=np.random.default_rng(2);b=x0;cb,_=c(x0);t0=time.time()
while time.time()-t0<SEG:
    v=b+rg_.normal(size=6)*.15*(rg_.random(6)<.5);q,_=c(v)
    if q<cb:b,cb=v,q
print('AJ',b.round(3).tolist(),c(b))
