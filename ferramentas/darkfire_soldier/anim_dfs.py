# Darkfire Soldier: rig.blend -> 7 clipes + efeitos. uso: python anim_dfs.py SAIDA [sem_glb]
import sys,os;sys.path[:0]=['/root/w/s','/root/w']
from motor import *
PASTA=os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'clipes_dfs.py')) else '/root/w/s'
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=float(os.environ.get('SHY','-.13'))
sc,rg,o,H,T,PAR,BO=abre('/root/w/dfs/rig.blend','Darkfire_Soldier_Rig','Darkfire_Soldier')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
def quad3(a,b):a=nz(a);b=nz(A(b,float)-a*(A(b,float)@a));return np.stack([a,b,cruz3(a,b)],1)
# espada: eixo do cabo, plano da lamina e sentido do fio (lado de fora da curva), medidos na malha. punho e espada sao uma peca so
SWP=co[dm=='Sword'];LAM=SWP[(SWP[:,2]<.40)];POMO=SWP[SWP[:,1].argmax()];PONTA=SWP[SWP[:,1].argmin()];GD=A([.262,-.052,.452]);D0=nz(GD-A([.205,.082,.548]))
_c=LAM.mean(0);_v=np.linalg.svd(LAM-_c)[2];PL=_v[2];N0=PONTA-GD;N0=-nz(N0-D0*(N0@D0)-PL*(N0@PL));N0=nz(N0-D0*(N0@D0));MS0=quad3(D0,N0).T
UA0={s:nz(H['Forearm.'+s]-H['UpperArm.'+s]) for s in 'LR'};FA0={s:nz(H['Hand.'+s]-H['Forearm.'+s]) for s in 'LR'};DOB0={s:nz(cruz3(UA0[s],FA0[s])) for s in 'LR'}
MU0={s:quad3(UA0[s],DOB0[s]).T for s in 'LR'};MF0={s:quad3(FA0[s],DOB0[s]).T for s in 'LR'}
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return nz(v-u*(v@u))
PLJ={s:nz(polo('Thigh.'+s,'Shin.'+s,'Foot.'+s)*[1,1,0]*.6+[(.12 if s=='L' else -.12),-.7,0]) for s in 'LR'}
def _jo(s):
    a,b,c=H['Thigh.'+s],H['Shin.'+s],H['Foot.'+s];k,_,_=ik(a,c,np.linalg.norm(b-a),np.linalg.norm(c-b),PLJ[s]);u=nz(c-a);p=cruz3(u,nz(k-a-u*((k-a)@u)));return quad3(k-a,p).T,quad3(c-k,p).T
def _jr(s):   # joelho na posicao do modelo: o desenho da perna parada nao muda
    a,b,c=H['Thigh.'+s],H['Shin.'+s],H['Foot.'+s];u=nz(c-a);p=nz(cruz3(u,PLJ[s]));return quad3(b-a,p).T,quad3(c-b,p).T
QT0,QS0=({s:_jr(s)[i] for s in 'LR'} for i in(0,1))
BOL={s:H['Toes.'+s]*[1,1,0] for s in 'LR'}
FLM=[b for b in BO if b.startswith('Flame')];SWF=['SwFire1','SwFire2','SwFire3'];CAB={k:[f'{k}{i}' for i in range(1,4 if k[0]=='H' else 3)] for k in('HairC','HairL','HairR','LockL','LockR')};DED=['Index','Middle','Ring','Pinky']
# hp quadril; hr/sp/ch tronco; hd cabeca (mundo); f* pes (f*r: calcanhar sobe, gira); wL/wR pulsos (espaco do peito); e* polo do cotovelo; sd/se cabo e fio da espada (mundo); tR giro da palma, gR mao direita, fg dedos fecham; fo fogo da espada: angulo contra a lamina, balanco extra
BASE=dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),wL=tuple(H['Hand.L']),eL=(.75,.55,-.35),wR=tuple(H['Hand.R']),eR=(-.75,.55,-.35),sd=tuple(D0),se=tuple(N0),gR=(0,0,0),tR=(0,),fg=(0,),shr=(0,0),rz=(0,),jo=(0,0),fo=(14,),wv=(1,),rj=(0,0,0,0),uj=(0,))   # rj: junta do punho da espada (giro e dobra em graus); uj=1 usa rj no lugar de sd/se
JT_=[0.]*4;err={};GMAX=np.radians(80);PMAX=np.radians(48);PADF,PADD=.90,.026
PM_=[A([.208,.086,.549])-H['Hand.L'],A([.222,.050,.520])-H['Hand.L']]
def livra(q,wr,fa,folga=.018):   # afasta o cabo do antebraco: mede o pomo e o meio do cabo contra o eixo do braco e gira a espada so o que falta
    for p0 in PM_:
        p=q.apply(p0);s_=float(np.clip(p@fa,0,.125));d=p-fa*s_;D=float(np.linalg.norm(d));r=.028+.022*min(s_/.10,1)+folga;x=(r-D)/.010;k=.010*np.log1p(np.exp(min(x,40)))   # degrau macio, sem tranco
        if k>1e-4 and D>1e-5:q=R.from_rotvec(nz(cruz3(p,d))*min(k/np.linalg.norm(p),.7))*q
    return q
