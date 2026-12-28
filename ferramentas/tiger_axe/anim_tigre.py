# Tiger Axe: rig.blend -> 7 clipes + efeitos. uso: python anim_tigre.py SAIDA [sem_glb]   (CLIPES=Idle,Attack grava so alguns, para teste)
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.10
sc,rg,o,H,T,PAR,BO=abre('/root/w/tigre/rig.blend','Tiger_Axe_Rig','Tiger_Axe')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
# machado de dois fios: cabo (pomo -> ponta), lado do fio de fora e do fio de dentro, medidos na malha
AX=co[dm=='Axe'];D0=nz(A([-.268,-.123,.71])-A([-.226,-.093,.129]));POMO=AX[(AX@D0).argmin()];PONTA=AX[(AX@D0).argmax()];_c=H['Axe'];_f=AX[AX[:,0].argmin()]-_c;N0=nz(_f-D0*(_f@D0))
FIO=AX[(AX@N0).argmax()];FIOD=AX[(AX@N0).argmin()];CAB=AX[AX[:,2]>.72].mean(0)
R0=R.from_matrix(np.stack([cruz3(-N0,D0),-N0,D0],1))   # leva (cima, frente) -> (cabo, fio)
def eul(q):e=q.as_matrix();p=np.degrees(np.arcsin(np.clip(e[2,1],-1,1)));y=np.degrees(np.arctan2(-e[0,1],e[1,1]));r=np.degrees(np.arctan2(-e[2,0],e[2,2]));return (p,r,y)   # inverso de E3
AW0=eul(R0)
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
PLJ={s:A(polo('Thigh.'+s,'Shin.'+s,'Foot.'+s)) for s in 'LR'}
EL0,ER0=polo('UpperArm.L','Forearm.L','Hand.L'),polo('UpperArm.R','Forearm.R','Hand.R');WL0,WR0=tuple(H['Hand.L']),tuple(H['Hand.R'])
# pegada da mao esquerda: centro e eixo do furo entre o polegar e os dedos (no repouso)
PEG=A([.2375,.004,.420]);EIX=nz(A([.40,-.90,.05]));PEI=nz(PEG-H['Hand.L']);PEI=nz(PEI-EIX*(PEI@EIX));RP=np.stack([PEI,cruz3(EIX,PEI),EIX],1)
# hp quadril; hr/sp/ch tronco; hd cabeca (mundo); jw boca; f* pes; wL/wR pulsos (espaco do peito); e* polo do cotovelo; aw machado no mundo (inclina, rola, gira); gL mao esquerda; tL giro do antebraco; fg dedos fecham; gw pegada de duas maos (0 a 1), gp distancia abaixo da mao direita, ga angulo em volta do cabo
BASE=dict(hp=(0,.004,-.014),hr=(0,0,0),sp=(1,0,0),ch=(0,0,0),hd=(0,0,0),jw=(-7,),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),wL=WL0,eL=EL0,wR=WR0,eR=ER0,aw=AW0,ax=(0,),gL=(0,0,0),tL=(0,),fg=(0,),gw=(0,),gp=(.20,),ga=(0,),shr=(0,0),rz=(0,),sk=(0,0))
curve=fcurva(BASE);err={}
PADF=float(os.environ.get("PADF",".62"))
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Q['Jaw']=hw*E3((P['jw'][0],0,0));X['Jaw']=pl('Jaw','Head');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    qa=E3(P['aw'])*R0.inv()*R.from_rotvec(D0*np.radians(P['ax'][0]))
    for s,w,e in(('R','wR','eR'),('L','wL','eL')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);wt=cs(P[w]);gw=float(np.clip(P['gw'][0],0,1)) if s=='L' else 0.
        if gw>0:
            D=qa.apply(D0);g=X['Hand.R']+qa.apply(H['Axe']-H['Hand.R'])-D*P['gp'][0];d=g-(X[ua]-A([0,0,.10]));d=nz(d-D*(d@D));qg=R.from_matrix(np.stack([d,cruz3(D,d),D],1)@RP.T);qg=R.from_rotvec(D*np.radians(P['ga'][0]))*qg;wg=g+qg.apply(H[ha]-PEG);wt=wt+(wg-wt)*gw
        el,wr,er=ik(X[ua],wt,ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err['mao'+s]=max(err.get('mao'+s,0),er)
        g_=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*g_;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo]);au=nz(H[fo]-H[ua])
        if s=='R':qm=qa
        else:
            tw=np.radians(P['tL'][0]);qm=Q[fo]*R.from_rotvec(ax*tw)*E3(P['gL'])
            if gw>0:qm=sl(qm,qg,gw)
        rl=Q[fo].inv()*qm;tw=twist(rl,ax);Q[ua]=Q[ua]*R.from_rotvec(au*tw*.15);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.6);Q[ha]=qm
        pu=np.degrees(np.linalg.norm((Q[fo].inv()*qm).as_rotvec()));err['punho'+s]=max(err.get('punho'+s,0),pu);err['giro'+s]=max(err.get('giro'+s,0),abs(np.degrees(tw)));err['g'+s]=np.degrees(tw)
        X['Pad.'+s]=pl('Pad.'+s,sh);S['Pad.'+s]=R.from_rotvec(g_.as_rotvec()*PADF)
    X['Axe']=pl('Axe','Hand.R');Q['Axe']=Q['Hand.R'];fg=P['fg'][0]+(30-P['fg'][0])*float(np.clip(P['gw'][0],0,1))
    X['Fingers.L']=pl('Fingers.L','Hand.L');Q['Fingers.L']=Q['Hand.L']*R.from_rotvec(-EIX*np.radians(fg));X['Thumb.L']=pl('Thumb.L','Hand.L');Q['Thumb.L']=Q['Hand.L']*R.from_rotvec(EIX*np.radians(fg*.6))
    af=[]
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0)
        bl=H[to]*[1,1,0] if fr[0]>0 else A([H[ft][0],H[ft][1]+.03,0]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(PLJ[s]));err['p'+s]=max(err.get('p'+s,0),er)
        sw=swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));Q[t_]=Q['Hips']*sw;X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf
        ar=np.degrees(np.arcsin(np.clip(f[2]/.095,0,1)));X[to]=pl(to,ft);Q[to]=Qf if fr[0]<=0 else yaw*E3((min(fr[0]*.8,ar*.55),0,0));u=sw.apply(H[sn]-H[t_]);u0=H[sn]-H[t_];af.append(np.degrees(np.arctan2(-u[1],-u[2])-np.arctan2(-u0[1],-u0[2])))
    # saia: a aba da frente sai do caminho da coxa que sobe, a de tras da coxa que recua; as duas pendem um pouco com a gravidade
    fr_,tr_=max(max(af),0),max(-min(af),0);h=P['hr'][0]
    S['SkirtF1']=E3((-.62*fr_-.15*max(h,0)+P['sk'][0],0,0));S['SkirtF2']=E3((-.12*fr_-.25*h*.5,0,0));S['SkirtB1']=E3((.55*tr_-.35*max(h,0)*.4+P['sk'][1],0,0));S['SkirtB2']=E3((.15*tr_-.15*h,0,0))
    return Q,X,S
