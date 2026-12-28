# Inseto Devorador de Homens: rig.blend -> 7 clipes + efeitos. uso (de /root/w): python anim_inseto.py SAIDA [sem_glb]
import sys,os
D='/root/w';AQ=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D];OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/z';SH=D+'/escudo.glb';SHY=-.18
from motor import *
sc,rg,o,H,T,PAR,BO=abre(D+'/rig.blend','Inseto_Rig','Inseto')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
APO={};LAT={}
for s in'LR':   # as garras da frente tocam a carta
    c=co[dm=='Toes.'+s];tips=[];cc=c.copy()
    for _ in range(3):i=cc[:,2].argmin();tips.append(cc[i]);cc=cc[np.linalg.norm(cc-cc[i],axis=1)>.030]
    tips=A(tips);nn=np.cross(tips[1]-tips[0],tips[2]-tips[0]);nn=nz(nn*np.sign(nn[2]));q=swing(nn,[0,0,1]);g=np.degrees(q.magnitude())
    if g>12:q=R.from_rotvec(q.as_rotvec()*12/g)
    dz=-(H['Toes.'+s]+q.apply(co[(dm=='Toes.'+s)|(dm=='Foot.'+s)]-H['Toes.'+s]))[:,2].min()-.002;APO[s]=(q,dz);LAT[s]=nz(np.cross([0,0,1],(H['Toes.'+s]-H['Foot.'+s])*[1,1,0]))
CORPO=co[np.isin(dm,('Hips','Chest','Spine','Head','Flap.B'))][::7];HB0=-.012
TIP={'R':A([-.348,-.160,.190]),'L':A([.350,-.014,.330])};MID={'R':A([-.330,-.062,.360]),'L':A([.372,-.006,.400])}
UA={s:ln('UpperArm.'+s,'Forearm.'+s) for s in'LR'};FA={s:ln('Forearm.'+s,'Hand.'+s) for s in'LR'}
def cot(s,w):   # braco no espaco do peito: cotovelo e punho a partir do ombro
    m=1 if s=='L' else -1;ua,fo,ha=[k+'.'+s for k in('UpperArm','Forearm','Hand')];az,el=np.radians(w[0]),np.radians(w[1])
    u=A([m*np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]);r0=H[fo]-H[ua];u0=nz(H[ha]-H[ua]);p0=r0-u0*(r0@u0)
    pole=(R.from_rotvec(u*np.radians(w[3])*m)*swing(u0,u)).apply(p0);return ik(np.zeros(3),u*w[2]*(UA[s]+FA[s]),UA[s],FA[s],pole)
def B(s,p,d,tw=0):
    """braco por alvo: punho p (x para fora) e direcao do antebraco d, no espaco do peito em repouso"""
    m=1 if s=='L' else -1;v=A(p,float)*[m,1,1]-H['UpperArm.'+s];L=np.linalg.norm(v);d=nz(d)*[m,1,1];w=[np.degrees(atan2(v[0]*m,-v[1])),np.degrees(np.arcsin(v[2]/L)),min(.985,max(.35,L/(UA[s]+FA[s])))]
    def f(sv):e,q,_=cot(s,(*w,sv));k=e*[m,1,1];return nz(q-e)@d-.25*max(0,k[2]-.05)/.1-.3*max(0,-.02-k[0])/.1
    sv=max(range(-120,151,5),key=f);return (*w,sv,tw)
