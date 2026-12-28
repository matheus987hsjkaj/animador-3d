# Magician of Faith: rig.blend -> 7 clipes + efeitos. uso: python anim_fe.py SAIDA [sem_glb]
import sys;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.05;NM='Magician_of_Faith'
sc,rg,o,H,T,PAR,BO=abre('/root/w/fe/rig.blend',NM+'_Rig',NM)
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
CJ=co[dm=='Staff'];D0=nz(T['Staff']-H['Staff']);TIP0=CJ[CJ[:,2].argmin()]*[1,1,0]+[0,0,.004];LUA=CJ[CJ[:,2]>.80];LUA=(LUA.max(0)+LUA.min(0))/2;print('cajado ponta',TIP0,'lua',LUA)
NS=8;SA=[f'Skirt{i}a' for i in range(NS)];SB=[f'Skirt{i}b' for i in range(NS)];RAD=[A([np.sin(2*pi*i/NS),-np.cos(2*pi*i/NS),0]) for i in range(NS)]
# hp/hr quadril, sp/ch tronco, hd cabeca no mundo, f* pes; wL/wR punhos no espaco do peito; ld direcao do cajado (lua) no mundo, lr giro nele, tp=1 ponta apoiada na carta; tR/gR torcao e dobra da mao direita; sk=1 saia presa ao quadril
BASE=dict(hp=(0,0,-.010),hr=(0,0,0),sp=(1,0,0),ch=(0,0,0),hd=(1,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),wL=tuple(H['Hand.L']+[0,-.002,.012]),ld=tuple(D0),lr=(0,),tp=(1,),eL=(.55,.85,-.35),
 wR=tuple(H['Hand.R']+[-.008,-.012,.010]),eR=(-.65,.75,-.1),tR=(0,),gR=(0,0,0),shr=(0,0),rz=(0,),sk=(0,),rb=(0,0))
