# articulacoes: quanto cada junta gira em relacao ao repouso, por clipe (graus: frente/tras, lado, torcao). uso: python juntas.py [clipe:quadro ...]
import sys;AR=sys.argv[1:];sys.argv=['x','/tmp/z','sem_fx'];exec(open('/root/w/anim_gemeo.py').read().split("if __name__")[0])
J=[k+'.'+s for s in'LR' for k in('Thigh','Shin','Foot','Toes')]+['Neck','Head','Jaw','JawUp'];an=lambda a,b,c:np.degrees(np.arccos(np.clip(nz(a-b)@nz(c-b),-1,1)))
def med(P,f):
    Q,X,S=solve(P,f);r={j:np.degrees((Q[PAR[j]].inv()*Q[j]).as_rotvec()) for j in J}
    for s in'LR':r['joelho '+s]=an(X['Thigh.'+s],X['Shin.'+s],X['Foot.'+s]);r['tornozelo '+s]=an(X['Shin.'+s],X['Foot.'+s],X['Toes.'+s])
    return r
r0=med({**{k:np.atleast_1d(A(v,float))*0 for k,v in BASE.items()}},0);print('repouso',{k:round(float(v)) for k,v in r0.items() if ' ' in k})
for a in AR:
    c,f=a.split(':');r=med(CL[c][0](float(f)),float(f));print(a,{k:(A(v).round().astype(int).tolist()) for k,v in r.items()})
if not AR:
    for c in ORDER:
        L=[med(CL[c][0](f),f) for f in range(CL[c][1]+1)];o_=[]
        for k in r0:
            if ' ' in k:v=[x[k] for x in L];o_.append(f'{k} {min(v):.0f}-{max(v):.0f}')
            else:v=[np.linalg.norm(x[k]) for x in L];i=int(np.argmax(v));o_.append(f'{k} {v[i]:.0f}@q{i}')
        print(c,'|',', '.join(o_))
