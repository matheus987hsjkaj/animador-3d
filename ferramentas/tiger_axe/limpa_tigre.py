# tira cruzamentos ao longo de um clipe: acha o pior trecho, procura um desvio suave para ele e repete. python limpa_tigre.py CLIPE segundos -> acrescenta em camadas_tigre.json
import time,fcntl;exec(open('/root/w/pele_tigre.py').read())
_s=open('/root/w/aj_tigre.py').read();exec('LEVE='+_s.split('LEVE=')[1].split('\n')[0].replace("0. if P0['gw'][0]>.5 else 1.","0."));exec('def ext'+_s.split('def ext')[1].split('def cost')[0])
PES=A([LEVE.get(a+'-'+b,1.) for a,b in PRS]);nm=_av[1];SEG=float(_av[2]);TR=float(os.environ.get('TRECHO','28'));fn,N,loop=CL[nm];SF=mola(solve,fn,N,loop,SEC);rg_=np.random.default_rng(3)
VAR=dict(wR=.025,eR=.25,aw=8,ax=14,wL=.02,eL=.2,ch=2,hd=4,shr=3)
def nota(P,f,det=False):
    err.clear();Q,X,S=solve(P,f,N);e=dict(err);p=pele(P,f,N,SF[int(f)]);c=cruz(p)-C0_;q=np.maximum(c-6,0);k=(PES*np.sqrt(q)).sum()+250*max(-(p[:,2].min()-P['rz'][0])-.004,0)+600*(max(e.get('maoL',0)-.004,0)+max(e.get('maoR',0)-.004,0))
    for s in'LR':k+=.05*max(e['punho'+s]-60,0)+.04*max(abs(e.get('g'+s,0))-85,0);a,b=ext(X,Q,s);k+=.12*max(b-12,0)*(a>25)
    return (k,c) if det else k
QF=[int(q) for q in os.environ.get('Q','').split(',') if q];BW=float(os.environ.get('BW','6'));T0=time.time();novo=[];base=[nota(fn(f),f) for f in range(N+1)];print(nm,'inicio soma',round(sum(base)),'pior',round(max(base),1),'q',int(np.argmax(base)),flush=True);feito={}
while time.time()-T0<SEG:
    pr=A(base)*A([feito.get(f,1.) for f in range(N+1)]);sv=np.convolve(pr,[.5,1,.5],'same');f0=int(sv.argmax())
    if QF:f0=QF.pop(0)
    elif pr.max()<3 or os.environ.get('Q'):break
    w=BW;lo,hi=max(1,f0-5),min(N-1,f0+5);f1=float(np.clip(f0,2,N-2));w=min(w,f1,N-f1) if nm!='Summon' or f1>40 else w
    fs=[f for f in range(int(f1-w+1),int(f1+w)) if 0<f<N][::2 if w>4 else 1];PB={f:fn(f) for f in fs}
    def total(d):
        s=0
        for f in fs:
            u=lomba(f,f1,w);P={k:(v+d[k]*u if k in d else v) for k,v in PB[f].items()};s+=nota(P,f)
        return s+.10*sum(((d[k]/VAR[k])**2).sum() for k in d)
    best={k:np.zeros(len(np.atleast_1d(BASE[k]))) for k in VAR};b0=cb=total(best);sig=1.;t1=time.time()
    while time.time()-t1<TR:
        d={k:(v+rg_.normal(size=v.shape)*VAR[k]*sig if rg_.random()<.45 else v) for k,v in best.items()};c=total(d)
        if c<cb:best,cb=d,c;sig=min(sig*1.2,1.4)
        else:sig=max(sig*.97,.15)
    for f in range(f0-1,f0+2):feito[f]=feito.get(f,1.)*.35
    if cb<b0*.93:
        l=[nm,f1,w,{k:[round(float(x),4) for x in v] for k,v in best.items()}];novo.append(l);fn=veste(nm,fn,[l])
        for f in fs+[f+1 for f in fs]:base[f]=nota(fn(f),f) if f<=N else 0
    print(nm,'q',f1,round(b0,1),'->',round(cb,1),'soma',round(sum(base)),flush=True)
with open('/root/w/poses_tigre.lock','w') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX);F='/root/w/camadas_tigre.json';L=json.load(open(F));json.dump(L+novo,open(F,'w'))
print(nm,'fim soma',round(sum(base)),'pior',[(f,round(base[f],1)) for f in np.argsort(-A(base))[:5]])
