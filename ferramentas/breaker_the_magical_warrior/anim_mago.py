# Breaker the Magical Warrior (Magician Warrior): rig.blend -> 7 clipes + efeitos. uso: python anim_mago.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=float(os.environ.get('SHY','.05'))
sc,rg,o,H,T,PAR,BO=abre('/root/w/mago/rig.blend','Breaker_Rig','Breaker')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b]);CN='ABCDEF'
# espada: direcao da lamina (pomo -> ponta) e fio; escudo: frente e eixo comprido. medidos na malha
SWP=co[dm=='Sword'];PONTA=SWP[SWP[:,2].argmin()];POMO=SWP[SWP[:,2].argmax()];D0=nz(PONTA-POMO);N0=A([.605,.518,-.605]);N0=nz(N0-D0*(N0@D0));JOIA=A([-.185,-.068,.375])
SN0=nz([.415,-.909,.024]);SU0=A([-.034,.011,.999]);SU0=nz(SU0-SN0*(SU0@SN0));SHP=co[dm=='Shield']
def quad3(a,b):a=nz(a);b=nz(A(b,float)-a*(A(b,float)@a));return np.stack([a,b,cruz3(a,b)],1)
MS0=quad3(D0,N0).T;ME0=quad3(SN0,SU0).T;CT=A([.170,-.060,.436])   # CT: miolo do punho esquerdo, onde o escudo encosta
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
PLJ={s:A(polo('Thigh.'+s,'Shin.'+s,'Foot.'+s)) for s in 'LR'}
# hp quadril; hr/sp/ch tronco; hd cabeca (mundo); f* pes; wL/wR pulsos (espaco do peito); e* polo do cotovelo; sd,se lamina e fio (mundo); sn,su frente e cima do escudo (mundo); cp capa (sobe atras, abre); cw vento; cg peso; tb tabardo
BASE=dict(hp=(0,0,-.006),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),
 wL=(.176,-.050,.475),eL=(.62,.75,-.1),sn=tuple(SN0),su=tuple(SU0),wR=(-.176,-.050,.470),eR=(-.62,.75,-.1),sd=tuple(D0),se=tuple(N0),shr=(0,0),rz=(0,),cp=(0,0),cw=(1,),cg=(1,),tb=(0,))
DV=json.load(open('/root/w/desvio_mago.json')) if os.path.exists('/root/w/desvio_mago.json') else {}
def soma(P,nm):
    d=DV.pop(nm,None);return {k:(tuple(np.atleast_1d(A(v,float))+A(d['v'][k][0])) if d and k in d['v'] else v) for k,v in P.items()}
