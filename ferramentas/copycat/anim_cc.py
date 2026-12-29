# Copycat: rig.blend -> 7 clipes + efeitos. uso: python anim_cc.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.115
sc,rg,o,H,T,PAR,BO=abre('cc/rig.blend','Copycat_Rig','Copycat')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
VID=A([0,-.121,.735]);ME=co[dm=='Mirror'][::3];CAB=co[np.isin(dm,['Head','Band.R','Band.L','BandT.R'])&(co[:,1]<.02)][::3]   # centro do vidro
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
EL0,ER0=polo('UpperArm.L','Forearm.L','Hand.L'),polo('UpperArm.R','Forearm.R','Hand.R')
WL0,WR0=tuple(H['Hand.L']),tuple(H['Hand.R']);EIXO=A([0,H['Hips'][1],0])
FP={s:co[dm=='Foot.'+s][::2]-H['Foot.'+s] for s in 'LR'};DS={s:nz((T['Foot.'+s]-H['Foot.'+s])*[1,1,0]) for s in 'LR'}
HINGE={s:cruz3(H['Forearm.'+s]-H['UpperArm.'+s],H['Hand.'+s]-H['Forearm.'+s]) for s in 'LR'};PMAX=34.;GMAX=75.
DEDOS=('Index','Middle','Ring','Little');NP=nz(A([.30,-.93,.12]));CXD={}
for k in DEDOS+('Thumb',):
    d=T[k+'2.L']-H[k+'1.L'];d=nz(d-NP*(d@NP));CXD[k]=nz(cruz3(d,NP))
