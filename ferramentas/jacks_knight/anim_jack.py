# Jack's Knight: rig.blend -> 7 clipes + efeitos. uso: python anim_jack.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=float(os.environ.get('SHY','.05'))
sc,rg,o,H,T,PAR,BO=abre('/root/w/jack/rig.blend','Jack_Rig','Jack')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
# espada: direcao da lamina (punho -> ponta) e fio; escudo: frente e eixo comprido. medidos na malha
SWP=co[dm=='Sword'];PONTA=SWP[SWP[:,2].argmin()];PUN=A([-.186,-.026,.436]);D0=nz(PONTA-PUN);N0=A([.883,-.070,-.464]);N0=nz(N0-D0*(N0@D0));MEIO=PUN+D0*.10
SN0=nz([.581,-.810,.086]);SU0=A([-.150,0,.988]);SU0=nz(SU0-SN0*(SU0@SN0));SHP=co[dm=='Shield']
def quad3(a,b):a=nz(a);b=nz(A(b,float)-a*(A(b,float)@a));return np.stack([a,b,cruz3(a,b)],1)
MS0=quad3(D0,N0).T;ME0=quad3(SN0,SU0).T
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
def _jo(s):   # joelho no repouso, no mesmo plano que a IK usa
    a,b,c=H['Thigh.'+s],H['Shin.'+s],H['Foot.'+s];k,_,_=ik(a,c,np.linalg.norm(b-a),np.linalg.norm(c-b),PLJ[s]);u=nz(c-a);p=cruz3(u,nz(k-a-u*((k-a)@u)));return quad3(k-a,p).T,quad3(c-k,p).T
PLJ={s:nz(A(polo('Thigh.'+s,'Shin.'+s,'Foot.'+s))*[1,1,0]+[0,-.6,0]) for s in 'LR'}
QT0,QS0=({s:_jo(s)[i] for s in 'LR'} for i in(0,1))
# hp quadril; hr/sp/ch tronco; hd cabeca (mundo); f* pes; wL/wR pulsos (espaco do peito); e* polo do cotovelo; sd,se lamina e fio (mundo); sn,su frente e cima do escudo (mundo); vt vento no pano
BASE=dict(hp=(0,0,-.006),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),
 wL=tuple(H['Hand.L']),eL=(.62,.75,-.1),sn=tuple(SN0),su=tuple(SU0),wR=tuple(H['Hand.R']),eR=(-.62,.75,-.1),sd=tuple(D0),se=tuple(N0),shr=(0,0),rz=(0,),vt=(1,))
