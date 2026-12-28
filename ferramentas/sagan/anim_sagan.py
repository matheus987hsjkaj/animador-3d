# Sagan: rig.blend -> 7 clipes + efeitos. uso: blender -b -P w/anim_sagan.py -- SAIDA [sem_glb]
import sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/shim'];AG=sys.argv[sys.argv.index('--')+1:];OUT=AG[0];SH=D+'/escudo.glb';SHY=-.24
import motor as m_;from motor import *
sc,rg,o,H,T,PAR,BO=abre(D+'/rig.blend','Sagan_Rig','Sagan')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
APO={};LAT={}
for s in'LR':   # as 3 garras da frente tocam a carta
    c=co[dm=='Toes.'+s];tips=[];cc=c.copy()
    for _ in range(3):
        i=cc[:,2].argmin();tips.append(cc[i]);cc=cc[np.linalg.norm(cc-cc[i],axis=1)>.035]
    tips=A(tips);nn=np.cross(tips[1]-tips[0],tips[2]-tips[0]);nn=nz(nn*np.sign(nn[2]));q=swing(nn,[0,0,1])
    if np.degrees(q.magnitude())>14:q=R.from_rotvec(q.as_rotvec()*np.radians(14)/q.magnitude())
    dz=-(H['Toes.'+s]+q.apply(co[(dm=='Toes.'+s)|(dm=='Foot.'+s)]-H['Toes.'+s]))[:,2].min()-.002;APO[s]=(q,dz);LAT[s]=nz(np.cross([0,0,1],(H['Toes.'+s]-H['Foot.'+s])*[1,1,0]));print('pe',s,tips.round(3).tolist(),'giro',round(np.degrees(q.magnitude()),1),'dz',round(dz,3))
