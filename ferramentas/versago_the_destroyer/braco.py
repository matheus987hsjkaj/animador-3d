# braco quebrado (Versago): angulo em que o antebraco abre para fora (rotacao externa do ombro) quando o cotovelo dobra. python braco.py  -> por clipe e lado, pior quadro
import sys;sys.argv=['x','/tmp/z'];import os;os.environ['SEMFX']='1';exec(open('/root/w/anim_versago.py').read().split("def prepara()")[0])
def ext(X,Q,s):
    q=1 if s=='L' else -1;rc=Q['Chest'].inv();u=nz(rc.apply(X['Forearm.'+s]-X['UpperArm.'+s]));f=nz(rc.apply(X['Hand.'+s]-X['Forearm.'+s]));flex=np.degrees(np.arccos(np.clip(u@f,-1,1)));p=f-u*(f@u)
    fr=swing([0,0,-1],u).apply([0,-1.,0]);lat=cruz3(fr,u)*(-q);lat=lat if lat[0]*q>0 or abs(lat[0])<1e-6 else -lat
    return flex,np.degrees(np.arctan2(p@lat,p@fr)),np.degrees(np.arccos(np.clip(-u[2],-1,1)))
if __name__!='x':
    Q,X,S=solve({k:np.atleast_1d(A(v,float)) for k,v in BASE.items()});print('Idle0',{s:[round(float(v)) for v in ext(X,Q,s)] for s in 'LR'})
    for c,(fn,N,_) in CL.items():
        for s in 'LR':
            r=[]
            for f in range(N+1):
                Q,X,S=solve(fn(f),f,N);a,b,e=ext(X,Q,s);r.append((b if a>25 else -999,f,round(float(a)),round(float(e))))
            r.sort(reverse=True);print('BRACO',c,s,'abre para fora',round(float(r[0][0])),'q',r[0][1],'dobra',r[0][2],'braco erguido',r[0][3],'| quadros>35:',sorted(t[1] for t in r if t[0]>35)[:60])
