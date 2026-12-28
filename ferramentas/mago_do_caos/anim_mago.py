# Mago do Caos: rig.blend -> 7 clipes + efeitos (dramatico). uso, em /root/w: python anim_mago.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
AQ=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '/root/w'
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.09
sc,rg,o,H,T,PAR,BO=abre('/root/w/mago/rig.blend','Mago_do_Caos_Rig','Mago_do_Caos')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
CP=co[dm=='Cajado'];TIP=CP[CP[:,2].argmax()];BOT=CP[CP[:,2].argmin()];GR=H['Cajado'];D0=nz(TIP-BOT);LB=float((GR-BOT)@D0);LT=float((TIP-GR)@D0)
# punho esquerdo fechado: eixo do furo = espelho do direito, para poder segurar o cajado
mir=lambda v:A([-v[0],v[1],v[2]]);fR=nz(GR-H['Hand.R']);GL=A([.112,-.074,.428]);fL_=nz(GL-H['Hand.L']);GA0=swing(mir(fR),fL_).apply(mir(D0))
planta=lambda x,y,ld,z=.003:tuple(A([x,y,z])+nz(ld)*LB)   # ponto da mao com a base do cajado no chao
LD0=(-.03,-.10,.99)
BASE=dict(hp=(0,.0,-.006),hr=(0,0,4),sp=(-1,0,0),ch=(-1,0,-2),hd=(5,0,0),fL=(.0,-.02,0),fLr=(0,4),fR=(-.004,.022,0),fRr=(0,-6),gR=(-.198,-.162,.573),gW=planta(-.186,-.105,LD0),pw=(1,),ld=LD0,lr=(0,),eR=(-.6,.8,-.2),
 wL=(.168,-.030,.478),eL=(.7,.7,0),hL=(0,0,0),tL=(0,),aL=(0,),dL=(.2,),shr=(0,0),rz=(0,),vt=(.12,),am=(0,),dz=(0,),ds=(0,))   # ds: quanto o cajado escorrega na mao, aproximando a cabeca dele; dz: parte do angulo entre braco e cajado que o cajado gira dentro do punho, em vez de dobrar o pulso
