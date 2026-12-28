# procura, perto da pose pedida, uma pose sem cruzamento, com punho e cotovelo dentro do limite: python aj_tigre.py POSE segundos ['{"var":passo}'] -> poses_tigre.json
import time;exec(open('/root/w/pele_tigre.py').read())
POSE,SEG=_av[1],float(_av[2]);EX=json.loads(_av[3]) if len(_av)>3 else {}
CLF=':' in POSE   # ATK:58:6 = conserta o quadro 58 do clipe, voltando ao original 6 quadros antes e depois
if CLF:c_,f_,w_=POSE.split(':');P0={k:np.atleast_1d(A(v,float)).copy() for k,v in globals()[c_](float(f_)).items()}
else:P0={k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**globals()[POSE]}.items()}
if os.environ.get('INI'):P0.update({k:np.atleast_1d(A(v,float)) for k,v in json.loads(os.environ['INI']).items()})
VAR=dict(wR=.03,eR=.3,aw=8,ax=25,wL=.03,eL=.3,gL=10,ch=3,hd=4,shr=3)
if P0['gw'][0]>.5:VAR.update(gp=.02,ga=20);VAR.pop('gL')
if CLF:VAR.update(wR=.02,aw=6,ax=12,wL=.02,ch=2,hd=4,shr=2,eR=.2,eL=.2)
VAR={k:v for k,v in {**VAR,**EX}.items() if v}
LEVE={'cabeca-tronco':.3,'padL-cabeca':.35,'padR-cabeca':.35,'bicL-tronco':.4,'bicR-tronco':.4,'bicR-padR':.5,'bicL-padL':.5,'machado-cabeca':2.,'machado-tronco':2.,'machado-maoL':0. if P0['gw'][0]>.5 else 1.}
PES=A([LEVE.get(a+'-'+b,1.) for a,b in PRS])
def ext(X,Q,s):
    q=1 if s=='L' else -1;rc=Q['Chest'].inv();u=nz(rc.apply(X['Forearm.'+s]-X['UpperArm.'+s]));f=nz(rc.apply(X['Hand.'+s]-X['Forearm.'+s]));flex=np.degrees(np.arccos(np.clip(u@f,-1,1)));p=f-u*(f@u)
    fr=swing([0,0,-1],u).apply([0,-1.,0]);lat=cruz3(fr,u)*(-q);lat=lat if lat[0]*q>0 or abs(lat[0])<1e-6 else -lat;return flex,np.degrees(np.arctan2(p@lat,p@fr))
def cost(P,full=False):
    err.clear();Q,X,S=solve(P);e=dict(err);p_=pele(P);c=cruz(p_);zm=max(-(p_[:,2].min()-P['rz'][0])-.003,0);zm=max(zm,ZM0);k=(PES*np.sqrt(np.maximum(c-C0_-4,0))).sum()
    k+=600*(max(e.get('maoL',0)-.004,0)+max(e.get('maoR',0)-.004,0));j={}
    for s in'LR':
        g=abs(e.get('g'+s,0));k+=.06*max(e['punho'+s]-45,0)+.05*max(g-80,0);f,b=ext(X,Q,s);j[s]=(round(float(f)),round(float(b)));k+=.12*max(b-12,0)*(f>25)
    k+=250*(zm-ZM0)
    k+=.12*sum((((P[v]-P0[v])/VAR[v])**2).sum() for v in VAR)
    if full:return k,'chao',round(float(zm),3),{'-'.join(PRS[i]):int(c[i]-C0_[i]) for i in np.argsort(-(c-C0_)) if c[i]-C0_[i]>6},{a:round(float(b),2) for a,b in e.items() if a[:2]in('ma','pu','gL','gR')},'cotovelo(dobra,fora)',j
    return k
ZM0=0.
rg_=np.random.default_rng(int(os.environ.get('SEM','1')));best=P0;cb=cost(P0);print(POSE,'antes',cost(P0,True));t0=time.time();sig=1.;ns=0
while time.time()-t0<SEG:
    P={k:v.copy() for k,v in best.items()}
    for k in VAR:
        if rg_.random()<.4:P[k]=P[k]+rg_.normal(size=P[k].shape)*VAR[k]*sig
    c=cost(P);ns+=1
    if c<cb:best,cb=P,c;sig=min(sig*1.15,1.2)
    else:sig=max(sig*.985,.12)
print(POSE,'depois',ns,cost(best,True))
import fcntl
with open('/root/w/poses_tigre.lock','w') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX);F='/root/w/poses_tigre.json';J=json.load(open(F)) if os.path.exists(F) else {};J[POSE]={k:[round(float(x),4) for x in (best[k]-P0[k] if CLF else best[k])] for k in VAR};json.dump(J,open(F,'w'))