CORPO=co[np.isin(dm,('Hips','Body','Jaw','Eye.C','Eye.L','Eye.R','Fur.B','Fur.L','Fur.R'))][::9]
def pol(v):v=A(v);return A([np.degrees(atan2(v[0],-v[1])),np.degrees(np.arcsin(v[2]/np.linalg.norm(v)))])
UA,FA=ln('UpperArm.L','Forearm.L'),ln('Forearm.L','Hand.L');w0=H['Hand.L']-H['UpperArm.L'];AZ,EL=pol(w0);LN=np.linalg.norm(w0)/(UA+FA);print('braco',UA,FA,'az el len',AZ,EL,LN)
W0=(AZ-6,EL-6,LN*.97,0,0)
# w: braco (azimute para fora, elevacao, esticado, giro do cotovelo, torcao do punho) ; c: dedos, pontas, polegar ; lp: salto ; fk: pes soltos do chao ; gd: corpo rola apoiado no chao
BASE=dict(hp=(0,0,-.014),hr=(0,0,0),bd=(0,0,0),j=(0,),e=(0,0),ec=(0,0),wL=W0,wR=W0,gL=(0,0,0),gR=(0,0,0),cL=(0,0,0),cR=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),mL=(0,),mR=(0,),lp=(0,0,0),fk=(0,),gd=(0,),rz=(0,),sh=(0,0))
curve=fcurva(BASE);err={}
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);lp=P['lp'];fk=float(np.clip(P['fk'][0],0,1));g=P['gd'][0]
    Q['Hips']=E3(P['hr']);X['Hips']=X['Root']+H['Hips']+P['hp']+lp;Q['Body']=Q['Hips']*E3(P['bd'])
    if g>0:
        z=Q['Hips'].apply(CORPO-H['Hips'])[:,2].min();X['Hips'][2]=(1-g)*X['Hips'][2]+g*(P['rz'][0]-z+P['hp'][2]+.014)
    X['Body']=pl('Body','Hips');X['Jaw']=pl('Jaw','Body');Q['Jaw']=Q['Body']*E3((P['j'][0],0,0))
    for k in'CLR':
        X['Eye.'+k]=pl('Eye.'+k,'Body');v=P['e']+(P['ec'] if k=='C' else 0);Q['Eye.'+k]=Q['Body']*E3((v[0],0,v[1]))
    for k in('Fur.B','Fur.L','Fur.R'):S[k]=I
    for i,s in enumerate('LR'):
        m=1 if s=='L' else -1;ua,fo,ha=[k+'.'+s for k in('UpperArm','Forearm','Hand')];az,el,le,sv,tw=P['w'+s];az,el=np.radians(az),np.radians(el)
        X[ua]=pl(ua,'Body')+Q['Body'].apply(A([0,0,P['sh'][i]]));u=A([m*np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]);r0=H[fo]-H[ua];wr=H[ha]-H[ua];u0=nz(wr);p0=r0-u0*(r0@u0)
        pole=(R.from_rotvec(u*np.radians(sv)*m)*swing(u0,u)).apply(p0);e,wp,_=ik(np.zeros(3),u*le*(UA+FA),UA,FA,pole);qb=Q['Body']
        q1=swing(r0,e);Q[ua]=qb*q1;X[fo]=X[ua]+qb.apply(e);f0=H[ha]-H[fo];q2=swing(q1.apply(f0),wp-e)*q1;ax=nz(wp-e);T1=np.radians(tw)*m;Q[fo]=qb*R.from_rotvec(ax*T1*.35)*q2;X[ha]=X[ua]+qb.apply(wp)
        G=P['g'+s];Q[ha]=qb*R.from_rotvec(ax*T1)*q2*E3((G[0],G[1]*m,G[2]*m));c=P['c'+s]
        for k,p,a in(('Fingers','Hand',E3((c[0],0,0))),('Tips','Fingers',E3((c[1],0,0))),('Thumb','Hand',R.from_rotvec(A([.35,-.94*m,0])*np.radians(c[2])))):X[k+'.'+s]=pl(k+'.'+s,p+'.'+s);Q[k+'.'+s]=Q[p+'.'+s]*a
        th,sn,ft,to=[k+'.'+s for k in('Thigh','Shin','Foot','Toes')];X[th]=pl(th,'Hips');yaw=E3((0,0,P[f'f{s}r'][1]*m));qa,dz=APO[s];of=P['f'+s]*[m,1,1]
        bw=X['Root']+H[to]+[0,0,dz]+of+lp*[1,1,1];qw=yaw*R.from_rotvec(LAT[s]*np.radians(P[f'f{s}r'][0]))*qa
        bh=X['Hips']+Q['Hips'].apply(H[to]-H['Hips']+of);ball=bw+(bh-bw)*fk;Q[to]=sl(qw,Q['Hips']*yaw*R.from_rotvec(LAT[s]*np.radians(P[f'f{s}r'][0])),fk) if fk>0 else qw;X[to]=ball
        Q[ft]=sl(qw,Q[to],fk)*R.from_rotvec(LAT[s]*np.radians(P['m'+s][0]));an=ball+Q[ft].apply(H[ft]-H[to])
        a_,b_=ln(th,sn),ln(sn,ft);u0=nz(H[ft]-H[th]);r0=H[sn]-H[th];u=nz(an-X[th]);pole=(swing(Q['Hips'].apply(u0),u)*Q['Hips']).apply(r0-u0*(r0@u0));kn,an2,er=ik(X[th],an,a_,b_,pole);err[s]=max(err.get(s,0),abs(er))
        Q[th]=Q['Hips']*swing(H[sn]-H[th],Q['Hips'].inv().apply(kn-X[th]));X[sn]=kn;Q[sn]=Q[th]*swing(H[ft]-H[sn],Q[th].inv().apply(an2-kn));X[ft]=an2
        if er>1e-4:X[to]=an2+Q[ft].apply(H[to]-H[ft])
    return Q,X,S
SEC=[('Fur.B','Body',13,.30,.30,13),('Fur.L','Body',14,.30,.30,11),('Fur.R','Body',14,.30,.30,11)]
exec(open(D+'/clipes_sagan.py').read());exec(open(D+'/fx_sagan.py').read())
if __name__=='__main__':
    SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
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
    for f in(HITQ-1,HITQ,HITQ+1,HITQ+3):
        Q,X=quadro('Attack',f);print('perna fora/mao',f,(X['Fingers.R']+Q['Fingers.R'].apply(A([0,0,-.03]))).round(3),'ombro',X['UpperArm.R'].round(3))
    GR=sorted(set(dm))
    for nm in ORDER:
        err.clear();[solve(CL[nm][0](f)) for f in range(CL[nm][1]+1)];mn={}
        for f in range(CL[nm][1]+1):
            Q,X=quadro(nm,f)
            for g in GR:
                k=(X[g]+Q[g].apply(co[dm==g][::3]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],'perna fora do alcance',{k:round(float(v),4) for k,v in err.items()},'abaixo do chao',{k:v for k,v in mn.items() if v[0]<-.004})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(AG)<2:exporta(OUT)
    print('FIM')