curve=fcurva(BASE);err={};PADF=float(os.environ.get('PADF','1.'));PMAX=np.radians(68);PADD=float(os.environ.get('PADD','.03'))
# saiote: 10 gomos; cada um abre so o bastante para a coxa nao atravessar, e pende com o peso
NS=10;SK=[f'Saia{k}' for k in range(NS)];SP=np.stack([H[b] for b in SK]);SV=np.stack([T[b]-H[b] for b in SK]);ER=np.stack([nz([v[0],v[1],0]) for v in SV]);AXS=np.stack([nz(cruz3(v,e)) for v,e in zip(SV,ER)])
N2=2*NS;_mx=lambda q:np.stack([q[k//2] if k%2==0 else (q[k//2]+q[(k//2+1)%NS])/2 for k in range(N2)])
SP2,SV2=_mx(SP),_mx(SV);ER2=np.stack([nz([v[0],v[1],0]) for v in SV2]);AX2=np.stack([nz(cruz3(v,e)) for v,e in zip(SV2,ER2)])   # raios entre os gomos tambem sao testados
ALF=np.radians(np.arange(0,121,4.));_s=A([.3,.5,.7,.85,1.])
def _gira(al):  # SV girado de al em volta de AXS: (gomos, angulos, 3)
    c,s=np.cos(al)[...,None],np.sin(al)[...,None];return SV2[:,None]*c+np.cross(AX2,SV2)[:,None]*s
GR=SP2[:,None,None]+_gira(np.tile(ALF,(N2,1)))[:,:,None]*_s[None,None,:,None]   # pontos do pano por angulo
def _dist(p,a,b):d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[...,None]*d,axis=-1)
COX=float(os.environ.get('COX','.062'));RS=COX*A([.92,.97,1.,1.,1.]);R0=[np.minimum(_dist(GR[:,:1],H['Thigh.'+s],H['Shin.'+s]),RS) for s in 'LR']
def saia(Q,X,zc):
    qi=Q['Hips'].inv();g=np.full((N2,len(ALF)),9.)
    for i,s in enumerate('LR'):
        a=H['Thigh.'+s];b=a+qi.apply(X['Shin.'+s]-X['Thigh.'+s]);g=np.minimum(g,(_dist(GR,a,b)-R0[i]).min(-1))
    al=np.zeros(N2)
    for k in range(N2):
        j=np.where(g[k]<-1e-4)[0]
        if len(j):j=j[-1];al[k]=ALF[-1] if j+1>=len(ALF) else ALF[j]+(ALF[j+1]-ALF[j])*(-g[k,j])/max(g[k,j+1]-g[k,j],1e-9)
    al=np.maximum(al[::2],.97*np.maximum(al[1::2],np.roll(al[1::2],1)));dn=qi.apply([0,0,-1.]);pe_=np.arctan2((ER@dn),max(-dn[2],.05));rs=np.arctan2((SV*ER).sum(1),-SV[:,2]);gr=np.clip((pe_-rs*np.clip(1-abs(pe_)*0,0,1)+rs*1.)*.6,-.10,.75)
    al=np.minimum(al+(al>1e-6)*.05,1.55);req=np.maximum(al,.0);al=np.maximum(al,gr);viz=np.maximum(np.roll(al,1),np.roll(al,-1));al=np.maximum(al,viz*.72-.02);al=np.maximum(al*.7+.15*(np.roll(al,1)+np.roll(al,-1)),req)
    # a barra nao entra no chao
    for _ in range(4):
        c,s=np.cos(al)[:,None],np.sin(al)[:,None];p=SP+(SV*c+np.cross(AXS,SV)*s)*1.04;zz=X['Hips'][2]+Q['Hips'].apply(p-H['Hips'])[:,2]-zc;f=zz<.008
        if not f.any():break
        al=np.where(f,al-np.clip((.008-zz)*9,0,.35),al)
    return al,np.minimum(req,al)
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);per=N if N in(60,120) else 90
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh)
        el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err['mao'+s]=max(err.get('mao'+s,0),er)
        g_=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*g_;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo]);au=nz(H[fo]-H[ua])
        qm=R.from_matrix(quad3(P['sn'],P['su'])@ME0) if s=='L' else R.from_matrix(quad3(P['sd'],P['se'])@MS0)
        tw=twist(Q[fo].inv()*qm,ax);err['giro'+s]=max(err.get('giro'+s,0),abs(np.degrees(tw)));tw=np.clip(tw,-2.3,2.3)
        Q[ua]=Q[ua]*R.from_rotvec(au*tw*.15);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.72);v=(Q[fo].inv()*qm).as_rotvec();a=np.linalg.norm(v);err['punho'+s]=max(err.get('punho'+s,0),np.degrees(a))
        if a>(pm:=PMAX if s=='R' else PMAX*.85):qm=Q[fo]*R.from_rotvec(v*pm/a)
        Q[ha]=qm;X['Pad.'+s]=pl('Pad.'+s,sh);S['Pad.'+s]=R.from_rotvec(g_.as_rotvec()*PADF)
    X['Sword']=pl('Sword','Hand.R');Q['Sword']=Q['Hand.R'];X['Shield']=pl('Shield','Hand.L');Q['Shield']=Q['Hand.L']
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));gp=lambda p:H[ft]*[1,1,0]+yaw.apply(p-H[ft]*[1,1,0])
        if fr[0]>0:bl=A([H[to][0],H[to][1],0.]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        else:ank=root+f+gp(H[ft])
        po=cruz3(nz(ank-X[t_]),yaw.apply(cruz3(PLJ[s],[0,0,-1.])));kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),po);err['p'+s]=max(err.get('p'+s,0),er)
        u=nz(an-X[t_]);pw=cruz3(u,nz(kn-X[t_]-u*((kn-X[t_])@u)));Q[t_]=R.from_matrix(quad3(kn-X[t_],pw)@QT0[s]);X[sn]=kn;Q[sn]=R.from_matrix(quad3(an-kn,pw)@QS0[s]);X[ft]=an;Q[ft]=Qf;X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else max(0,fr[0]-50),0,0))
    al,_=saia(Q,X,root[2]);vt=float(P['vt'][0])
    for k,b in enumerate(SK):S[b]=R.from_rotvec(AXS[k]*(al[k]+vt*.022*np.sin(2*pi*t/per-k*1.3)))
    # cabelo: a ponta acompanha as costas, a raiz acompanha a cabeca
    d=Q['Head'].inv()*Rc;w=vt*np.sin(2*pi*t/per-.8);w2=vt*np.sin(2*pi*t/per-1.7);S['Hair1']=sl(I,d,.62)*E3((-1.2*w-1.0,0,1.0*w2));S['Hair2']=sl(I,d,.24)*E3((-1.8*w2-1.4,0,0));
    for q,s in((1,'L'),(-1,'R')):S['Mecha.'+s]=sl(I,d,.72)*E3((1.3*w+.8,0,.8*q*w2))
    return Q,X,S