CTH=np.radians([-96,-50,0,50,96]);CU=[A([np.sin(a),np.cos(a),0]) for a in CTH]
# hp quadril; hr/ch corpo; hd cabeca; f* pes, f*r (calcanhar sobe, gira, ponta sobe); lf 1 = pes presos ao corpo (queda); ho pulo (corpo e pes juntos)
# wL/wR pulsos no espaco do peito; aw espelho e bw palma esquerda, giros no mundo; e* cotovelos; dd dedos fecham; ds abrem em leque; po polegar; wd onda dos dedos; ab capa abre
BASE=dict(hp=(0,0,0),hr=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0,0),fR=(0,0,0),fRr=(0,0,0),lf=(0,),ho=(0,),wL=WL0,eL=EL0,bw=(0,0,0),wR=WR0,eR=ER0,aw=(0,0,0),dd=(0,),ds=(0,),po=(0,),wd=(0,0),shr=(0,0),rz=(0,),gy=(0,),ab=(0,),wv=(1,),cg=(1,))
BASE.update(hp=(.004,.004,-.012),hr=(2,1.5,0),ch=(2,-2,0),hd=(3,-3,0),wR=tuple(A(WR0)+A([-.006,-.030,-.006])),aw=(0,-4,0),wL=tuple(A(WL0)+A([.012,.010,.004])),dd=(6,))
DV=json.load(open('/root/w/desvio_cc.json')) if os.path.exists('/root/w/desvio_cc.json') else {}
curve=fcurva(BASE);err={};EXC={}   # EXC: a capa sai da frente do cotovelo na hora, sem o atraso da mola
def nota(k,v):err[k]=max(err.get(k,-9),float(v))
mole=lambda v,m:m*np.tanh(v/m)
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);ch=A(P['ch'],float);hd=A(P['hd'],float);lf=P['lf'][0];ho=A([0,0,P['ho'][0]])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp']+ho;Q['Spine']=Q['Hips']*E3(ch*.5);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(ch*.5);X['Chest']=pl('Chest','Spine')
    X['Head']=pl('Head','Chest');Q['Head']=Q['Chest']*E3(hd);Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest']);dE={}
    def braco(s,w,e,g,mais=0.):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);el,wr,er=ik(X[ua],cs(P[w])+mais,ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));nota('mao'+s,er)
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo]);dE[s]=Rc.inv().apply(el-X['Chest'])-(H[fo]-H['Chest'])
        # cotovelo e dobradica: o antebraco gira ate dobrar no plano do braco; depois a mao so gira GMAX e o punho so dobra PMAX
        du,df=nz(el-X[ua]),nz(wr-el);hx=cruz3(du,df);sb=float(np.linalg.norm(hx));k=np.clip((sb-.06)/.24,0,1);k=k*k*(3-2*k);h0=nz(HINGE[s]-ax*(HINGE[s]@ax));p_=Q[fo].apply(h0);nota('dobra'+s,np.degrees(np.arccos(np.clip(du@df,-1,1))))
        hv=nz(hx) if k>1e-6 else p_;q_=nz(hv*k+p_*(1-k));q_=nz(q_-df*(q_@df));Q[fo]=R.from_rotvec(df*atan2(float(cruz3(p_,q_)@df),float(p_@q_)))*Q[fo]
        QD=E3(P[g]);rel=QD*Q[fo].inv();qt=rel.as_quat();qt=qt if qt[3]>0 else -qt;tw=2*atan2(float(qt[:3]@df),float(qt[3]));tw=(tw+pi)%(2*pi)-pi;t2=mole(tw,np.radians(GMAX));dob=(rel*R.from_rotvec(-df*tw)).as_rotvec();m_=float(np.linalg.norm(dob));lim=np.radians(PMAX)
        dob=dob*(mole(m_,lim)/m_) if m_>1e-6 else dob;Q[ha]=R.from_rotvec(dob)*R.from_rotvec(df*t2)*Q[fo];Q[fo]=R.from_rotvec(df*t2*.55)*Q[fo];nota('punho'+s,np.degrees(mole(m_,lim)));nota('giro'+s,abs(np.degrees(t2)));nota('desvio'+s,np.degrees((QD*Q[ha].inv()).magnitude()))
    braco('L','wL','eL','bw');braco('R','wR','eR','aw')
    # o espelho nunca entra na cabeca: se ela chega perto do vidro, a mao empurra o espelho para a frente
    for _ in range(3):
        p=Q['Hand.R'].inv().apply(X['Head']+Q['Head'].apply(CAB-H['Head'])-X['Hand.R'])+H['Hand.R'];raio=np.hypot(p[:,0]/.118,(p[:,2]-.735)/.150);cb_=(abs(p[:,0])<.05)&(p[:,2]<.735);w_=np.clip((1.42-raio)/.34,0,1);w_=np.where(cb_,1,w_)*np.clip((p[:,1]+.40)/.05,0,1);w_=w_*w_*(3-2*w_)
        d_=float((w_*np.maximum(-.090-p[:,1],0)).max());d_=min(d_,.16)
        if d_<5e-4:break
        braco('R','wR','eR','aw',(X['Hand.R']-cs(P['wR']))+Q['Hand.R'].apply([0,-d_,0]))
    nota('resto_espelho',d_)
    X['Mirror']=pl('Mirror','Hand.R');Q['Mirror']=Q['Hand.R'];fz=(X['Mirror']+Q['Mirror'].apply(ME-H['Mirror']))[:,2].min()-root[2];nota('espelho_no_chao',-fz)
    for j,k in enumerate(DEDOS):
        a=P['dd'][0]*(1+.08*j)+P['wd'][0]*sin(P['wd'][1]-j*.9);sp=P['ds'][0]*(1.5-j)*.67
        X[k+'1.L']=pl(k+'1.L','Hand.L');Q[k+'1.L']=Q['Hand.L']*R.from_rotvec(NP*np.radians(sp))*R.from_rotvec(CXD[k]*np.radians(a*.75));X[k+'2.L']=pl(k+'2.L',k+'1.L');Q[k+'2.L']=Q[k+'1.L']*R.from_rotvec(CXD[k]*np.radians(a*.85))
    a=np.radians(P['po'][0]);X['Thumb1.L']=pl('Thumb1.L','Hand.L');Q['Thumb1.L']=Q['Hand.L']*R.from_rotvec(CXD['Thumb']*a*.6);X['Thumb2.L']=pl('Thumb2.L','Thumb1.L');Q['Thumb2.L']=Q['Thumb1.L']*R.from_rotvec(CXD['Thumb']*a*.6)
    dK={};yaw0=E3((0,0,P['hr'][2]));curva=float(np.clip((P['hr'][0]+P['ch'][0])/14.,0,1));tras=lambda s:max(float((dK[s]@yaw0.apply([0,1.,0]))),0)
    for s in'LR':
        t_,sn,ft=['%s.%s'%(k,s) for k in('Thigh','Shin','Foot')];f,fr=A(P['f'+s]),P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));d=DS[s];lado=cruz3(d,[0,0,-1.]);rp=R.from_rotvec(lado*np.radians(fr[0]-fr[2]))
        Qf=yaw*rp;c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0);bl=c0+d*(.060 if fr[0]>=fr[2] else -.045);ank=root+f+ho+gp(bl)+Qf.apply(H[ft]-bl)
        if lf>1e-4:pc=X['Hips']+Q['Hips'].apply(H[ft]-H['Hips']+A(P['f'+s])*lf);ank=ank*(1-lf)+pc*lf;Qf=sl(Qf,Q['Hips']*rp,lf)
        fz=(ank+Qf.apply(FP[s]))[:,2].min()-root[2];ank=ank+A([0,0,max(-fz,0)])
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),Q['Hips'].apply([.35 if s=='L' else -.35,-1.,0]));nota('perna'+s,er);ank=an
        Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(ank-kn));X[ft]=ank;Q[ft]=Qf;dK[s]=.35*(kn-(X['Hips']+Q['Hips'].apply(H[sn]-H['Hips'])))+.65*(ank-(X['Hips']+yaw0.apply(H[ft]-H['Hips'])))*[1,1,0]
    ciclo=max(1,round(N/60));w=P['wv'][0];fase=2*pi*ciclo*t/N;yw=E3((0,0,P['hr'][2]+P['ch'][2]))
    def Gv(b,p,k):return sl(I,swing(nz(T[b]-H[b]),Q[p].inv().apply(yw.apply(T[b]-H[b]))),k)   # puxa de volta para a vertical do mundo
    g=lambda f_,k=2.:E3((k*sin(fase-f_)*w,k*.7*sin(fase-f_-.7)*w,0))
    S['Hat1']=g(.6,.7);S['Hat2']=g(1.2,1.4);S['Hat3']=Gv('Hat3','Head',.25*P['cg'][0])*g(2.,2.4)
    for s in'LR':S['Band.'+s]=g(.5,.6);S['BandT.'+s]=g(1.3,1.8);S['Ring.'+s]=Gv('Ring.'+s,'Head',.8*P['cg'][0])*g(1.5,2.)
    S['Tail']=Gv('Tail','Hips',.95*P['cg'][0])*R.from_rotvec(A([1.,0,0])*min(max(tras('L'),tras('R'))*3.4,.55)*(1-lf))*g(.9,1.2)
    for i,u in enumerate(CU):   # capa: cai pela gravidade, abre com o cotovelo e com ab
        s='R' if i<2 else 'L';k=(1.,.62,0,.62,1.)[i];ec_=(max(dE[s]@A([-1. if s=='R' else 1.,0,0]),0)*2.9+max(dE[s][1]-.01,0)*4.2)*k;fo_=P['ab'][0]*(1,1,.6,1,1)[i]+(1-lf)*((max(tras('R')*(.3,1.,.8,.3,0)[i],tras('L')*(0,.3,.8,1.,.3)[i]))*2.6+.10*curva*(0,.8,1,.8,0)[i]);tx=cruz3([0,0,1.],u)
        for j,c_ in enumerate('abc'):
            b=f'Cape{i}{c_}';EXC[b]=R.from_rotvec(tx*-ec_*(1.,.35,.1)[j]);p='Chest' if j==0 else f'Cape{i}{"abc"[j-1]}';S[b]=(Gv(b,p,.62*P['cg'][0]*(1-.65*curva*(0,1,1,1,0)[i])) if j==0 else I)*R.from_rotvec(tx*-fo_*(1.,.35,.1)[j])*R.from_rotvec(tx*-np.radians((.9,1.7,2.6)[j])*sin(fase-i*.55-j*.9)*w)*R.from_rotvec(A([0,0,1.])*np.radians((.4,.9,1.4)[j])*sin(fase-i*.5-j-1.2)*w)
    a=np.radians(P['gy'][0])
    if abs(a)>1e-7:
        G=R.from_rotvec([0,0,a])
        for b in X:
            if b=='Root':continue
            X[b]=EIXO+G.apply(X[b]-EIXO)
            if b in Q:Q[b]=G*Q[b]
    return Q,X,S
