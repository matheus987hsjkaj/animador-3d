# Lord of D. (Senhor dos Dragoes): rig.blend -> 7 clipes + Flute (toca a Flauta que Invoca Dragoes) + efeitos. uso: python anim_lord.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.02
sc,rg,o,H,T,PAR,BO=abre('lord/rig.blend','Lord_of_D_Rig','Lord_of_D')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
CAPE=[f'Cape{c}{j}' for c in 'ABCDE' for j in (1,2,3)]
DEDOS=[f'Dedo{k}.{s}' for s in 'LR' for k in range(5)];_e=np.load('/root/w/lord/dedos.npz');EIXO={k:_e[k.replace('.','_')] for k in DEDOS}
# flauta: bocal na boca do rosto, presa na cabeca; cada mao tem um eixo (indicador->minimo), um centro e um lado da palma, medidos em grip.py
BOCA=A([-.003,-.020,.804]);FD0=nz([0,-.985,-.17]);PEG={'L':.078,'R':.160};DIAG={'L':0.,'R':38.}
MAO={'L':(A([-.301,.952,-.057]),A([.162,.030,.425]),A([-.9,-.26,.34])),'R':(A([-.58,.06,-.81]),A([-.117,-.238,.689]),A([.80,.05,-.57]))}
def quad(ax,p):  # base ortonormal (eixo, palma, lateral)
    a=nz(ax);p=nz(p-a*(p@a));return np.stack([a,p,cruz3(a,p)],1)
BASE=dict(hp=(0,0,-.008),hr=(1,0,4),sp=(1,0,-1),ch=(0,0,-1),hd=(3,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),
 wL=(.211,-.012,.486),eL=(.75,.72,-.08),gL=(0,0,0),tL=(0,),wR=(-.193,-.128,.600),eR=(-.8,.35,-.45),gR=(-12,0,0),tR=(0,),shr=(0,0),rz=(0,),
 dL=(0,0,0,0,0),dR=(0,0,0,0,0),cp=(0,2),cw=(1,),cg=(1,),fl=(0,),fp=(-.05,-.17,.66),fv=(-.85,-.50,.12),fd=(0,0,0),aL=(0,),aR=(0,),rL=(-10,),rR=(-35,))
DV=json.load(open('/root/w/desvio_lord.json')) if os.path.exists('/root/w/desvio_lord.json') else {}
def soma(P,nm):
    d=DV.pop(nm,None);return {k:(tuple(np.atleast_1d(A(v,float))+A(d['v'][k][0])) if d and k in d['v'] else v) for k,v in P.items()}
BASE=soma(BASE,'Idle');curve=fcurva(BASE);err={}
def flauta(Q,X,P):
    """bocal e direcao da flauta: solta na frente do peito (fp,fv = onde a mao direita segura) ou presa na boca, conforme fl"""
    fl=float(P['fl'][0]);q=Q['Head'];d1=nz(q.apply(E3(P['fd']).apply(FD0)));m1=X['Head']+q.apply(BOCA-H['Head']);rc=Q['Chest'];d0=nz(rc.apply(P['fv']));g0=X['Chest']+rc.apply(P['fp']-H['Chest'])
    d=nz(sl(I,swing(d0,d1),fl).apply(d0));return (g0-d0*PEG['R'])*(1-fl)+m1*fl if fl in(0.,1.) else (g0*(1-fl)+(m1+d1*PEG['R'])*fl)-d*PEG['R'],d
def quat3(m):  # matriz 3x3 -> R
    return R.from_matrix(m)
