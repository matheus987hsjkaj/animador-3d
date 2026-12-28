# Magician Girl: rig.blend -> 7 clipes + efeitos. uso: python anim_mg.py SAIDA [sem_glb]
import sys,os;sys.path.insert(0,'/root/w')
from motor import *
OUT=sys.argv[1];SH='/root/w/escudo.glb';SHY=-.12
sc,rg,o,H,T,PAR,BO=abre('mg/rig.blend','Magician_Girl_Rig','Magician_Girl')
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
AX=co[dm=='Staff'];CAB=A([-.2028,-.1025,.6199]);D0=nz(T['Staff']-H['Staff']);_n=A([0,-1.,0]);N0=nz(_n-D0*(_n@D0));PTAS=[AX[AX[:,2].argmin()],AX[AX[:,2].argmax()],CAB]
R0=R.from_matrix(np.stack([cruz3(-N0,D0),-N0,D0],1))
def eul(q):e=q.as_matrix();return (np.degrees(np.arcsin(np.clip(e[2,1],-1,1))),np.degrees(np.arctan2(-e[2,0],e[2,2])),np.degrees(np.arctan2(-e[0,1],e[1,1])))
AW0=eul(R0)
def polo(a,b,c):u=nz(H[c]-H[a]);v=H[b]-H[a];return tuple(nz(v-u*(v@u)))
EL0,ER0=polo('UpperArm.L','Forearm.L','Hand.L'),polo('UpperArm.R','Forearm.R','Hand.R')
WL0,WR0=tuple(H['Hand.L']),tuple(H['Hand.R']);EIXO=A([H['Hips'][0],H['Hips'][1],0]);CX=H['Hips'][0]
FP={s:co[dm=='Foot.'+s][::2]-H['Foot.'+s] for s in 'LR'};DS={s:nz((T['Foot.'+s]-H['Foot.'+s])*[1,1,0]) for s in 'LR'}
NC=8;ANG=[2*pi*(i+.5)/NC for i in range(NC)];SKU=[A([np.sin(a),-np.cos(a),0]) for a in ANG];SKL=[1. if np.sin(a)>0 else 0. for a in ANG]
HINGE={'R':cruz3(H['Forearm.R']-H['UpperArm.R'],H['Hand.R']-H['Forearm.R']),'L':A([-.93,-.30,-.20])};PMAX=30.;GMAX=70.;TC=0.;BOLA={s:H['Foot.'+s]*[1,1,0]+DS[s]*.070 for s in 'LR'}
DEDOS=('Index','Middle','Ring','Little');NPALMA=nz(A([.83,0,.55]))
# hp quadril; hr/ch corpo (ch dividido entre Spine e Chest); hd cabeca; f* pes; f*r (calcanhar sobe, gira); lf 1 = pes presos ao corpo (queda)
# wL/wR pulsos no espaco do peito; aw cajado no mundo; tL giro da palma esquerda; gL mao esquerda; dd dedos fecham; ds dedos abrem em leque; po polegar; wd onda dos dedos
BASE=dict(hp=(0,0,0),hr=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(0,0,0),fLr=(0,0),fR=(0,0,0),fRr=(0,0),lf=(0,),wL=WL0,eL=EL0,aw=AW0,wR=WR0,eR=ER0,gL=(0,0,0),tL=(0,),dd=(0,),ds=(0,),po=(0,),wd=(0,0),shr=(0,0),rz=(0,),gy=(0,),ab=(0,),wv=(1,),kR=(0,-.06,.05,.20,50),kL=(0,.11,.05,.20,50),jo=(0,0))
BASE.update(hp=(.006,0,-.010),hr=(0,-1.5,0),ch=(0,2.5,2),hd=(1,2,-3),wL=tuple(A(WL0)+A([.013,-.014,.010])),wR=tuple(A(WR0)+A([-.004,-.012,.012])),aw=(5,-13,AW0[2]),dd=(6,))
DV=json.load(open('/root/w/desvio_mg.json')) if os.path.exists('/root/w/desvio_mg.json') else {}
curve=fcurva(BASE);err={}
def nota(k,v):err[k]=max(err.get(k,-9),float(v))
def solve(P,t=0,N=1):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};S={};root=X['Root'];pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);ch=A(P['ch'],float);hd=A(P['hd'],float);lf=P['lf'][0]
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp'];Q['Spine']=Q['Hips']*E3(ch*.5);X['Spine']=pl('Spine','Hips');Q['Chest']=Q['Spine']*E3(ch*.5);X['Chest']=pl('Chest','Spine')
    X['Neck']=pl('Neck','Chest');Q['Neck']=Q['Chest']*E3(hd*.4);X['Head']=pl('Head','Neck');Q['Head']=Q['Neck']*E3(hd*.6)
    Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    for s,w,e in(('L','wL','eL'),('R','wR','eR')):
        sh,ua,fo,ha=[k+'.'+s for k in('Shoulder','UpperArm','Forearm','Hand')];q=1 if s=='L' else -1
        Q[sh]=Rc*E3((0,-P['shr'][0 if s=='L' else 1]*q,0));X[sh]=pl(sh,'Chest');X[ua]=pl(ua,sh);alvo=cs(P[w])
        if s=='R':DJ=E3(P['aw']).apply([0,0,1.]);qm=swing(D0,DJ);fz=min((alvo+qm.apply(p-H[ha]))[2] for p in PTAS)-root[2];alvo=alvo+A([0,0,max(.003-fz,0)])
        dn=nz(Rc.inv().apply(alvo-X[ua]));pol=A([q*.50,.55,-.70])+A([q*.35,-.45,.0])*max(float(dn[2]),0)   # cotovelo sempre para baixo, para tras e um pouco para fora
        el,wr,er=ik(X[ua],alvo,ln(ua,fo),ln(fo,ha),Rc.apply(pol));nota('mao'+s,er)
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el;Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr;ax=nz(H[ha]-H[fo])
        # o cotovelo e uma dobradica: o antebraco gira ate dobrar no plano do braco; a partir dai a palma so gira GMAX e o punho so dobra PMAX
        du,df=nz(el-X[ua]),nz(wr-el);hx=cruz3(du,df);sb=float(np.linalg.norm(hx));nota('dobra'+s,np.degrees(np.arcsin(min(sb,1))) if du@df>0 else 180-np.degrees(np.arcsin(min(sb,1))));k=np.clip((sb-.06)/.24,0,1);k=k*k*(3-2*k);h0=nz(HINGE[s]-ax*(HINGE[s]@ax));p_=Q[fo].apply(h0)
        hv=nz(hx) if k>1e-6 else p_;hv=nz(hv-df*(hv@df));ng=nz(cruz3(df,nz(Rc.apply(pol)))*-1)   # plano do braco quase esticado: usa o cotovelo natural
        ng=ng if ng@hv>0 or k<1e-6 else -ng;q_=nz(hv*k+nz(ng-df*(ng@df))*(1-k));Q[fo]=R.from_rotvec(df*atan2(float(cruz3(p_,q_)@df),float(p_@q_)))*Q[fo]
        mole=lambda v,m:m*np.tanh(v/m)
        if s=='R':   # a mao tenta apontar o cajado para DJ dentro do que um braco faz; o cajado segue a mao
            s_=Q[fo].apply(D0);p_,q_=s_-df*(s_@df),DJ-df*(DJ@df);tw=atan2(float(cruz3(p_,q_)@df),float(p_@q_));tw=(tw+pi+TC)%(2*pi)-pi-TC;tw=mole(tw,np.radians(GMAX));Qh=R.from_rotvec(df*tw)*Q[fo];Q[fo]=R.from_rotvec(df*tw*.6)*Q[fo]
            dob=swing(Qh.apply(D0),DJ).as_rotvec();m_=float(np.linalg.norm(dob));lim=np.radians(PMAX);dob=dob*(mole(m_,lim)/m_) if m_>1e-6 else dob;Q[ha]=R.from_rotvec(dob)*Qh;nota('punho',np.degrees(min(m_,lim)));nota('giro',abs(np.degrees(tw)))
            nota('desvio',np.degrees(np.arccos(np.clip(Q[ha].apply(D0)@DJ,-1,1))))
        else:tw=mole(np.radians(P['tL'][0]),np.radians(GMAX));Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.6);g_=E3(P['gL']).as_rotvec();m_=float(np.linalg.norm(g_));lim=np.radians(PMAX);g_=g_*(mole(m_,lim)/m_) if m_>1e-6 else g_;Q[ha]=Q[fo]*R.from_rotvec(ax*tw*.4)*R.from_rotvec(g_)
    X['Staff']=pl('Staff','Hand.R');Q['Staff']=Q['Hand.R']
    for j,k in enumerate(DEDOS):   # dedos: fecham em volta do eixo da palma, um pouco atrasados entre si
        a=P['dd'][0]*(1+.10*j)+P['wd'][0]*sin(P['wd'][1]-j*.9);sp=P['ds'][0]*(1.5-j)*-.67
        X[k+'1.L']=pl(k+'1.L','Hand.L');Q[k+'1.L']=Q['Hand.L']*R.from_rotvec(NPALMA*np.radians(sp))*E3((0,a*.55,0));X[k+'2.L']=pl(k+'2.L',k+'1.L');Q[k+'2.L']=Q[k+'1.L']*E3((0,a*.75,0))
    a=P['po'][0];X['Thumb1.L']=pl('Thumb1.L','Hand.L');Q['Thumb1.L']=Q['Hand.L']*E3((a*.5,a*.3,0));X['Thumb2.L']=pl('Thumb2.L','Thumb1.L');Q['Thumb2.L']=Q['Thumb1.L']*E3((a*.4,a*.3,0))
    dK={}
    for s in'LR':
        t_,sn,ft=['%s.%s'%(k,s) for k in('Thigh','Shin','Foot')];f,fr=A(P['f'+s]),P[f'f{s}r'];X[t_]=pl(t_,'Hips');yaw=E3((0,0,fr[1]));d=DS[s];rp=R.from_rotvec(cruz3(d,[0,0,-1.])*np.radians(fr[0]))
        Qf=yaw*rp;c0=H[ft]*[1,1,0];gp=lambda p:c0+yaw.apply(p-c0);bl=c0+d*.070;ank=root+f+gp(bl)+Qf.apply(H[ft]-bl)
        if lf>1e-4:pc=X['Hips']+Q['Hips'].apply(H[ft]-H['Hips']);ank=ank*(1-lf)+pc*lf;Qf=sl(Qf,Q['Hips']*rp,lf)
        fz=(ank+Qf.apply(FP[s]))[:,2].min()-root[2]-.010*lf;ank=ank+A([0,0,max(-fz,0)])-A([0,0,max(fz,0)])*(lf>1e-4)
        if P['k'+s][0]>1e-4:
            w_=P['k'+s][0];ank=ank*(1-w_)+(root+A(P['k'+s][1:4]))*w_;Qf=sl(Qf,Q['Hips']*R.from_rotvec(cruz3(d,[0,0,-1.])*np.radians(P['k'+s][4])),w_)
        kn,an,er=ik(X[t_],ank,ln(t_,sn),ln(sn,ft),Q['Hips'].apply([.12-P['jo'][0] if s=='L' else -.12+P['jo'][1],-1.,0]));nota('perna'+s,er);Q[t_]=Q['Hips']*swing(H[sn]-H[t_],Q['Hips'].inv().apply(kn-X[t_]));X[sn]=kn;ank=an if P['k'+s][0]>1e-4 else ank;Q[sn]=Q[t_]*swing(H[ft]-H[sn],Q[t_].inv().apply(ank-kn));X[ft]=ank;Q[ft]=Qf
        dK[s]=kn-(X['Hips']+Q['Hips'].apply(H[sn]-H['Hips']))
    # saia: cai pela gravidade, a coxa que sobe leva o pano junto, e a barra nao passa do chao
    ciclo=max(1,round(N/60));yw=E3((0,0,P['hr'][2]));gv=.55*(1-lf);w=P['wv'][0];fase=2*pi*ciclo*t/N
    def pano(a,b,u0,dd,onda):
        v0=T[b]-H[a];L=np.linalg.norm(v0);bp=X['Hips']+Q['Hips'].apply(H[a]-H['Hips']);v=Q['Hips'].apply(v0)*(1-gv)+yw.apply(v0)*gv;u=yw.apply(u0)
        k=float(dd@u);v=v+(dd*(.80 if k>0 else .25))*(1-lf)+u*(P['ab'][0]+max(-P['hp'][2]-.02,0)*.25)*(1-lf)+(u*.0075*sin(fase-onda)+cruz3([0,0,1.],u)*.005*sin(fase-onda-1.))*w;v=nz(v)*L
        z_=root[2]+.012+.040*lf-bp[2]
        if v[2]<z_:z_=min(z_,L*.9);h=nz(v*[1,1,0]);v=h*sqrt(max(L*L-z_*z_,1e-6))+A([0,0,z_])
        Qa=Q['Hips']*swing(v0,Q['Hips'].inv().apply(v));S[a]=Q['Hips'].inv()*Qa;S[b]=E3((0,0,0))*R.from_rotvec(Q['Hips'].inv().apply(cruz3([0,0,1.],u))*-.05*sin(fase-onda-.9)*w)
    for i in range(NC):pano(f'Skirt{i}a',f'Skirt{i}b',SKU[i],dK['L']*SKL[i]+dK['R']*(1-SKL[i]),i*.8)
    fr_=yw.apply([0,-1.,0]);pano('Tab1','Tab2',A([0,-1.,0]),max((dK['L'],dK['R']),key=lambda q:q@fr_)*.9,.4)
    g=lambda f_,k=2.:E3((k*sin(fase-f_)*w,k*.7*sin(fase-f_-.7)*w,0))
    def Gv(b,p,k):return sl(I,swing(nz(T[b]-H[b]),Q[p].inv().apply(T[b]-H[b])),k)   # puxa de volta para a vertical do mundo
    lv=1-.75*lf
    S['Hat1']=g(.6,.8);S['Hat2']=g(1.4,2.2)
    for j,(p,k,q) in enumerate((('BangL',.45,1.3),('BangR',.45,1.3),('HairL',.30,1.6),('HairC',.30,1.4),('HairR',.30,1.6))):S[p+'1']=Gv(p+'1','Head',k*lv)*g(.5+j*.5,q);S[p+'2']=g(1.3+j*.5,q*1.9)
    for j,p in enumerate(('CapeL','CapeC','CapeR')):S[p+'1']=Gv(p+'1','Chest',.45*lv)*g(j*.7,1.7);S[p+'2']=g(1.+j*.7,3.2)
    a=np.radians(P['gy'][0])
    if abs(a)>1e-7:
        G=R.from_rotvec([0,0,a])
        for b in X:
            if b=='Root':continue
            X[b]=EIXO+G.apply(X[b]-EIXO)
            if b in Q:Q[b]=G*Q[b]
    return Q,X,S
