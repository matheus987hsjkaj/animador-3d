# Mago Negro: mago/rig.blend -> 7 clipes + efeitos. uso (de /root/w): python anim_mago.py SAIDA [sem_glb]
import sys,os
D='/root/w';AQ=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D];OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/z';SH=D+'/escudo.glb';SHY=-.09
from motor import *
sc,rg,o,H,T,PAR,BO=abre(D+'/mago/rig.blend','Mago_Negro_Rig','Mago_Negro')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
ST=co[dm=='Staff'];TIP=ST[ST[:,2].argmax()];BUT=ST[ST[:,2].argmin()];ORB=A([-.2586,-.0868,.8856]);D0=nz(ORB-H['Staff']);F0=nz(H['Hand.R']-H['Forearm.R']);AXS=nz(F0-D0*(F0@D0))
h0=nz(H['Middle1.L']-H['Hand.L']);_p=nz(T['Middle3.L']-H['Middle3.L']);n0=nz(np.cross(H['Index1.L']-H['Little1.L'],h0));n0=n0*np.sign(n0@(_p-h0*(_p@h0))) if abs(n0@_p)>1e-4 else n0
KF=nz(np.cross(h0,n0));FD0,PN0=h0,n0;print('mao esquerda em repouso: dedos',h0.round(2),'palma',n0.round(2),'cajado',D0.round(2))
def base3(a,b):a=nz(a);b=nz(b-a*(b@a));return np.stack([a,b,np.cross(a,b)],1)
def alinha(a0,b0,a,b):return R.from_matrix(base3(A(a,float),A(b,float))@base3(A(a0,float),A(b0,float)).T)
BASE=dict(hp=(0,0,-.006),hr=(0,0,4),sp=(-1,0,-1),ch=(-1,0,-2),hd=(2,0,-2),fL=(0,-.012,0),fLr=(0,0),fR=(0,.012,0),fRr=(0,0),wL=(.176,-.052,.597),wR=(-.200,-.045,.610),eL=(.6,.8,-.1),eR=(-.6,.8,-.1),
 sd=tuple(D0),fd=(.27,-.45,-.85),pn=(-.82,-.10,-.52),cL=(-4,),ci=(-6,),ct=(0,),ss=(0,),shr=(0,0),rz=(0,),fl=(0,),gl=(28,),vt=(0,))   # gl: quanto o cajado gira dentro da mao; vt: vento no pano de tras
curve=fcurva(BASE);err={}
RA={}
for s in'LR':
    v0=H['Shin.'+s]-H['Thigh.'+s];v1=H['Foot.'+s]-H['Shin.'+s];RA[s]=(np.degrees(np.arctan2(-v0[1],-v0[2])),np.degrees(np.arctan2(-v1[1],-v1[2])))