def mao(s,d,rol):  # rotacao absoluta da mao que segura a flauta apontada para d, girada rol graus em volta dela
    ax,c,p=MAO[s];dn_=A([0,0,-1.])-d*(-d[2]);k=1 if s=='L' else -1;t=R.from_rotvec(d*np.radians(rol*k)).apply(nz(dn_));return R.from_rotvec(t*np.radians(DIAG[s]))*quat3(quad(d,t)@quad(ax,p).T)
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    aa={'L':float(P['aL'][0]),'R':float(P['aR'][0])};F0,FDw=flauta(Q,X,P)
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);wt=cs(P[w])
        k_=aa[s]
        if k_>0:qm=mao(s,FDw,P['r'+s][0]);wt=wt*(1-k_)+(F0+FDw*PEG[s]-qm.apply(MAO[s][1]-H[ha]))*k_
        el,wr,er=ik(X[ua],wt,ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err['mao'+s]=max(err.get('mao'+s,0),er)
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo])
        tw=np.radians(P['t'+s][0]);au=nz(H[fo]-H[ua]);Q[ua]=Q[ua]*R.from_rotvec(au*tw*.3);Q[fo]=Q[fo]*R.from_rotvec(ax*tw)
        Q[ha]=Q[fo]*E3(P['g'+s])
        if k_>0:
            tw=twist(Q[fo].inv()*qm,ax)*.65*k_;Q[fo]=Q[fo]*R.from_rotvec(ax*tw);Q[ha]=sl(Q[fo]*E3(P['g'+s]),qm,k_)
            if k_>.99:err['punho'+s]=max(err.get('punho'+s,0),np.degrees(np.linalg.norm((Q[fo].inv()*Q[ha]).as_rotvec())))
        for k in range(5):b_=f'Dedo{k}.{s}';X[b_]=pl(b_,ha);Q[b_]=Q[ha]*R.from_rotvec(EIXO[b_]*np.radians(P['d'+s][k]))
        X['Pad.'+s]=pl('Pad.'+s,sh);S['Pad.'+s]=R.from_rotvec(swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua])).as_rotvec()*PADF)
    th={}
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];q=1 if s=='L' else -1;f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));gp=lambda p:H[ft]*[1,1,0]+yaw.apply(p-H[ft]*[1,1,0])
        if fr[0]>0:bl=A([H[to][0],H[to][1],0.]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        else:ank=root+f+gp(H[ft])
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(nz([.25*q,-1,0])));err['p'+s]=max(err.get('p'+s,0),er)
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf;X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else max(0,fr[0]-50),0,0))
        v=Q['Hips'].inv().apply(kn-X[t_]);v0=H[sn]-H[t_];th[s]=np.degrees(np.arctan2(-v[1],-v[2])-np.arctan2(-v0[1],-v0[2]))
    # capa: cp=(sobe atras, abre dos lados); cw vento leve; cg peso (quanto a capa pende na vertical quando o tronco inclina); perna que recua empurra a capa
    per=N if N in(60,90) else 90;cp=P['cp'];cw=float(P['cw'][0]);pit=np.degrees(np.arcsin(np.clip(-Rc.apply([0,0,1.])[1],-1,1)));yw=Rc.apply([0,-1.,0]);Ry=R.from_rotvec([0,0,atan2(yw[0],-yw[1])]);ps=.35 if pit>0 else .85
    queda=H['Chest'][2]-X['Chest'][2]+root[2]
    G=sl(I,Rc.inv()*Ry,ps*float(P['cg'][0]))
    for k,c in enumerate('ABCDE'):
        lado=(k-2)/2.;bk=max(P['fR' if lado<=0 else 'fL'][1],P['fL' if lado==0 else ('fR' if lado<0 else 'fL')][1],0)
        for j in(1,2,3):
            ph=2*pi*t/per-k*1.1-j*.9;wv=cw*(1.0+.9*j)*np.sin(ph)
            lift=(cp[0]+min(bk*130,16))*(1-abs(lado)*(.45 if cp[0]>=0 else 1.15))*(.45,.35,.25)[j-1]+wv*.6;spread=(cp[1]*(.5,.3,.2)[j-1]+wv*.35)*lado
            q=E3((lift,0,0))*R.from_rotvec([0,-np.radians(spread),0]);S[f'Cape{c}{j}']=G*q if j==1 else q
            if queda>.05 and j>1:S[f'Cape{c}{j}']=S[f'Cape{c}{j}']*E3(((queda-.05)*(270 if j==3 else 90)*float(P['cg'][0]),0,0))   # agachado: a barra da capa deita no chao
    return Q,X,S
PADF=.25
SEC=[('Pad.L','Shoulder.L',20,.45,.05,8),('Pad.R','Shoulder.R',20,.45,.05,8)]
for c in 'ABCDE':SEC+=[(f'Cape{c}1','Chest',11,.5,.20,12),(f'Cape{c}2',f'Cape{c}1',10,.45,.22,14),(f'Cape{c}3',f'Cape{c}2',9,.42,.25,16)]
exec(open('/root/w/clipes_lord.py').read())
CL=desvia(CL,DV)
exec(open('/root/w/fx_lord.py').read())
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
            for g in('Head','Hand.R','Hand.L','Toes.L','Toes.R','Foot.L','Foot.R','Shin.L','Shin.R','Hips','Chest','Pad.L','Pad.R','CapeA3','CapeB3','CapeC3','CapeD3','CapeE3'):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