SEC=[('Hat1','Head',19,.42,.05,7),('Hat2','Hat1',15,.36,.11,16)]
for p in('BangL','BangR'):SEC+=[(p+'1','Head',16,.45,.07,9),(p+'2',p+'1',13,.38,.12,20)]
for p in('HairL','HairC','HairR'):SEC+=[(p+'1','Head',14,.42,.09,13),(p+'2',p+'1',11,.36,.15,24)]
for p in('CapeL','CapeC','CapeR'):SEC+=[(p+'1','Chest',12,.45,.11,18),(p+'2',p+'1',9.5,.38,.17,30)]
for i in range(NC):SEC+=[(f'Skirt{i}a','Hips',15,.50,.09,12),(f'Skirt{i}b',f'Skirt{i}a',11,.42,.14,20)]
SEC+=[('Tab1','Hips',15,.50,.08,10),('Tab2','Tab1',11,.42,.13,18)]
exec(open('/root/w/clipes_mg.py').read())
for _k,_l in DV.items():
    for _c in _l:CL=desvia(CL,{_k:_c})
if os.path.exists('/root/w/fx_mg.py') and not os.environ.get('SEMFX'):exec(open('/root/w/fx_mg.py').read())
else:H0=monta_fx((),escudo(SH,SHY),SHY);fx=lambda c,f,Q,X:(lambda r:(fx_escudo(r,H0,c,f),r)[1])({'fx_shield':(H0['fx_shield'],I,(.001,)*3)})
def prepara():
    global SEC_F;SEC_F={}
    for nm in ORDER:
        fn,N,loop=CL[nm];l=[None if b is None else SEC_F[b[0]][b[1]] for b in BND[nm]];SEC_F[nm]=mola(solve,fn,N,loop,SEC,*l)