def pano(ini,L,a1,a2,a3,chao):
    """angulos (graus, para fora do corpo) de 3 trechos de pano: se a barra passaria do chao, os trechos de baixo se abrem sobre ele"""
    a=[a1,a2,a3]
    for _ in range(60):
        z=ini-sum(l*np.cos(np.radians(v)) for l,v in zip(L,a))
        if z>chao:break
        if a[2]<86:a[2]+=4
        elif a[1]<86:a[1]+=4
        else:a[0]+=2
    return a
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];fl=A([0,0,P['fl'][0]]);pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp']+fl;Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,q in(('L',1),('R',-1)):
        S['Hair.'+s]=sl(I,hw.inv()*Rc,.6)
        sh,ua,fo,tw_,ha,pd=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Twist','Hand','Pad')];w=cs(P['w'+s]);X[sh]=pl(sh,'Chest')
        sb=max(0,(Rc.inv().apply(w-X[sh]))[2]/.25+.25);Q[sh]=Rc*E3((0,-q*(P['shr'][0 if q>0 else 1]+10*np.tanh(sb)),0));X[ua]=pl(ua,sh)
        el,wr,er=ik(X[ua],w,ln(ua,fo),ln(fo,ha),Rc.apply(P['e'+s]));err['mao'+s]=max(err.get('mao'+s,0),er)
        sw=swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));Q[ua]=Q[sh]*sw;X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;fw=nz(wr-el);ax=nz(H[ha]-H[fo])
        if s=='R':Q[ha]=alinha(D0,F0,nz(P['sd']),fw)
        else:Q[ha]=alinha(FD0,PN0,P['fd'],P['pn'])
        # punho nunca quebra: a dobra freia depois de 25 graus e para em 40; o cajado escorrega na mao ate 28 graus para completar a direcao
        a0=ax if s=='R' else h0;v=Q[ha].apply(a0);bd=np.degrees(np.arccos(np.clip(v@fw,-1,1)))
        if bd>25:Q[ha]=R.from_rotvec(nz(np.cross(v,fw))*np.radians(bd-25-15*np.tanh((bd-25)/15)))*Q[ha]
        bd=np.degrees(np.arccos(np.clip(Q[ha].apply(a0)@fw,-1,1)));err['punho'+s]=max(err.get('punho'+s,0),bd);tw=twist(Q[fo].inv()*Q[ha],ax);err['giro'+s]=max(err.get('giro'+s,0),abs(np.degrees(tw)))
        au=nz(H[fo]-H[ua]);Q[ua]=Q[ua]*R.from_rotvec(au*tw*.18);Q0=Q[fo];Q[fo]=Q0*R.from_rotvec(ax*tw*.35);X[tw_]=X[fo]+Q0.apply(H[tw_]-H[fo]);Q[tw_]=Q0*R.from_rotvec(ax*tw*.75)
        X[pd]=pl(pd,sh);S[pd]=R.from_rotvec(sw.as_rotvec()*.17)
    X['Staff']=pl('Staff','Hand.R');rs=swing(nz(Q['Hand.R'].apply(D0)),nz(P['sd'])).as_rotvec();an_=np.degrees(np.linalg.norm(rs));gl=P['gl'][0];rs=rs*(gl*np.tanh(an_/gl)/an_ if an_>.01 else 1);Q['Staff']=R.from_rotvec(rs)*Q['Hand.R']*R.from_rotvec(AXS*np.radians(P['ss'][0]))
    for f in('Index','Middle','Ring','Little','Thumb'):
        c=P['ci'][0] if f=='Index' else P['cL'][0];pv='Hand.L'
        for j in(1,2,3):
            b=f'{f}{j}.L';X[b]=pl(b,pv);Q[b]=Q[pv]*(R.from_rotvec(KF*np.radians(c*(.8,1.1,.8)[j-1])) if f!='Thumb' else R.from_rotvec(h0*np.radians(-P['ct'][0]*.5)));pv=b
    ang={}
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];q=1 if s=='L' else -1;f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0);bs=root+fl+f
        if fr[0]>0:bl=A([H[to][0],H[to][1],0.]);ank=bs+gp(bl)+Qf.apply(H[ft]-bl)
        else:hl=A([H[ft][0],H[ft][1]+.02,0.]);ank=bs+gp(hl)+Qf.apply(H[ft]-hl)
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(nz([.30*q,-1,0])));err['pe'+s]=max(err.get('pe'+s,0),er)
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf;X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else max(0,fr[0]-50),0,0))
        yh=E3((0,0,P['hr'][2])).inv();v=yh.apply(kn-X[t_]);w=yh.apply(an-kn);ang[s]=(np.degrees(np.arctan2(-v[1],-v[2]))-RA[s][0],np.degrees(np.arctan2(-w[1],-w[2]))-RA[s][1])
    yh=E3((0,0,P['hr'][2]));LF=[ln('SkF1.L','SkF2.L'),ln('SkF2.L','SkF3.L'),.112]
    for k,m in(('F',1),('B',-1)):
        for s,u in(('L','R'),('R','L')):
            a=m*ang[s][0],m*ang[s][1];b=m*ang[u][0],m*ang[u][1];g=lambda i:max(a[i],.55*b[i],0.);n1=f'Sk{k}1.{s}';zi=pl(n1,'Hips')[2];a1=g(0)*1.08+2.5*(max(ang['L'][0],ang['R'][0])>8);a2=max(g(1)+2,.16*a1);a3=max(g(1)*.9,.05*a1)
            if k=='B':a1+=.55*P['vt'][0];a2+=.95*P['vt'][0];a3+=1.25*P['vt'][0]
            a1,a2,a3=pano(zi-root[2],LF,a1,a2,a3,.014);W1,W2,W3=[yh*E3((-m*v,0,0)) for v in(a1,a2,a3)];S[n1]=Q['Hips'].inv()*W1;S[f'Sk{k}2.{s}']=W1.inv()*W2;S[f'Sk{k}3.{s}']=W2.inv()*W3
    return Q,X,S
SEC=[(f'Pad.{s}','Shoulder.'+s,22,.45,.05,8) for s in'LR']+[(f'Hair.{s}','Head',15,.35,.30,13) for s in'LR']+[(f'Sk{k}{j}.{s}','Hips' if j==1 else f'Sk{k}{j-1}.{s}',(17,14,12)[j-1],(.55,.45,.40)[j-1],(.08,.16,.22)[j-1],(8,12,16)[j-1]) for k in'FB' for s in'LR' for j in(1,2,3)]
exec(open(AQ+'/clipes_mago.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    CA={}
    def quadro(nm,f):
        if (nm,f) not in CA:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
            CA[nm,f]=Q,X
        return CA[nm,f]
    exec(open(AQ+'/fx_mago.py').read())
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
    GR=sorted(set(dm))
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f)) for f in range(CL[nm][1]+1)];mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in GR:
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'abaixo do chao',{str(k):v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
    print('FIM')
