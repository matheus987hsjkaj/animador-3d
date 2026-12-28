# Battle Ox (Touro Guerreiro): rig.blend -> 7 clipes + efeitos. uso: python anim_touro.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.09
sc,rg,o,H,T,PAR,BO=abre('touro/rig.blend','Battle_Ox_Rig','Battle_Ox')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
# machado: direcao do cabo (pomo -> lamina) e lado do fio, medidos na malha
AX=co[dm=='Axe'];PONTA=AX[AX[:,2].argmax()];FIOB=AX[(AX[:,2]<.60)&(AX[:,0]<-.09)].mean(0);POMO=AX[AX[:,2]<.43].mean(0);D0=nz(A([-.006,-.198,.601])-POMO)
_m=(PONTA+FIOB)/2-POMO;N0=nz(_m-D0*(_m@D0));FIO=AX[(AX@N0).argmax()];print('machado cabo',D0.round(3),'fio',N0.round(3),'ponta',PONTA.round(3),'fio+',FIO.round(3))
R0=R.from_matrix(np.stack([cruz3(D0,-N0)*-1,-N0,D0],1)) if 0 else R.from_matrix(np.stack([cruz3(-N0,D0),-N0,D0],1))   # leva (cima, frente) -> (cabo, fio)
def eul(q):e=q.as_matrix();p=np.degrees(np.arcsin(np.clip(e[2,1],-1,1)));y=np.degrees(np.arctan2(-e[0,1],e[1,1]));r=np.degrees(np.arctan2(-e[2,0],e[2,2]));return (p,r,y)   # inverso de E3
AW0=eul(R0);print('machado em repouso (inclina, rola, gira)',np.round(AW0,1))
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
PLJ={s:A(polo('Thigh.'+s,'Shin.'+s,'Foot.'+s)) for s in 'LR'}
EL0,ER0=polo('UpperArm.L','Forearm.L','Hand.L'),polo('UpperArm.R','Forearm.R','Hand.R');print('polos',np.round(EL0,2),np.round(ER0,2),np.round(PLJ['L'],2),np.round(PLJ['R'],2))
WL0,WR0=tuple(H['Hand.L']),tuple(H['Hand.R'])
# hp quadril; hr/sp/ch tronco; hd cabeca (mundo); f* pes; wL/wR pulsos (no espaco do peito); e* polo do cotovelo; aw machado no mundo (inclina, rola, gira); rb rabo (sobe, balanca, enrola)
BASE=dict(hp=(0,0,-.006),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),wL=WL0,eL=EL0,aw=AW0,wR=WR0,eR=ER0,gR=(0,0,0),tR=(0,),shr=(0,0),rz=(0,),rb=(0,0,0),rw=(1,))
DV=json.load(open('/root/w/desvio_touro.json')) if os.path.exists('/root/w/desvio_touro.json') else {}
def soma(P,nm):
    d=DV.pop(nm,None);return {k:(tuple(np.atleast_1d(A(v,float))+A(d['v'][k][0])) if d and k in d['v'] else v) for k,v in P.items()}
BASE=soma(BASE,'Idle');curve=fcurva(BASE);err={}
PADF=float(os.environ.get("PADF",".6"));TAIL=[f'Tail{i}' for i in range(1,7)]
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh)
        el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err['mao'+s]=max(err.get('mao'+s,0),er)
        g_=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*g_;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo]);au=nz(H[fo]-H[ua])
        if s=='L':
            qm=E3(P['aw'])*R0.inv();tw=twist(Q[fo].inv()*qm,ax);Q[ua]=Q[ua]*R.from_rotvec(au*tw*.15);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.7);Q[ha]=qm
            pu=np.degrees(np.linalg.norm((Q[fo].inv()*qm).as_rotvec()));err['punhoL']=max(err.get('punhoL',0),pu);err['giroL']=max(err.get('giroL',0),abs(np.degrees(tw)))
        else:
            tw=np.radians(P['tR'][0]);Q[ua]=Q[ua]*R.from_rotvec(au*tw*.3);Q[fo]=Q[fo]*R.from_rotvec(ax*tw);Q[ha]=Q[fo]*E3(P['gR'])
        X['Pad.'+s]=pl('Pad.'+s,sh);S['Pad.'+s]=R.from_rotvec(g_.as_rotvec()*PADF)
    X['Axe']=pl('Axe','Hand.L');Q['Axe']=Q['Hand.L']
    for s in'LR':
        t_,sn,ft=[k+'.'+s for k in('Thigh','Shin','Foot')];f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0)
        bl=T[ft]*[1,1,0] if fr[0]>0 else A([H[ft][0],H[ft][1]+.03,0]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(PLJ[s]));err['p'+s]=max(err.get('p'+s,0),er)
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf
    # rabo: onda que atrasa da base para a ponta; compensa parte da inclinacao do quadril
    per=N if N in(60,90,120) else 90;rb=P['rb'];w=float(P['rw'][0])
    for i,b in enumerate(TAIL):
        ph=2*pi*t/per-i*.75;a=w*(2.2+1.1*i);S[b]=E3((-rb[0]*(.5,.3,.15,.05,0,0)[i]-(P['hr'][0]*.5 if i==0 else 0)+a*.35*np.sin(ph+.9),0,rb[1]*(.3,.25,.2,.15,.1,0)[i]+a*np.sin(ph)+rb[2]*(0,.1,.2,.25,.25,.2)[i]))
    return Q,X,S
SEC=[('Pad.L','Shoulder.L',22,.5,.04,6),('Pad.R','Shoulder.R',22,.5,.04,6)]
for i in range(6):SEC.append((TAIL[i],'Hips' if i==0 else TAIL[i-1],(15,14,13,12,11,11)[i],.42,(.10,.12,.14,.16,.18,.2)[i],(14,16,18,20,22,24)[i]))
exec(open('/root/w/clipes_touro.py').read())
CL=desvia(CL,DV)
exec(open('/root/w/fx_touro.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        return Q,X
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in('Head','Hand.R','Hand.L','Axe','Foot.L','Foot.R','Shin.L','Shin.R','Hips','Chest','Pad.L','Pad.R','Forearm.L','Forearm.R','Tail4','Tail5','Tail6'):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