SEC=[('Pad.L','Shoulder.L',22,.5,.04,5),('Pad.R','Shoulder.R',22,.5,.04,5),('Hair1','Head',11,.45,.16,12),('Hair2','Hair1',9,.42,.22,16),('Mecha.L','Head',12,.45,.14,11),('Mecha.R','Head',12,.45,.14,11)]+[(b,'Hips',15,.5,.10,9) for b in SK]
exec(open('/root/w/clipes_jack.py').read())
if not os.environ.get('SEMFX'):exec(open('/root/w/fx_jack.py').read())
def arruma(Q,X):   # a mola nao pode enfiar o cabelo na armadura nem o pano no chao
    for s in 'LR':   # a ombreira acompanha o braco inteiro e desliza com ele para fora, longe da gola e do elmo
        b,sh,ua='Pad.'+s,'Shoulder.'+s,'UpperArm.'+s;u0=nz(H['Forearm.'+s]-H[ua]);u=nz(Q[ua].apply(u0));e=np.arccos(np.clip(u@Q[sh].apply(u0),-1,1));X[b]=X[sh]+Q[sh].apply(H[b]-H[sh])+u*PADD*min(e/1.4,1.)
    qi=Q['Chest'].inv()
    for b,sg in(('Hair1',1),('Hair2',1),('Mecha.L',-1),('Mecha.R',-1)):
        if b=='Hair2':X[b]=X['Hair1']+Q['Hair1'].apply(H[b]-H['Hair1'])
        c=qi.apply(X[b]+Q[b].apply(T[b]-H[b])-X['Chest'])+H['Chest'];fal=(T[b][1]-c[1])*sg-.002
        if fal>0:
            L=np.linalg.norm(T[b]-H[b]);q=R.from_rotvec(Q['Chest'].apply([1.,0,0])*sg*min(fal/L,.8));Q[b]=q*Q[b]
            if b=='Hair1':Q['Hair2']=q*Q['Hair2']
    rq=saia(Q,X,X['Root'][2])[1];qh=Q['Hips'].inv()   # nem ficar atras da coxa
    for k,b in enumerate(SK):
        a=twist(qh*Q[b],AXS[k])
        if a<rq[k]:Q[b]=Q['Hips']*R.from_rotvec(AXS[k]*(rq[k]-a))*(qh*Q[b])
    for b in SK:
        p=X[b][2]+Q[b].apply((T[b]-H[b])*1.05)[2]-X['Root'][2]
        if p<.004:v=Q[b].apply(T[b]-H[b]);Q[b]=R.from_rotvec(nz(cruz3(v,[0,0,1.]))*min((.004-p)/max(np.hypot(v[0],v[1]),.05),.8))*Q[b]
    return Q,X
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        return arruma(Q,X)
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
