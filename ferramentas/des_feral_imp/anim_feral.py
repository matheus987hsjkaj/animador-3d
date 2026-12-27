# Des Feral Imp: rig.blend -> 7 clipes + efeitos. uso: python anim_feral.py SAIDA [sem_glb]
import sys;sys.path.insert(0,'/root/w')
import motor as m_;from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.05
sc,rg,o,H,T,PAR,BO=abre('feral/rig.blend','Des_Feral_Imp_Rig','Des_Feral_Imp')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
# apoio dos pes: as 3 garras de cada pe tocam a carta
APO={};LAT={}
for s in'LR':
    c=co[dm=='Toes.'+s];ang=np.arctan2(*(c-H['Toes.'+s])[:,:2].T[::-1]);tips=[];cc=c.copy()
    for _ in range(3):
        i=cc[:,2].argmin();tips.append(cc[i]);cc=cc[np.linalg.norm(cc-cc[i],axis=1)>.05]
    tips=A(tips);nn=np.cross(tips[1]-tips[0],tips[2]-tips[0]);nn=nz(nn*np.sign(nn[2]));q=swing(nn,[0,0,1]);dz=-(H['Toes.'+s]+q.apply(c-H['Toes.'+s]))[:,2].min();APO[s]=(q,dz);d=(H['Toes.'+s]-H['Foot.'+s])*[1,1,0];LAT[s]=nz(np.cross([0,0,1],d));print('pe',s,tips.round(3).tolist(),'giro',round(np.degrees(q.magnitude()),1),'dz',round(dz,3))
HN=co[(dm=='Head')&(co[:,2]>.93)];TIP=HN[HN[:,2].argmax()];HBASE=A([-.033,-.25,.77]);print('ponta do chifre',TIP)
BASE=dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(-2,0,0),n=(-4,0,2),h=(-9,0,6),j=(3,),aL=(0,0,0),aR=(0,0,0),eL=(0,0,0),eR=(0,0,0),gL=(0,0,0),gR=(0,0,0),cR=(0,),sh=(0,0),
 fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),mL=(0,),mR=(0,),ea=(0,0),tl=(0,0),tc=(0,0),tw=(0,)*16,rz=(0,))
import os
DV=json.load(open('/root/w/desvio_feral.json')) if os.path.exists('/root/w/desvio_feral.json') else {}
def soma(P,nm):  # desvio constante dos loops entra na propria pose
    d=DV.pop(nm,None);return {k:(tuple(np.atleast_1d(A(v,float))+A(d['v'][k][0])) if d and k in d['v'] else v) for k,v in P.items()}
BASE=soma(BASE,'Idle');curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=pl('Chest','Spine')
    qh=E3(P['h']);X['Neck1']=pl('Neck1','Chest');Q['Neck1']=sl(Q['Chest'],qh,.28)*E3(P['n']*.6);X['Neck2']=pl('Neck2','Neck1');Q['Neck2']=sl(Q['Chest'],qh,.62)*E3(P['n']*.8);X['Head']=pl('Head','Neck2');Q['Head']=qh
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=qh*E3((P['j'][0],0,0))
    for i,s in enumerate('LR'):
        q=1 if s=='L' else -1;S['Ear.'+s]=E3((P['ea'][0],P['ea'][1]*q,0))
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];X[sh]=pl(sh,'Chest');Q[sh]=Q['Chest']*E3((0,-P['sh'][i]*q,0));X[ua]=pl(ua,sh);Q[ua]=Q[sh]*E3(P['a'+s]);X[fo]=pl(fo,ua);Q[fo]=Q[ua]*E3(P['e'+s]);X[ha]=pl(ha,fo);Q[ha]=Q[fo]*E3(P['g'+s])
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'f{s}r'][1]));qa,dz=APO[s]
        ball=X['Root']+H[to]+[0,0,dz]+P['f'+s];Q[to]=yaw*R.from_rotvec(LAT[s]*np.radians(P[f'f{s}r'][0]))*qa;X[to]=ball
        mm=P['m'+s][0]+max(-(P['hp'][2]),-.03)*130;Q[ft]=yaw*R.from_rotvec(LAT[s]*np.radians(mm+P[f'f{s}r'][0]*.7));an=ball+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(u0,u)*sl(I,Q['Hips'],.5)*yaw).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    X['Fingers.R']=pl('Fingers.R','Hand.R');Q['Fingers.R']=Q['Hand.R']*E3((P['cR'][0],0,0))
    tb=sl(I,Q['Hips'].inv(),.55)
    for i in range(8):
        w=P['tw'][2*i:2*i+2];e=E3((P['tl'][0]*(1.3 if i==0 else .35)+P['tc'][0]*(i>2)+w[0],0,P['tl'][1]*(1.2 if i==0 else .4)+P['tc'][1]*(i>2)+w[1]));S[f'Tail{i+1}']=tb*e if i==0 else e
    return Q,X,S
SEC=[('Ear.L','Head',15,.32,.55,30),('Ear.R','Head',15,.32,.55,30)]+[(f'Tail{i+1}','Hips' if i==0 else f'Tail{i}',11-.45*i,.42,.16,26) for i in range(8)]
exec(open('/root/w/clipes_feral.py').read())
CL=desvia(CL,DV)
exec(open('/root/w/fx_feral.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    def quadro(nm,f):
        Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
        for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
        return Q,X
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f)) for f in range(CL[nm][1]+1)];mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in('Jaw','Forearm.L','Forearm.R','Chest','Head','Fingers.R','Hand.L','Tail6','Tail8','Hips','Shin.L','Shin.R'):
                k=(X[g]+Q[g].apply(co[dm==g][::4]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<.03})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