SEC=[('Pad.L','Shoulder.L',24,.55,.03,6),('Pad.R','Shoulder.R',24,.55,.03,6),('SkirtF1','Hips',17,.45,.07,16),('SkirtF2','SkirtF1',14,.42,.10,20),('SkirtB1','Hips',17,.45,.07,16),('SkirtB2','SkirtB1',14,.42,.10,20)]
exec(open('/root/w/clipes_tigre.py').read())
CAM=json.load(open('/root/w/camadas_tigre.json')) if os.path.exists('/root/w/camadas_tigre.json') else []   # [clipe, quadro, meia largura, {canal: desvio}], feitas por limpa_tigre.py
def lomba(t,f,w):u=max(1-abs(t-f)/w,0.);return u*u*(3-2*u)
def veste(nm,fn,cam):
    cam=[(f,w,{k:A(v) for k,v in d.items()}) for c,f,w,d in cam if c==nm]
    def g(t):
        P=fn(t)
        for f,w,d in cam:
            u=lomba(t,f,w)
            if u>0:
                for k,v in d.items():P[k]=P[k]+v*u
        return P
    return g if cam else fn
CL={nm:(veste(nm,fn,CAM),N,lp) for nm,(fn,N,lp) in CL.items()}

if __name__=='__main__':
    exec(open('/root/w/fx_tigre.py').read()) if not os.environ.get('CLIPES') else None
    if os.environ.get('CLIPES'):
        ORDER=[c for c in ORDER if c in os.environ['CLIPES'].split(',') or c in('Idle','Defense_Idle')];fx=lambda *a:{}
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
            for g in('Head','Hand.R','Hand.L','Fingers.L','Axe','Foot.L','Foot.R','Toes.L','Toes.R','Shin.L','Shin.R','Hips','Chest','Pad.L','Pad.R','Forearm.L','Forearm.R','SkirtF2','SkirtB2'):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
