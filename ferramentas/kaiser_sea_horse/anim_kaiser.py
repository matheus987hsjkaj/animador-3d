# Kaiser Sea Horse: rig.blend -> 7 clipes + efeitos. uso: python anim_kaiser.py SAIDA [sem_glb]
import sys;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.03
sc,rg,o,H,T,PAR,BO=abre('kaiser/rig.blend','Kaiser_Sea_Horse_Rig','Kaiser_Sea_Horse')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
LP=co[dm=='Lance'];TIP=LP[LP[:,2].argmin()];TOPO=LP[LP[:,2].argmax()];D0=nz(TIP-TOPO);BN0=A([-1.,0,0]);print('lanca',TIP,TOPO)
BASE=dict(hp=(0,.0,-.02),hr=(2,0,6),sp=(2,0,-2),ch=(1,0,-2),hd=(0,0,0),fL=(.0,-.035,0),fLr=(0,2),fR=(-.005,.045,0),fRr=(0,-6),wL=(.271,-.078,.503),ld=(-.024,-.637,-.77),lr=(0,),eL=(.75,.7,-.2),
 wR=(-.233,-.097,.518),bn=(-.94,-.34,.0),eR=(-.7,.75,-.2),gR=(0,0,0),shr=(0,0),rz=(0,),am=(0,))
import os
DV=json.load(open('/root/w/desvio_kaiser.json')) if os.path.exists('/root/w/desvio_kaiser.json') else {}
def soma(P,nm):  # desvio constante dos loops entra na propria pose
    d=DV.pop(nm,None);return {k:(tuple(np.atleast_1d(A(v,float))+A(d['v'][k][0])) if d and k in d['v'] else v) for k,v in P.items()}
BASE=soma(BASE,'Idle');curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=pl('Neck','Chest');Q['Head']=hw;X['Head']=pl('Head','Neck');Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err['mao'+s]=max(err.get('mao'+s,0),er)
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo])
        if s=='L':
            tg=nz(P['ld']);Q[ha]=R.from_rotvec(tg*np.radians(P['lr'][0]))*swing(Q[fo].apply(D0),tg)*Q[fo];err['punhoL']=max(err.get('punhoL',0),np.degrees(np.arccos(np.clip(nz(wr-el)@tg,-1,1))));tw=twist(Q[fo].inv()*Q[ha],ax)*.6
        else:
            n=Q[fo].inv().apply(nz(P['bn']));n=n-ax*(n@ax);n0=BN0-ax*(BN0@ax);n,n0=nz(n),nz(n0);tw=np.arctan2(np.cross(n0,n)@ax,n0@n);err['giroR']=max(err.get('giroR',0),abs(np.degrees(tw)))
            au=nz(H[fo]-H[ua]);Q[ua]=Q[ua]*R.from_rotvec(au*tw*.35)
        Q[fo]=Q[fo]*R.from_rotvec(ax*tw)
        if s=='R':Q[ha]=Q[fo]*E3(P['gR'])
        X['Pad.'+s]=pl('Pad.'+s,sh);v=(Q[sh].inv()*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]))).as_rotvec() if 0 else swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua])).as_rotvec();S['Pad.'+s]=R.from_rotvec(v*PADF)
    X['Lance']=pl('Lance','Hand.L');Q['Lance']=Q['Hand.L'];X['Buckler']=pl('Buckler','Forearm.R');Q['Buckler']=Q['Forearm.R'];th={}
    for s in'LR':
        t_,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];q=1 if s=='L' else -1;f,fr=P['f'+s],P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));Qf=yaw*E3((fr[0],0,0));gp=lambda p:H[ft]*[1,1,0]+yaw.apply(p-H[ft]*[1,1,0])
        if fr[0]>0:bl=A([H[to][0],H[to][1],0.]);ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        else:ank=root+f+H[ft]
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),yaw.apply(nz([.28*q,-1,0])));err['p'+s]=max(err.get('p'+s,0),er)
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(an-kn));X[ft]=an;Q[ft]=Qf;X[to]=pl(to,ft);Q[to]=yaw*E3((min(fr[0],0) if fr[0]<=0 else max(0,fr[0]-50),0,0))
        v=Q['Hips'].inv().apply(kn-X[t_]);v0=H[sn]-H[t_];th[s]=(np.degrees(np.arctan2(-v[1],-v[2])-np.arctan2(-v0[1],-v0[2])),np.degrees(np.arctan2(v[0]*q,-v[2])-np.arctan2(v0[0]*q,-v0[2])))
    pit=P['hr'][0]
    for s in'LR':
        q=1 if s=='L' else -1;fw,ab=max(th[s][0],0),max(th[s][1],0);S['Skirt.'+s]=E3((-SK[0]*fw-SK[1]*min(th[s][0],0),-q*(SK[2]*ab+SK[3]*fw),q*SK[4]*fw))
    S['SkirtF']=E3((min(0,-SK[5]*max(th['L'][0],th['R'][0],0)*(1-np.clip((pit-30)/30,0,1))+3),0,0));S['SkirtB']=E3((max(0,-.8*min(th['L'][0],th['R'][0],0)-3)+max(0,-.5*pit)-.35*max(pit,0),0,0));LIM.update(th)
    return Q,X,S
LIM={};PADF=.2;SK=[.58,.364,.845,.305,.06,1.]
SEC=[('Pad.L','Shoulder.L',20,.45,.05,10),('Pad.R','Shoulder.R',20,.45,.05,10),('Skirt.L','Hips',18,.5,.10,9),('Skirt.R','Hips',18,.5,.10,9),('SkirtF','Hips',18,.5,.10,8),('SkirtB','Hips',12,.42,.30,26)]
exec(open('/root/w/clipes_kaiser.py').read())
CL=desvia(CL,DV)
exec(open('/root/w/fx_kaiser.py').read())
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
            for g in('Lance','Buckler','Head','Hand.R','Hand.L','Toes.L','Toes.R','Foot.L','Foot.R','Shin.L','Shin.R','Hips','SkirtB','Chest','Pad.L','Pad.R'):
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(float(v),3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