def quadro(nm,f):
    P=CL[nm][0](f);Q,X,S=solve(P,f,CL[nm][1])
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*SEC_F[nm][f][b]
    for a in[f'Skirt{i}' for i in range(NC)]+['Tab']:   # a mola do pano tambem respeita o chao
        a_,b_=(a+'a',a+'b') if a!='Tab' else('Tab1','Tab2');fl=X['Root'][2]+.006+.036*P['lf'][0]
        for k,e in((a_,H[b_]),(b_,T[b_])):
            if k==b_:X[b_]=X[a_]+Q[a_].apply(H[b_]-H[a_])
            w_=Q[k].apply(e-H[k]);z_=fl-X[k][2];l_=np.linalg.norm(w_);z_=min(z_,l_*.95)
            if w_[2]<z_:q_=swing(w_,nz(w_*[1,1,0])*sqrt(l_*l_-z_*z_)+A([0,0,z_]));Q[k]=q_*Q[k];Q[b_]=q_*Q[b_] if k==a_ else Q[b_]
    return Q,X
if __name__=='__main__':
    prepara()
    for nm in ORDER:
        err.clear();mn={};pu=[]
        for f in range(CL[nm][1]+1):
            err.pop('punho',0);Q,X=quadro(nm,f);pu.append(round(err['punho']))
            for g in sorted(set(dm)):
                k=(X[g]+Q[g].apply(co[dm==g][::2]-H[g]))[:,2].min()-X['Root'][2]
                if k<mn.get(g,(9,0))[0]:mn[g]=(round(float(k),3),f)
        print(nm,CL[nm][1],{k:round(v,3) for k,v in err.items()},'alturas min',{k:v for k,v in mn.items() if v[0]<-.006})
        if max(pu)>55:print('   punho cada 2',pu[::2])
    grava(CL,ORDER,quadro,fx,OUT)
    if len(sys.argv)<3:exporta(OUT)