def nota(k,v):err[k]=max(err.get(k,0),float(v))
mole=lambda v,m:v if abs(v)<m*.7 else np.sign(v)*(m*.7+m*.3*np.tanh((abs(v)-m*.7)/(m*.3)))
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);tt=2*pi*t/N
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        # a clavicula sobe sozinha quando a mao passa da altura do ombro
        d_=nz(A(P[w])-H[ua]);sb=float(np.clip((d_[2]+.35)/1.2,0,1))*12+P['shr'][0 if s=='L' else 1];fr_=float(np.clip(-d_[1]-.35,0,.65))*14
        Q[sh]=Rc*E3((0,-sb*q,-fr_*q));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh)
        el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(nz(P[e])));nota('mao'+s,er)
        u,f=nz(el-X[ua]),nz(wr-el);hx=nz(cruz3(u,f));nota('dobra'+s,np.degrees(np.arccos(np.clip(u@f,-1,1))))   # cotovelo so dobra: braco e antebraco no mesmo plano
        Q[ua]=R.from_matrix(quad3(u,hx)@MU0[s]);Q[fo]=R.from_matrix(quad3(f,hx)@MF0[s]);X[fo]=el;X[ha]=wr;ax=FA0[s]
        if s=='L':
            if P['uj'][0]>.5:rj=P['rj'];tw=np.radians(rj[0]);qm=Q[fo]*R.from_rotvec(ax*tw)*R.from_rotvec(np.radians(rj[1:]));nota('punho',np.linalg.norm(rj[1:]));nota('giro',abs(rj[0]))
            else:
                qt=R.from_matrix(quad3(P['sd'],P['se'])@MS0);rel=Q[fo].inv()*qt;tw0=twist(rel,ax);tw=mole(tw0,GMAX);d=(R.from_rotvec(ax*tw0).inv()*rel).as_rotvec();a=float(np.linalg.norm(d));lim=mole(a,PMAX);d=d*(lim/a) if a>1e-6 else d
                qm=livra(Q[fo]*R.from_rotvec(ax*tw)*R.from_rotvec(d),wr,-f);rel=Q[fo].inv()*qm;tw=twist(rel,ax);dd=(R.from_rotvec(ax*tw).inv()*rel).as_rotvec();JT_[:]=[np.degrees(tw),*np.degrees(dd)]   # o cabo comprido nao entra no antebraco
                nota('giro',abs(np.degrees(tw)));nota('punho',np.degrees(np.linalg.norm(dd)));nota('desv',np.degrees(np.arccos(np.clip(qm.apply(D0)@nz(P['sd']),-1,1))))
            Q[ha]=qm;Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.5)
        else:tw=np.radians(P['tR'][0]);g=E3(P['gR']);Q[ha]=Q[fo]*R.from_rotvec(ax*tw)*g;Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.5)
        # ombreira: acompanha a subida do braco e se afasta do pescoco
        ul=Q[sh].inv().apply(u);y0=UA0[s][1];ul=nz([ul[0],ul[1] if ul[1]<y0 else y0+.22*(ul[1]-y0),ul[2]]);v=swing(UA0[s],ul).as_rotvec();a=float(np.linalg.norm(v));qp=R.from_rotvec(v*(PADF*(.55+.45*min(a/1.1,1))))   # braco para tras quase nao leva a ombreira
        X['Pad.'+s]=pl('Pad.'+s,sh)+Q[sh].apply(A([q*.9,0,.45]))*PADD*min(a/1.2,1.6);S['Pad.'+s]=qp;Q['Pad.'+s]=Q[sh]*qp
    X['Sword']=pl('Sword','Hand.L');Q['Sword']=Q['Hand.L']
    a=P['fg'][0]
    for i,k in enumerate(DED):
        b=a+4*sin(i*1.3)*min(abs(a)/20,1);X[k+'1']=pl(k+'1','Hand.R');Q[k+'1']=Q['Hand.R']*R.from_rotvec([0,-np.radians(b*.85),0]);X[k+'2']=X[k+'1']+Q[k+'1'].apply(H[k+'2']-H[k+'1']);Q[k+'2']=Q[k+'1']*R.from_rotvec([0,-np.radians(b*1.05),0])
    X['Thumb1']=pl('Thumb1','Hand.R');Q['Thumb1']=Q['Hand.R']*R.from_rotvec(A([-.35,.8,0])*np.radians(a*.45));X['Thumb2']=X['Thumb1']+Q['Thumb1'].apply(H['Thumb2']-H['Thumb1']);Q['Thumb2']=Q['Thumb1']*R.from_rotvec(A([-.2,.9,0])*np.radians(a*.5))
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];f,fr=A(P['f'+s]),P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));bl=H[to];gp=BOL[s]+yaw.apply(bl-BOL[s])
        ank=root+f+gp+Qf.apply(H[ft]-bl);j=P['jo'][0 if s=='L' else 1];po=E3((0,0,j)).apply(sl(yaw,Q['Hips'],.4).apply(PLJ[s]))
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),po);nota('p'+s,er);u=nz(an-X[t_]);pw=cruz3(u,nz(kn-X[t_]-u*((kn-X[t_])@u)));Q[t_]=R.from_matrix(quad3(kn-X[t_],pw)@QT0[s]);X[sn]=kn;Q[sn]=R.from_matrix(quad3(an-kn,pw)@QS0[s]);X[ft]=an;Q[ft]=Qf
        X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else max(0,fr[0]-55)+min(fr[0],55)*min(1,max(f[2],0)/.05)*.45,0,0))
    # fogo: cada lingua treme com fase propria; voltas inteiras por clipe, para o clipe fechar
    w=P['wv'][0];cy=max(1,round(N/26))
    for i,b in enumerate(FLM):
        k=cy+(i*7%3)-1;k=max(k,1);p=i*2.399;S[b]=E3((8*w*(sin(k*tt+p)),9*w*(sin((k+1)*tt+p*1.7)),0))
    a=P['fo'][0];ax_=PL_AX
    for i,b in enumerate(SWF):S[b]=R.from_rotvec(ax_*np.radians(a*(.75,.30,.15)[i]+(2.,4.5,7.)[i]*w*sin(cy*tt-i*.95)))*R.from_rotvec(N0*np.radians((1.5,3.5,6.)[i]*w*sin((cy+1)*tt-i*1.1+.8)))
    # cabelo: um pouco de peso para baixo e uma brisa lenta com atraso da raiz para a ponta
    c2=max(1,round(N/60));gv=lambda b,p,k:sl(I,swing(nz(T[b]-H[b]),Q[p].inv().apply(T[b]-H[b])),k)
    for j,(k,L) in enumerate(CAB.items()):
        for i,b in enumerate(L):
            g=.8*w*(1.6+1.5*i);S[b]=E3((g*.7*sin(c2*tt-i*.75-j*.5),0,0))*E3((0,g*sin(c2*tt-i*.75-j*.4+.6),0))
            if i==0:S[b]=gv(b,'Head',.35)*S[b]
    return Q,X,S