curve=fcurva(BASE);err={}
CAB=['C','L1','L2','R1','R2'];EIX={}
for k,c in enumerate(CAB):
    for i in(1,2,3):b=f'Cabelo{c}_{i}';d=nz(T[b]-H[b]);EIX[b]=(nz(cruz3(d,nz([d[0]*.5,.55,1.]))),k*1.3+i*-.9,[13,11,9][i-1])
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    def braco(s,wr,pole):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];el,w2,er=ik(X[ua],wr,ln(ua,fo),ln(fo,ha),Rc.apply(pole))
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(w2-el));X[ha]=w2;return er
    for s in'RL':
        q=1 if s=='L' else -1;sh='Shoulder.'+s;Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X['UpperArm.'+s]=pl('UpperArm.'+s,sh)
    # direita: a mao vai para onde o cajado pede
    ha='Hand.R';fo='Forearm.R';ax=nz(H[ha]-H[fo]);tg=nz(P['ld']);pw=P['pw'][0];g=cs(P['gR'])*(1-pw)+(root+P['gW'])*pw;off=GR-H[ha];wr=g-Rc.apply(off)
    for _ in range(7):
        er=braco('R',wr,P['eR']);v=Q[fo].apply(D0);dv=swing(v,tg);vk=R.from_rotvec(dv.as_rotvec()*(1-P['dz'][0])).apply(v);Qh=R.from_rotvec(tg*np.radians(P['lr'][0]))*swing(v,vk)*Q[fo];wr=wr*.3+.7*(g-Qh.apply(off))
    Q[ha]=Qh;err['maoR']=max(err.get('maoR',0),float(np.linalg.norm(X[ha]+Qh.apply(off)-g)));err['punhoR']=max(err.get('punhoR',0),np.degrees(np.arccos(np.clip(nz(Q[fo].apply(ax))@nz(Qh.apply(ax)),-1,1))))
    Q[fo]=Q[fo]*R.from_rotvec(ax*twist(Q[fo].inv()*Qh,ax)*.6);X['Cajado']=pl('Cajado',ha)-tg*P['ds'][0];Q['Cajado']=swing(vk,tg)*Qh
    if 'gi' in P:n=nz(A([0,-1,0])-tg*(-tg[1]));Q['Cajado']=R.from_rotvec(n*np.radians(P['gi']))*Q['Cajado']
    # esquerda: livre ou segurando o cajado
    ha='Hand.L';fo='Forearm.L';ax=nz(H[ha]-H[fo]);a=float(np.clip(P['aL'][0],0,1));w0=cs(P['wL']);wr=w0;off=GL-H[ha]
    for _ in range(6 if a>0 else 1):
        er=braco('L',wr,P['eL']);Ql=Q[fo]*R.from_rotvec(ax*np.radians(P['tL'][0]))*E3(P['hL'])
        if a>0:
            v=Q[fo].apply(GA0);Qg=swing(v,tg if v@tg>0 else -tg)*Q[fo];Ql=sl(Ql,Qg,a);alvo=X['Cajado']+tg*P['dL'][0]-Ql.apply(off);wr=wr*.3+.7*(w0*(1-a)+alvo*a)
    err['maoL']=max(err.get('maoL',0),er);err['punhoL']=max(err.get('punhoL',0),np.degrees(np.arccos(np.clip(nz(Q[fo].apply(ax))@nz(Ql.apply(ax)),-1,1))))
    Q[ha]=Ql;Q[fo]=Q[fo]*R.from_rotvec(ax*twist(Q[fo].inv()*Ql,ax)*.6)
    for s in'LR':S['Pad.'+s]=R.from_rotvec((Q['Shoulder.'+s].inv()*Q['UpperArm.'+s]).as_rotvec()*.72);X['Pad.'+s]=pl('Pad.'+s,'Shoulder.'+s)
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];q=1 if s=='L' else -1;f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));gp=lambda p:H[ft]*[1,1,0]+yaw.apply(p-H[ft]*[1,1,0])
        if fr[0]>0:bl=A([H[to][0],H[to][1],0.]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        else:ank=root+f+H[ft]
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(nz([.30*q,-1,0])));err['p'+s]=max(err.get('p'+s,0),er)
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf;X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else 0,0,0))
    # cabelo: vento levanta e ondula; ciclos inteiros por clipe para a emenda fechar
    vt=P['vt'][0];k=max(1,round(N/45))
    for b,(e,ph,am) in EIX.items():S[b]=R.from_rotvec(e*np.radians(am*2.0*vt+(1.6+5.*vt)*(np.sin(2*pi*k*t/N+ph)-0)))
    for s in'LR':S['Mecha.'+s]=R.from_rotvec(np.radians([(-1.5-16*vt)+(1.2+4*vt)*np.sin(2*pi*k*t/N+(1 if s=='L' else 2)),0,(1 if s=='L' else -1)*0]))*(Q['Head'].inv()*sl(Q['Head'],I,.55))
    return Q,X,S
SEC=[('Pad.L','Shoulder.L',24,.6,.03,6),('Pad.R','Shoulder.R',24,.6,.03,6),('Mecha.L','Head',13,.45,.12,16),('Mecha.R','Head',13,.45,.12,16)]
for c in CAB:SEC+=[(f'Cabelo{c}_1','Head',12,.45,.14,18),(f'Cabelo{c}_2',f'Cabelo{c}_1',10,.42,.12,20),(f'Cabelo{c}_3',f'Cabelo{c}_2',9,.40,.10,24)]
exec(open(AQ+'/clipes_mago.py').read())
exec(open(AQ+'/fx_mago.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    _q={}
    def quadro(nm,f):
        if (nm,f) not in _q:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
            _q[nm,f]=(Q,X)
        return _q[nm,f]
    # o jogo interpola entre quadros: efeito escondido espera no lugar do quadro vizinho em que aparece, para nao piscar fora do lugar
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            L=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];vis=lambda i,b:0<=i<len(L) and max(L[i][b][2])>.0011;S_=[dict(r) for r in L]
            for i in range(len(L)):
                for b in L[i]:
                    if b!='fx_shield' and not vis(i,b):
                        k=i+1 if vis(i+1,b) else i-1 if vis(i-1,b) else None
                        if k is not None:S_[i][b]=(L[k][b][0],L[k][b][1],L[i][b][2])
            _fx[clip]=S_
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();mn={};pio=(0,0)
        for f in range(CL[nm][1]+1):
            err.pop('punhoR',0);solve(CL[nm][0](f),f,CL[nm][1]);pio=max(pio,(round(float(err['punhoR'])),f));Q,X=quadro(nm,f)
            for g in('Cajado','Head','Hand.L','Toes.L','Toes.R','Foot.L','Foot.R','Shin.L','Shin.R','Hips','CabeloC_3','CabeloL1_3','CabeloR1_3'):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'punho R',pio,{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