def rest(s):v=H['Hand.'+s]-H['UpperArm.'+s];m=1 if s=='L' else -1;L=np.linalg.norm(v);return (np.degrees(atan2(v[0]*m,-v[1])),np.degrees(np.arcsin(v[2]/L)),L/(UA[s]+FA[s]),0,0)
WL,WR=rest('L'),rest('R')
BASE=dict(hp=(0,0,HB0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),j=(-9,),wL=WL,wR=WR,gL=(0,0,0),gR=(0,0,0),cL=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),mL=(0,),mR=(0,),lp=(0,0,0),fk=(0,),gd=(0,),rz=(0,))
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);lp=P['lp'];fk=float(np.clip(P['fk'][0],0,1));g=float(np.clip(P['gd'][0],0,1))
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp']+lp
    if g>0:z=Q['Hips'].apply(CORPO-H['Hips'])[:,2].min();X['Hips'][2]=(1-g)*X['Hips'][2]+g*(P['rz'][0]-z+P['hp'][2]-HB0)
    for b,p,k in(('Spine','Hips','sp'),('Chest','Spine','ch'),('Head','Chest','hd')):X[b]=pl(b,p);Q[b]=Q[p]*E3(P[k])
    X['Jaw']=pl('Jaw','Head');Q['Jaw']=Q['Head']*E3((P['j'][0],0,0));S['Flap.B']=S['Flap.L']=S['Flap.R']=I
    for s in'LR':
        m=1 if s=='L' else -1;ua,fo,ha=[k+'.'+s for k in('UpperArm','Forearm','Hand')];qb=Q['Chest'];e,wp,_=cot(s,P['w'+s]);X[ua]=pl(ua,'Chest')
        lift=np.degrees(np.arcsin(np.clip(e[2]/UA[s],-1,1)))+22;lift=42*np.tanh(max(0,lift)**2/(max(0,lift)+12)*.62/42);S['Collar.'+s]=R.from_rotvec([0,-m*np.radians(lift),0])   # a gola abre quando o braco sobe
        r0=H[fo]-H[ua];q1=swing(r0,e);Q[ua]=qb*q1;X[fo]=X[ua]+qb.apply(e);f0=H[ha]-H[fo];q2=swing(q1.apply(f0),wp-e)*q1;ax=nz(wp-e);T1=np.radians(P['w'+s][4])*m
        Q[fo]=qb*R.from_rotvec(ax*T1*.5)*q2;X[ha]=X[ua]+qb.apply(wp);G=P['g'+s];Q[ha]=qb*R.from_rotvec(ax*T1)*q2*E3((G[0],G[1]*m,G[2]*m))
        if s=='L':
            c=P['cL'];gy=lambda a:R.from_rotvec([0,np.radians(a),0])
            for k,p,a in(('Fingers','Hand',gy(c[0])),('Tips','Fingers',gy(c[1])),('Thumb','Hand',gy(-c[2]))):X[k+'.L']=pl(k+'.L',p+'.L');Q[k+'.L']=Q[p+'.L']*a
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'f{s}r'][1]*m));qa,dz=APO[s];of=P['f'+s]*[m,1,1]
        bw=X['Root']+H[to]+[0,0,dz]+of+lp*[1,1,1];tp=R.from_rotvec(LAT[s]*np.radians(P[f'f{s}r'][0]));qw=yaw*tp*qa
        bh=X['Hips']+Q['Hips'].apply(H[to]-H['Hips']+of);ball=bw+(bh-bw)*fk;Q[to]=sl(qw,Q['Hips']*yaw*tp,fk) if fk>0 else qw;X[to]=ball
        Q[ft]=Q[to]*R.from_rotvec(LAT[s]*np.radians(P['m'+s][0]));an=ball+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(Q['Hips'].apply(u0),u)*Q['Hips']).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if abs(er)>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    return Q,X,S
SEC=[('Flap.B','Chest',13,.32,.35,16),('Flap.L','Chest',14,.32,.35,14),('Flap.R','Chest',14,.32,.35,14),('Collar.L','Chest',26,.5,.16,7),('Collar.R','Chest',26,.5,.16,7)]
exec(open(AQ+'/clipes_inseto.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
    exec(open(AQ+'/fx_inseto.py').read())
    CA={}
    def quadro(nm,f):
        if (nm,f) not in CA:
            Q,X,S=solve(CL[nm][0](f),f,CL[nm][1])
            for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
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
    for f in(HIT-1,HIT,HIT+2,BITE,BITE+2):
        Q,X=quadro('Attack',f);print('ponta da lamina/dedos',f,*[(X[b]+Q[b].apply(TIP[s]-H[b])).round(3) for b,s in(('Hand.R','R'),('Tips.L','L'))])
    GR=sorted(set(dm))
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f)) for f in range(CL[nm][1]+1)];mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in GR:
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'abaixo do chao',{str(k):v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
    print('FIM')