SEC=[('Hat1','Head',20,.45,.04,6),('Hat2','Hat1',16,.38,.09,14),('Hat3','Hat2',12,.34,.15,28)]
for s in'LR':SEC+=[('Band.'+s,'Head',22,.45,.03,4),('BandT.'+s,'Band.'+s,17,.38,.08,12),('Ring.'+s,'Band.'+s,14,.26,.16,26)]
SEC+=[('Tail','Hips',14,.45,.08,14)]
for i in range(5):SEC+=[(f'Cape{i}a','Chest',13,.50,.08,14),(f'Cape{i}b',f'Cape{i}a',10.5,.42,.13,20),(f'Cape{i}c',f'Cape{i}b',9.,.38,.17,26)]
CADEIAS=[[f'Cape{i}{c}' for c in 'abc'] for i in range(5)]+[['Tail']]
VP={b:co[dm==b][::2]-H[b] for c in CADEIAS for b in c}
exec(open('/root/w/clipes_cc.py').read())
for _k,_l in DV.items():
    for _c in _l:CL=desvia(CL,{_k:_c})
if os.path.exists('/root/w/fx_cc.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_cc.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
def prepara(so=None):
    global SEC_F;SEC_F={}
    for nm in ORDER:
        if so and nm not in so and nm not in('Idle','Defense_Idle'):continue
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
def piso(Q,X):
    fl=X['Root'][2]+.012
    for cd in CADEIAS:   # o pano respeita o chao da carta: o osso que passaria do chao deita para fora
        for j,b in enumerate(cd):
            if j:X[b]=X[cd[j-1]]+Q[cd[j-1]].apply(H[b]-H[cd[j-1]])
            v=Q[b].apply(T[b]-H[b]);l_=np.linalg.norm(v);z_=fl+.004*j-X[b][2]
            if v[2]<z_:
                z_=min(z_,l_*.96);h=v*[1,1,0];h=h if np.linalg.norm(h)>1e-3 else Q['Chest'].apply([0,1.,0])*[1,1,0];q_=swing(v,nz(h)*sqrt(max(l_*l_-z_*z_,1e-8))+A([0,0,z_]))
                for c in cd[j:]:Q[c]=q_*Q[c]
            for _ in range(2):   # e as pontas largas do pano tambem
                w=Q[b].apply(VP[b]);i_=w[:,2].argmin();dz=fl-.008-X[b][2]-w[i_,2];hz=w[i_]*[1,1,0];l2=float(np.linalg.norm(hz))
                if dz<=0 or l2<.02:break
                q_=R.from_rotvec(cruz3(hz/l2,[0,0,1.])*min(dz/l2,.6))
                for c in cd[j:]:Q[c]=q_*Q[c]
def quadro0(nm,f):
    P=CL[nm][0](f);Q,X,S=solve(P,f,CL[nm][1])
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*(EXC[b]*SEC_F[nm][f][b] if b in EXC else SEC_F[nm][f][b])
    piso(Q,X)
    return Q,X
LISO={}
def quadro(nm,f):
    """na queda do Destroy o pano bate no chao: a correcao do chao e suavizada em 5 quadros para nao dar estalo"""
    Q,X=quadro0(nm,f)
    if nm!='Destroy':return Q,X
    if nm not in LISO:
        N=CL[nm][1];L=[]
        for g in range(N+1):q,_=quadro0(nm,g);L.append({b:q[PAR[b]].inv()*q[b] for c in CADEIAS for b in c})
        pz=[(-3,.06),(-2,.14),(-1,.21),(0,.24),(1,.21),(2,.14)]
        for _ in range(1):
            M_=[]
            for g in range(N+1):
                k=sm((g-38)/4.);d={}
                for b in L[g]:
                    m=sum(((L[g][b].inv()*L[min(max(g+i,0),N)][b]).as_rotvec()*w for i,w in pz),np.zeros(3));d[b]=L[g][b]*R.from_rotvec(m*k)
                M_.append(d)
            L=M_
        LISO[nm]=L
    for c in CADEIAS:
        for b in c:p=PAR[b];X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*LISO[nm][f][b]
    piso(Q,X);return Q,X
if __name__=='__main__':
    prepara()
    for nm in ORDER:
        err.clear();mn={};pk={}
        for f in range(CL[nm][1]+1):
            q0=dict(err);err.clear();Q,X=quadro(nm,f)
            for k,v in err.items():
                if v>pk.get(k,(-9,0))[0]:pk[k]=(round(v,3),f)
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:v for k,v in pk.items() if (k[:3] in('mao','per') and v[0]>.002) or (k[:3] not in('mao','per','esp')) },'abaixo do chao',{k:v for k,v in mn.items() if v[0]<-.006})
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
