# procura desvios que tiram cruzamentos: python desvmg.py CLIPE lado(R|L) quadros,.. -> /tmp/dv_CLIPE_lado.json
import sys;CLP,LADO,FS=sys.argv[1:4];FS=[int(q) for q in FS.split(',')];MODO=sys.argv[4] if len(sys.argv)>4 else '';sys.argv=['x','/tmp/z','x']
import os;os.environ['SEMFX']='1'
exec(open('/root/w/anim_mg.py').read().split("if os.path.exists('/root/w/fx_mg")[0]);from mathutils.bvhtree import BVHTree;import re,time
s_=open('colmg.sh').read();G=json.loads(re.search(r"G='(.*?)'",s_)[1])
w_=np.load('mg/w.npz');W=w_['W'];BN=[str(k) for k in w_['BN']];n=len(co);dm2=A(BN)[W.argmax(1)];FC=A([p.vertices[:] for p in o.data.polygons]);D={}
G['ombros']=G['ombros'];G['saia']=[f'Skirt{i}{k}' for i in range(NC) for k in 'ab'];G['capa']=['CapeL1','CapeC1','CapeR1','CapeL2','CapeC2','CapeR2']
PR={'R':[('cajado',k,2.) for k in('saia','quadril','tronco','ombros','coxaR','canelaR','capa','cabeca','chapeu','bracoL','maoL','franja','pano','supR')]+[('bracoR',k,1.) for k in('tronco','quadril','saia','capa','cabeca','chapeu','franja')]+[('maoR',k,1.) for k in('tronco','quadril','saia','franja')],
    'L':[('bracoL',k,1.) for k in('tronco','quadril','saia','capa','franja','cabeca')]+[('maoL',k,1.) for k in('tronco','quadril','saia','capa','coxaL','bracoR','cabeca','franja','pano','coxaR')]}[LADO]
S={}
for k in {q for p in PR for q in p[:2]}:
    f=FC[np.isin(dm2,G[k])[FC].all(1)];u,inv=np.unique(f,return_inverse=True);S[k]=(u,inv.reshape(-1,3).tolist(),[(j,W[u,j]) for j in range(len(BN)) if W[u,j].any()])
MOV={'cajado','bracoR','maoR'} if LADO=='R' else {'bracoL','maoL'}
def arv(k,Q,X):
    u,f,l=S[k];p=np.zeros((len(u),3))
    for j,w in l:b=BN[j];m=w>0;p[m]+=w[m,None]*(X[b]+Q[b].apply(co[u[m]]-H[b]))
    return BVHTree.FromPolygons(p.tolist(),f),p
def pos(P,f):
    Q,X,s=solve(P,f,N)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SF[CLP][f][b]
    return Q,X
CAN=[('wR',3,.045),('eR',3,.6),('aw',3,14.)] if LADO=='R' else [('wL',3,.05),('eL',3,.6),('gL',3,14.)]
SF={}
for nm in [q for q in ('Idle','Defense_Idle',CLP)]:
    if nm in SF:continue
    a_=CL[nm];SF[nm]=mola(solve,a_[0],a_[1],a_[2],SEC,*[None if b is None else SF[b[0]][b[1]] for b in BND[nm]])
fn,N,_=CL[CLP];rng=np.random.default_rng(1);ND=9;ant=np.zeros(ND);res=[]
for f in FS:
    P0=fn(f);Q,X=pos({k:v.copy() for k,v in P0.items()},f);fixo={k:arv(k,Q,X)[0] for k in S if k not in MOV};err0=None
    def custo(v,det=False):
        P={k:q.copy() for k,q in P0.items()};i=0
        for k,d,e in CAN:P[k]=P[k]+v[i:i+d]*e;i+=d
        err.clear();Q,X=pos(P,f);T={k:arv(k,Q,X)[0] for k in MOV};c=sum(w*len(T[a].overlap(T[b] if b in T else fixo[b])) for a,b,w in PR);e_=max(err['mao'+LADO],0)*4000
        if LADO=='R':e_+=max(err['punho']-32,0)**2*.03+max(err['giro']-85,0)**2*.02;Tt=X['Staff']
        if det:return c,round(err['punho']) if LADO=='R' else 0
        return c+e_+3.*(v@v)+5.*((v-ant)@(v-ant))
    b=ant.copy();cb=custo(b);z=custo(np.zeros(ND));c0=custo(np.zeros(ND),True)[0]
    if z<cb:b,cb=np.zeros(ND),z
    sg=.45;t0=time.time()
    while time.time()-t0<LIM if (LIM:=min(5.,50./len(FS))) else 0:
        v=np.clip(b+rng.normal(size=ND)*sg*(rng.random(ND)<.5),-1.6,1.6);c=custo(v)
        if c<cb:b,cb=v,c;sg=min(sg*1.25,.7)
        else:sg=max(sg*.975,.04)
    ant=b;res.append(b);print(CLP,LADO,f,c0,'->',custo(b,True),b.round(2).tolist(),flush=True)
v={};i=0
for k,d,e in CAN:v[k]=[[0.]*d]+[(r[i:i+d]*e).round(4).tolist() for r in res]+[[0.]*d];i+=d
json.dump({'f':[0]+FS+[N],'v':v},open(f'/tmp/dv_{CLP}_{LADO}.json','w'))