# eixo que encosta a chama na lamina: perpendicular ao fio e ao cabo, no sentido que leva a ponta da chama para o plano da lamina
_f=co[np.isin(dm,SWF)];_p=_f[_f[:,2].argmin()]-H['SwFire1'];_n=nz(PL);_n=_n if (LAM.mean(0)-_f.mean(0))@_n>0 else -_n;PL_AX=nz(cruz3(_p,_n))
print('espada: cabo',D0.round(3),'fio',N0.round(3),'normal',_n.round(3),'ponta',PONTA.round(3),'pomo',POMO.round(3),'chama longe do plano',round(float((LAM.mean(0)-_f.mean(0))@_n),3))
def alcanca(P):   # troca a meta da lamina pela que o punho alcanca nessa pose
    c=pz(P);Q,_,_=solve(c);return {**P,'sd':tuple(Q['Sword'].apply(D0)),'se':tuple(Q['Sword'].apply(N0))}
def curve(keys):   # entre as chaves a espada segue a junta do punho, e nao o mundo: o cabo nunca cruza o braco no caminho
    cur=dict(BASE);Ts=[];V={k:[] for k in BASE}
    for f,d in keys:
        cur=dict(BASE) if d=='idle' else {**cur,**d};c={k:np.atleast_1d(A(v,float)) for k,v in cur.items()};Ts.append(f)
        if d!='idle' and np.any(d.get('rj',0)):c['rj']=A(d['rj'],float)
        else:c['uj']=A([0.]);solve(c);c['rj']=A(JT_)
        c['uj']=A([1.])
        for k in BASE:V[k].append(c[k])
    F={k:PC(Ts,np.stack(v)) for k,v in V.items()};return lambda t:{k:F[k](np.clip(t,Ts[0],Ts[-1])) for k in F}
