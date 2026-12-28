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
EE=A([e.vertices[:] for e in o.data.edges]);LE=np.linalg.norm(co[EE[:,0]]-co[EE[:,1]],axis=1)
def esti(p):
    L=np.linalg.norm(p[EE[:,0]]-p[EE[:,1]],axis=1);k=(L>1.6*LE)&(L-LE>.005);return float((L-LE)[k].sum())
b0=cruz(co);PES=A([2.5 if 'lanca' in q or 'cabeca' in q else 1. for q in PR])
def ache():
    if POSE in globals():return {**BASE,**globals()[POSE]}
    c,f=POSE.split(':');return {k:v.copy() for k,v in globals()[c](float(f)).items()}
P0={k:np.atleast_1d(A(v,float)) for k,v in ache().items()}
VAR=dict(kaiser=dict(wL=.03,ld=.10,wR=.03,bn=.12,hd=5,shr=3),feral=dict(aL=10,eL=10,aR=10,eR=10,gR=8,n=5,h=5,tl=7,tc=2,cR=6),genio=dict(wL=.035,wR=.035,pL=.5,pR=.5,gL=10,gR=10,h=4,n=3,tb=6,sL=4,sR=4),caos=dict(aL=12,eL=12,gL=10,aR=12,eR=12,gR=10))[MON]
if EX:VAR={k:v for k,v in {**VAR,**EX}.items() if v}
def cost(P):
    p=pele(P);c=cruz(p);e=np.maximum(c-b0,0);dv=sum((((P[k]-P0[k])/VAR[k])**2).sum() for k in VAR);ch=np.minimum(p[:,2],0).min()
    return (PES*np.sqrt(e)).sum()+1.5*esti(p)+.10*dv+400*max(-ch-.004,0),c
rg_=np.random.default_rng(1);best=P0;cb,cc_=cost(P0);c0=cc_.copy();t0=time.time();sig=1.;ns=0
while time.time()-t0<SEG:
    P={k:v.copy() for k,v in best.items()}
    for k in VAR:
        if rg_.random()<.45:P[k]=P[k]+rg_.normal(size=P[k].shape)*VAR[k]*sig
    if 'ld' in P:P['ld']=nz(P['ld']);P['bn']=nz(P['bn'])
    c,k_=cost(P);ns+=1
    if c<cb:best,cb,cc_=P,c,k_;sig=min(sig*1.25,1.5)
    else:sig=max(sig*.97,.12)
f=lambda c:{'x'.join(q):int(v) for q,v,b in zip(PR,c,b0) if v>b+3}
print('EST',POSE,round(esti(pele(P0)),2),'->',round(esti(pele(best)),2));print('AJ',POSE,ns,'antes',f(c0),'depois',f(cc_),'custo',round(float(cb),2));print('AJP',POSE,','.join(f"{k}=({','.join(str(round(float(x),3)) for x in best[k])}{',' if len(best[k])==1 else ''})" for k in VAR))