BASE=soma(BASE,'Idle');curve=fcurva(BASE);err={};PADF=float(os.environ.get('PADF','.30'))
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh)
        el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err['mao'+s]=max(err.get('mao'+s,0),er)
        g_=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*g_;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo]);au=nz(H[fo]-H[ua])
        qm=R.from_matrix(quad3(P['sn'],P['su'])@ME0) if s=='L' else R.from_matrix(quad3(P['sd'],P['se'])@MS0)
        tw=twist(Q[fo].inv()*qm,ax);k0=GIRO.get(s)
        if k0 is not None:tw=k0+(tw-k0+pi)%(2*pi)-pi   # segue o giro do quadro anterior: nao pula 360 graus
        if s=='L':QE=qm;tw=np.clip(tw*.35,-.7,.7);Q[fo]=Q[fo]*R.from_rotvec(ax*tw);Q[ha]=qm=Q[fo]   # o escudo encosta no punho e gira em volta dele; o punho segue o antebraco
        else:Q[ua]=Q[ua]*R.from_rotvec(au*tw*.12);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.75);Q[ha]=qm
        pu=np.degrees(np.linalg.norm((Q[fo].inv()*qm).as_rotvec()));err['punho'+s]=max(err.get('punho'+s,0),pu);err['giro'+s]=max(err.get('giro'+s,0),abs(np.degrees(tw)))
        X['Pad.'+s]=pl('Pad.'+s,sh);S['Pad.'+s]=R.from_rotvec(g_.as_rotvec()*PADF)
    X['Sword']=pl('Sword','Hand.R');Q['Sword']=Q['Hand.R'];Q['Shield']=QE;X['Shield']=X['Hand.L']+Q['Hand.L'].apply(CT-H['Hand.L'])+QE.apply(H['Shield']-CT);th={}
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));gp=lambda p:H[ft]*[1,1,0]+yaw.apply(p-H[ft]*[1,1,0])
        if fr[0]>0:bl=A([H[to][0],H[to][1],0.]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        else:ank=root+f+gp(H[ft])
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(PLJ[s]));err['p'+s]=max(err.get('p'+s,0),er)
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf;X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else max(0,fr[0]-50),0,0))
        v=Q['Hips'].inv().apply(kn-X[t_]);v0=H[sn]-H[t_];th[s]=np.degrees(np.arctan2(-v[1],-v[2])-np.arctan2(-v0[1],-v0[2]))
    # tabardo: pende na vertical e fica a frente da coxa que sobe
    pit=np.degrees(np.arcsin(np.clip(-Q['Hips'].apply([0,0,1.])[1],-1,1)));dt=np.clip((pit-25)/35,0,1);tb=min(-pit*.85*(1-dt*(1-np.clip((X['Hips'][2]-root[2]-.12)/.30,0,1))),-74*np.tanh(max(th['L'],th['R'],0)/74)*(1-dt),0)-3*(1-dt)+P['tb'][0];per=N if N in(60,120) else 90;S['Tab1']=E3((tb*.92+1.2*np.sin(2*pi*t/per),0,0));S['Tab2']=E3((-tb*.25+1.8*np.sin(2*pi*t/per-.9)-1.,0,0))
    for _ in range(5):   # a barra do tabardo tambem nao entra no chao
        q1=Q['Hips']*S['Tab1'];x2=X['Hips']+Q['Hips'].apply(H['Tab1']-H['Hips'])+q1.apply(H['Tab2']-H['Tab1']);q2=q1*S['Tab2'];d_=q2.apply(H['Tab2']-T['Tab2']);fal=.018-(x2+q2.apply(BAR['T']-H['Tab2']))[:,2].min()+root[2]
        if fal<=0:break
        S['Tab2']=S['Tab2']*E3((min(fal*320,28)*(1 if d_[1]<0 else -1),0,0))
    # capa: cp=(sobe atras, abre dos lados); perna que recua empurra a barra; agachado, a barra deita no chao
    cp=P['cp'];cw=float(P['cw'][0]);pt=np.degrees(np.arcsin(np.clip(-Rc.apply([0,0,1.])[1],-1,1)));yw=Rc.apply([0,-1.,0]);Ry=R.from_rotvec([0,0,atan2(yw[0],-yw[1])]);G=sl(I,Rc.inv()*Ry,(.40 if pt>0 else .9)*float(P['cg'][0]));queda=H['Chest'][2]-X['Chest'][2]+root[2]
    for k,c in enumerate(CN):
        lado=(k-2.5)/2.5;bk=max(P['fR' if lado<0 else 'fL'][1],0)
        for j in(1,2,3):
            ph=2*pi*t/per-k*.9-j*.9;wv=cw*(.8+.8*j)*np.sin(ph);lift=(cp[0]+min(bk*120,16))*(1-abs(lado)*(.35 if cp[0]>=0 else .15))*(.45,.35,.25)[j-1]+wv*.6;spread=(cp[1]*(.5,.3,.2)[j-1]+wv*.3)*lado
            q=E3((lift,0,0))*R.from_rotvec([0,-np.radians(spread),0]);S[f'Cape{c}{j}']=G*q if j==1 else q
            if queda>.05 and j>1:S[f'Cape{c}{j}']=S[f'Cape{c}{j}']*E3(((queda-.05)*(230 if j==3 else 80)*float(P['cg'][0]),0,0))
        # a barra nao entra no chao: levanta os dois ultimos trechos conforme falta altura
        for _ in range(3):
            q1=Rc*S[f'Cape{c}1'];x2=X['Chest']+Rc.apply(H[f'Cape{c}1']-H['Chest']);x2=x2+q1.apply(H[f'Cape{c}2']-H[f'Cape{c}1']);q2=q1*S[f'Cape{c}2'];x3=x2+q2.apply(H[f'Cape{c}3']-H[f'Cape{c}2']);q3=q2*S[f'Cape{c}3']
            fal=np.clip(.022-(x3+q3.apply(BAR[c]-H[f'Cape{c}3']))[:,2].min()+root[2],0,.2)
            if fal<=0:break
            S[f'Cape{c}2']=S[f'Cape{c}2']*E3((fal*110,0,0));S[f'Cape{c}3']=S[f'Cape{c}3']*E3((fal*170,0,0))
    return Q,X,S
GIRO={}
BAR={'T':(lambda p:p[p[:,2]<.15][::4])(co[dm=='Tab2'])}
for c in CN:
    p_=co[dm==f'Cape{c}3'];i_=[p_[:,2].argmin()]+[(p_@A([np.cos(a),np.sin(a),0.])).argmax() for a in np.arange(0,2*pi,pi/3)];BAR[c]=p_[i_]
SEC=[('Pad.L','Shoulder.L',22,.5,.04,5),('Pad.R','Shoulder.R',22,.5,.04,5),('Tab1','Hips',15,.45,.16,16),('Tab2','Tab1',13,.42,.20,20)]
for c in CN:SEC+=[(f'Cape{c}1','Chest',11,.5,.18,12),(f'Cape{c}2',f'Cape{c}1',10,.45,.20,14),(f'Cape{c}3',f'Cape{c}2',9,.42,.22,16)]
exec(open('/root/w/clipes_mago.py').read())
CL=desvia(CL,DV)
if not os.environ.get('SEMFX'):exec(open('/root/w/fx_mago.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        for b in ['Tab2']+[f'Cape{c}3' for c in CN]:   # a mola pode empurrar a barra para dentro do chao: levanta em volta da propria junta
            for _ in range(3):
                v=Q[b].apply(BAR['T' if b=='Tab2' else b[4]]-H[b]);i=v[:,2].argmin();dz=.004-(X[b][2]+v[i][2]-X['Root'][2])
                if dz<=0:break
                Q[b]=R.from_rotvec(nz(cruz3(v[i],[0,0,1.]))*min(dz/max(np.hypot(v[i][0],v[i][1]),.06),.9))*Q[b]
        return Q,X
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in('Head','Hand.R','Hand.L','Sword','Shield','Toes.L','Toes.R','Foot.L','Foot.R','Shin.L','Shin.R','Hips','Chest','Pad.L','Pad.R','Tab2')+tuple(f'Cape{c}3' for c in CN):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