SEC=[]
for k,L in CAB.items():
    for i,b in enumerate(L):SEC.append((b,'Head' if i==0 else L[i-1],14-2.2*i,.50-.05*i,(.07 if k[0]=='H' else .05)+.045*i,(9 if k[0]=='H' else 7)+7*i))
SEC+=[(b,'Sword' if i==0 else SWF[i-1],19-3*i,.55,.05+.03*i,7+9*i) for i,b in enumerate(SWF)]+[(b,PAR[b],17,.42,.13,26) for b in FLM]
def arruma(Q,X):   # cabelo: as mechas de tras ficam fora das costas e das ombreiras, as da frente fora do peito
    qi=Q['Chest'].inv();ax=Q['Chest'].apply([1.,0,0])
    for k,L in CAB.items():
        for i,b in enumerate(L):
            p0=L[i-1] if i else 'Head';X[b]=X[p0]+Q[p0].apply(H[b]-H[p0]);p=X[b]+Q[b].apply(T[b]-H[b]);c=qi.apply(p-X['Chest'])+H['Chest'];LL=np.linalg.norm(T[b]-H[b])
            if k[0]=='H':fal=max(np.interp(c[2],[.70,.79,.84,.88],[.128,.124,.106,.06])-c[1],0)
            else:fal=min(-np.interp(c[2],[.74,.79,.83,.87],[.077,.073,.055,.01])-c[1],0)
            if abs(fal)>1e-5:
                q=R.from_rotvec(ax*np.clip(fal/LL,-.8,.8))
                for c_ in L[i:]:Q[c_]=q*Q[c_]
    return Q,X
exec(open(PASTA+'/clipes_dfs.py').read())
if not os.environ.get('SEMFX'):exec(open(PASTA+'/fx_dfs.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    CACHE={}
    def quadro(nm,f):
        if (nm,f) in CACHE:return CACHE[nm,f]
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        CACHE[nm,f]=arruma(Q,X);return CACHE[nm,f]
    for nm in ORDER:
        err.clear();mn={};pi_=[]
        for f in range(CL[nm][1]+1):
            err.pop('punho',0);err.pop('giro',0);err.pop('desv',0);Q,X=quadro(nm,f);solve(CL[nm][0](f),f,CL[nm][1]);pi_.append((round(err.get('giro',0)),round(err.get('punho',0)),round(err.get('desv',0))))
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        p_=A(pi_);print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items() if v>.002},'giro/punho/desvio max',p_.max(0).tolist(),'q',p_.argmax(0).tolist(),'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
