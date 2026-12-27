# desvios que tiram cruzamentos de um clipe inteiro: python desv.py monstro clipe segundos_por_no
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

VAR=dict(kaiser=dict(wL=.03,ld=.10,wR=.03,bn=.12,hd=4,shr=3,ch=2.5),genio=dict(wL=.03,wR=.03,pL=.4,pR=.4,gL=8,gR=8),feral=dict(aL=9,eL=9,aR=9,eR=9,gR=6,ea=8,tl=6))[MON]
rg_=np.random.default_rng(3);fn,N,loop=CL[POSE];Z={k:np.zeros(len(np.atleast_1d(BASE[k]))) for k in VAR};PM=np.minimum if 0 else None
def ap(P,d):return {k:(v+d[k] if k in d else v) for k,v in P.items()}
def cst(P):
    p=pele(P);c=cruz(p);e=np.maximum(c-b0-1,0);return (PES*np.sqrt(e)).sum()+.6*max(esti(p)-2,0)+400*max(-np.minimum(p[:,2],0).min()-.004,0)
norma=lambda d:sum(((d[k]/VAR[k])**2).sum() for k in VAR)
def busca(frs,ini,viz,seg):
    """frs: [(quadro, peso do no)] ; viz: desvio anterior"""
    PS=[(fn(f),w,o_) for f,w,o_ in frs]
    def c(d):return sum(w*cst(ap(P,{k:d[k]*w+o_[k]*(1-w) for k in VAR})) for P,w,o_ in PS)/len(PS)+.05*norma(d)+.12*norma({k:d[k]-viz[k] for k in VAR})
    cand=[(c(d),i,d) for i,d in enumerate(ini)];cb,_,b=min(cand);t0=time.time();sig=.8
    if cb<.3+.05*0:return b,cb
    while time.time()-t0<seg:
        d={k:v.copy() for k,v in b.items()}
        for k in VAR:
            if rg_.random()<.4:d[k]=d[k]+rg_.normal(size=d[k].shape)*VAR[k]*sig
        q=c(d)
        if q<cb:b,cb=d,q;sig=min(sig*1.25,1.5)
        else:sig=max(sig*.96,.1)
        if cb<.25:break
    return b,cb
if loop:
    d,c=busca([(int(N*k/6),1.,Z) for k in range(6)],[Z],Z,SEG);print('DV',json.dumps(dict(clipe=POSE,f=[0,N],v={k:[v.round(4).tolist()]*2 for k,v in d.items()},custo=float(c))))
else:
    st=4;nos=list(range(st,N-1,st));F=[0];V=[Z];ant=Z;log=[]
    if POSE=='Destroy':nos=[f for f in nos if f<=56]
    if MON=='kaiser' and POSE=='Attack':nos=nos
    for f in nos:
        d,c=busca([(f,1.,Z),(f-2,.5,ant)],[Z,ant,{k:v*.5 for k,v in ant.items()}],ant,SEG);F.append(f);V.append(d);ant=d;log.append(round(float(c),1))
    if POSE=='Destroy':F.append(N);V.append(ant)
    else:F.append(N);V.append(Z)
    print('DV',json.dumps(dict(clipe=POSE,f=F,v={k:[d[k].round(4).tolist() for d in V] for k in VAR},custo=log)))