FD0=nz(H['Hand.L']-H['Forearm.L']);LPT=float((H['Staff']-TIP0)@D0);ANG0=np.arccos(FD0@D0)
def quadro3(t,f):a=nz(f-t*(f@t));return np.stack([t,a,cruz3(t,a)],1)
QD0=quadro3(D0,FD0)
curve=fcurva(BASE);err={};KC={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for i,s in enumerate('LR'):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][i]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);el,wr,er=ik(X[ua],cs(P['w'+s]),ln(ua,fo),ln(fo,ha),Rc.apply(P['e'+s]));err['mao'+s]=max(err.get('mao'+s,0),er)
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo])
        if s=='L':
            tg=nz(P['ld']);fd=nz(wr-el);tp=float(np.clip(P['tp'][0],0,1));q0=Q[fo]
            for _ in range(4):
                Q[ha]=R.from_rotvec(tg*np.radians(P['lr'][0]))*R.from_matrix(quadro3(tg,fd)@QD0.T)   # o punho so dobra no plano do cajado
                g=wr+Q[ha].apply(H['Staff']-H[ha]);tz=(g[2]-root[2]-.006)/LPT
                if tg[2]>tz>0 and tp<1:hz=nz(tg*[1,1,0]);tg=hz*np.sqrt(1-tz*tz)+A([0,0,tz])   # a ponta nao entra na carta
                if tp>0:tg=nz((1-tp)*nz(P['ld'])+tp*nz(g-(root+TIP0+P['fL']*0)))
            rel=q0.inv()*Q[ha];dv=np.degrees(np.arccos(np.clip(fd@tg,-1,1))-ANG0);err['dobraL']=max(err.get('dobraL',(0,0)),(round(abs(float(dv))),t));tw=twist(rel,ax);err['giroL']=max(err.get('giroL',(0,0)),(round(abs(float(np.degrees(tw)))),t));tw*=.6;Q[fo]=q0*R.from_rotvec(ax*tw)
        else:
            tw=np.radians(P['tR'][0]);Q[ua]=Q[ua]*R.from_rotvec(nz(H[fo]-H[ua])*tw*.25);Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.6);Q[ha]=Q[fo]*R.from_rotvec(ax*tw*.4)*E3(P['gR'])
    X['Staff']=pl('Staff','Hand.L');Q['Staff']=Q['Hand.L']
    for s in'LR':
        t_,sn,ft=[k+'.'+s for k in('Thigh','Shin','Foot')];q=1 if s=='L' else -1;f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));bl=A([T[ft][0],T[ft][1],0.]) if fr[0]>0 else H[ft]*[1,1,0]
        ank=root+f+H[ft]*[1,1,0]+yaw.apply(bl-H[ft]*[1,1,0])+Qf.apply(H[ft]-bl)
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(nz([.25*q,-1,0])));err['pe'+s]=max(err.get('pe'+s,0),abs(er));Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=ank;Q[ft]=Qf
    # saia: a barra pende do quadril, nao entra na carta e acompanha os pes; se o quadril desce, abre em roda
    yw=E3((0,0,P['hr'][2]*.7));sk=float(np.clip(P['sk'][0],0,1));Qh=Q['Hips']
    for i,(a,b) in enumerate(zip(SA,SB)):
        h=pl(a,'Hips');r=T[b]-H[a];u=yw.apply(RAD[i]);z0=root[2]+T[b][2];desce=max(0,z0+ -(h+r)[2]);z0-=min(.040,desce*.4);g=h+yw.apply(r*[1,1,0])+A([0,0,r[2]]);g[2]=max(g[2],z0);g=g+u*desce*.72
        for s in'LR':
            f=P['f'+s]*[1,1,0];d=np.linalg.norm(f)
            if d>1e-5:g=g+f*(.30+.35*max(0,float(nz(f)@u)))*(1 if (H['Foot.'+s][0]*RAD[i][0])>-.02 else .35)
        la,lb=np.linalg.norm(H[b]-H[a]),np.linalg.norm(T[b]-H[b]);Lt=np.linalg.norm(g-h);kc=float(np.clip((Lt+.35*max(0,la+lb-Lt)-lb)/la,.25,1)) if sk<1 else 1.;KC[b]=kc+(1-kc)*sk   # pano que sobra se junta em vez de armar
        md,en,_=ik(h,g,la*kc,lb,u+A([0,0,.10]));qa=swing(Qh.apply(H[b]-H[a]),md-h)*Qh;qb=swing(qa.apply(T[b]-H[b]),en-md)*qa
        S[a]=sl(I,Qh.inv()*qa,1-sk);S[b]=sl(I,qa.inv()*qb,1-sk)
    # rabo de cavalo pende para baixo
    yh=E3((0,0,P['hd'][2]));al=sl(Q['Head'],yh,.55);S['Hair1']=Q['Head'].inv()*sl(Q['Head'],al,.6);S['Hair2']=sl(I,Q['Head'].inv()*al,.5);rb=E3((P['rb'][1]/2,P['rb'][0]/2,0));S['Hair1']=S['Hair1']*rb;S['Hair2']=S['Hair2']*rb;S['Hair3']=S['Hair2']   # rb afasta o rabo de cavalo do braco
    return Q,X,S
SEC=[('Hair1','Head',13,.40,.16,16),('Hair2','Hair1',11,.36,.24,24),('Hair3','Hair2',10,.34,.30,28)]+[(a,'Hips',15,.55,.07,8) for a in SA]+[(b,a,12,.45,.10,12) for a,b in zip(SA,SB)]
exec(open('/root/w/clipes_fe.py').read())
exec(open('/root/w/fx_fe.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    CA={}
    def quadro(nm,f):
        if (nm,f) not in CA:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1]);kc=dict(KC)
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p])*kc.get(b,1.);Q[b]=Q[p]*SEC_F[nm][f][b]
            CA[nm,f]=Q,X
        return CA[nm,f]
    # efeito escondido espera no lugar do quadro visivel mais proximo: nao pisca fora do lugar a 60 quadros por segundo
    fx_cru=fx;_fx={}
    def fx(clip,f,Q,X):
        if clip not in _fx:
            L=[fx_cru(clip,i,*quadro(clip,i)) for i in range(CL[clip][1]+1)];S_=[dict(r) for r in L]
            for b in L[0]:
                if b=='fx_shield':continue
                v=[i for i in range(len(L)) if max(L[i][b][2])>.0011]
                if v:
                    for i in range(len(L)):
                        if i not in v:k=min(v,key=lambda j:abs(j-i));S_[i][b]=(L[k][b][0],L[k][b][1],L[i][b][2])
            _fx[clip]=S_
        return _fx[clip][f]
    for nm in ORDER:
        err.clear();mn={}
        for f in range(CL[nm][1]+1):
            solve(CL[nm][0](f),f);Q,X=quadro(nm,f)
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:v if isinstance(v,tuple) else round(float(v),3) for k,v in err.items()},'abaixo do chao',{k:v for k,v in mn.items() if v[0]<-.006})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
    print('FIM')
