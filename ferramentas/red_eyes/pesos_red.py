# esqueleto e pesos do Red-Eyes. coordenadas do modelo original na cena do Blender (x esquerda do monstro, -y frente, z altura)
import sys;sys.path.insert(0,'/root/w/tir')
import numpy as np
from pesos_tirano import proj,corte,reamostra,ss,nz,quatro
A=np.array
TAIL=[(.240,.330,.219),(.258,.325,.224),(.309,.311,.226),(.348,.292,.219),(.380,.262,.203),(.400,.221,.181),(.400,.178,.157),(.383,.136,.132),(.349,.102,.120),(.306,.078,.114),(.259,.063,.119),(.211,.050,.131),(.171,.034,.150),(.135,.012,.176),(.100,-.020,.206)]
TRON=[(.070,-.050,.232),(.052,-.066,.258),(.040,-.088,.300),(.031,-.105,.345),(.026,-.118,.395)]
PESC=[(.024,-.131,.442),(.014,-.147,.477),(-.004,-.171,.499),(-.030,-.203,.511),(-.054,-.227,.507)]
FR=nz(A([-.137,-.325,0])-A([-.066,-.238,0]));LAT=A([-FR[1],FR[0],0])   # frente da cabeca (nasce virada) e eixo da mandibula
HJ=A([-.066,-.238,.472]);CAB=[tuple(HJ+FR*.02+[0,0,.012])]
NT=12
WG={'L':[(.075,-.092,.425),(.157,-.108,.505),(.140,-.185,.640),(.500,-.145,.675)],'R':[(-.035,-.055,.425),(-.135,-.050,.488),(-.170,-.122,.625),(-.500,.033,.675)]}
ARM={'L':[(.079,-.132,.400),(.148,-.150,.350),(.160,-.195,.306),(.183,-.224,.280),(.196,-.262,.262),(.198,-.258,.234)],'R':[(-.022,-.093,.387),(-.052,-.078,.316),(-.103,-.107,.286),(-.130,-.125,.268),(-.143,-.155,.256),(-.146,-.162,.220)]}
LEG={'L':[(.100,-.062,.240),(.148,-.160,.168),(.172,-.055,.126),(.192,-.075,.055),(.230,-.165,.012)],'R':[(.020,-.045,.240),(-.070,-.095,.168),(.003,.000,.116),(-.015,.000,.053),(-.115,-.065,.012)]}
perto=lambda co,P,r:np.min([np.linalg.norm(co-A(p),axis=1) for p in P],0)<r
def pesos(co,E,nr):
    n=len(co);x,y,z=co.T;pt=np.full(n,'co',dtype='U3');LN=np.r_[TAIL,TRON,PESC,CAB];it0=len(TAIL)
    s0,d0,cu=proj(LN,co);nuc=(proj(TRON,co)[1]<.045)
    GOLA=[(.099,-.081,.499),(.119,-.136,.482),(-.042,-.069,.470),(.090,-.10,.465),(-.032,-.075,.445)]   # pontas da gola do peito
    for s,q in(('L',1),('R',-1)):
        P=A(WG[s]);sv,dv,c=proj(P,co);X=(x-.022)*q
        f=((sv>.55*c[1])&(dv<.05)&(X>.095)&(z>.44)&~perto(co,GOLA,.035))|((X>.17)&(z>.42))|((X>.13)&(z>.52))
        r=nuc|perto(co,GOLA,.022)|((X<.02))|((z<.36)&(X<.17))|(proj(ARM[s],co)[1]<.028)
        w=corte(co,E,nr,f&~r,r,(X>-.02)&(z>.33));pt[w]='w'+s
    for s,q in(('L',1),('R',-1)):
        X=(x-.022)*q;sv,dv,c=proj(ARM[s],co);f=(pt=='co')&(sv>.35*c[1])&(dv<.05)&(X>(.085 if s=='L' else .050))&(z<.40)
        f|=(pt=='co')&perto(co,[(.165,-.105,.389),(.166,-.12,.363),(-.03,-.018,.312),(-.042,-.034,.303)],.02)
        r=nuc|perto(co,GOLA,.02)|(proj(TRON+PESC,co)[1]<.05)|(proj(LEG[s],co)[1]<.045)
        a=corte(co,E,nr,f&~nuc,r&~f,(pt=='co')&(X>-.01)&(z>.19));pt[a]='a'+s
    for s,q in(('L',1),('R',-1)):
        sv,dv,c=proj(LEG[s],co);X=(x-.055)*q;f=(pt=='co')&(((sv>.45*c[1])&(dv<.05)&(d0>.05))|((sv>c[1])&(dv<.05)&(z<.12)&(d0>.045))|((z<.055)&(X>0)&(y<.05)&(d0>.05)))
        r=(d0<.043)|(proj(TAIL,co)[1]<.045)&(y>.02)|(z>.31)
        l=corte(co,E,nr,f&~r,r,(pt=='co')&(X>-.03)&(z<.34));pt[l]='l'+s
    U=(co-HJ)@FR;V=z-HJ[2]
    # cabeca: cranio, bico, chifres e a gola da mandibula; o pescoco fica com os espinhos do dorso
    f=(U>.012)|perto(co,[(.012,-.207,.600),(-.055,-.163,.602),(.008,-.261,.525),(-.103,-.174,.526),(-.013,-.195,.467),(0,-.22,.589),(-.059,-.175,.594)],.014)
    r=((proj(PESC,co)[1]<.034)&(U<-.030))|perto(co,[(-.021,-.190,.552),(.008,-.152,.543)],.012)|(z<.38)
    h=corte(co,E,nr,f&(pt=='co')&~r,r,(pt=='co')&(z>.37)&(y<-.10));pt[h]='hd'
    f=(pt=='co')&(proj(PESC,co)[1]<.036)&(z>.452)|(pt=='co')&perto(co,[(-.021,-.190,.552),(.008,-.152,.543),(.034,-.12,.521)],.015)
    r=perto(co,GOLA,.022)|(z<.40)|(proj(TRON[:4],co)[1]<.05)
    k=corte(co,E,nr,f&~r,r,(pt=='co')&(z>.38));pt[k]='nk'
    # mandibula
    lado=V-(.004-.85*U);f=(pt=='hd')&(((lado<-.014)&(U>.004))|perto(co,[(-.013,-.195,.467)],.01));r=(pt!='hd')|((lado>.006)&(U>.004))|(V>.022)
    jb=corte(co,E,nr,f&~r,r,((pt=='hd')|(pt=='nk'))&(z>.37));jb&=pt=='hd'
    # ossos
    tb=reamostra(LN[:it0+1][::-1],NT);B=[('Root',None,(0,0,0),(0,0,.05)),('Hips','Root',TRON[1],TRON[2]),('Spine','Hips',TRON[2],TRON[3]),('Chest','Spine',TRON[3],TRON[4])]
    ne=[TRON[4]]+PESC
    for i in range(5):B.append((f'Neck{i+1}','Chest' if i==0 else f'Neck{i}',ne[i],ne[i+1]))
    B+=[('Head','Neck5',PESC[4],tuple(A(PESC[4])+FR*.08)),('Jaw','Head',tuple(HJ),tuple(HJ+FR*.045+[0,0,-.075]))]
    for i in range(NT):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',tuple(tb[i]),tuple(tb[i+1])))
    EIX={};TS=[.0,.22,.48,.74,1.]
    for s in 'LR':
        a=ARM[s]
        for i,nm in enumerate(('UpperArm','Forearm','Hand','Fingers','Claws')):B.append((f'{nm}.{s}','Chest' if i==0 else B[-1][0],a[i],a[i+1]))
        w=A(WG[s]);fd=nz(w[2]-w[1]);sp=w[3]-w[2];sp=sp-fd*(sp@fd);LS=np.linalg.norm(sp);sp=sp/LS;md=w[2]-fd*.045;EIX[s]=(w,fd,sp,LS,md,TS)
        B+=[(f'Wing1.{s}','Chest',tuple(w[0]),tuple(w[1])),(f'Wing2.{s}',f'Wing1.{s}',tuple(w[1]),tuple(w[2]))]
        for k in range(1,4):B.append((f'Wing{k+2}.{s}',f'Wing{k+1}.{s}',tuple(md+sp*LS*TS[k]),tuple(md+sp*LS*TS[k+1])))
        for i,nm in enumerate(('Thigh','Shin','Foot','Toes')):B.append((f'{nm}.{s}','Hips' if i==0 else B[-1][0],LEG[s][i],LEG[s][i+1]))
    BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
    def chain(m,base,bones,S,wd):
        w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1;wd=np.broadcast_to(wd,(len(bones),))
        for j,(b,t) in enumerate(bones):a=ss(S[m],t-wd[j],t+wd[j]);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
        if isinstance(base,str):W[m,ix[base]]+=w[:,0]
        else:W[m]+=base[m]*w[:,:1]
        for j,(b,_) in enumerate(bones):W[m,ix[b]]+=w[:,j+1]
    Lt=cu[it0];S=s0.copy();al=np.ones(n,bool);fr=S>=cu[it0+1]-.005
    S[(pt!='nk')&(pt!='hd')]=np.minimum(S[(pt!='nk')&(pt!='hd')],cu[it0+4])   # gola e ombros nao seguem o pescoco
    chain(fr,'Hips',[('Spine',cu[it0+2]),('Chest',cu[it0+3])]+[(f'Neck{i+1}',cu[it0+4+i]+.004) for i in range(5)]+[('Head',cu[it0+9]-.002)],S,[.030,.026,.016,.018,.018,.018,.016,.014])
    chain(~fr,'Hips',[(f'Tail{i+1:02d}',-(Lt*(1-i/NT))) for i in range(NT)],-S,[.034]+[.036]*(NT-1))
    CORPO=W.copy();W[~np.isin(pt,['co','nk','hd'])]=0
    m=pt=='hd';W[m]=0;W[m,ix['Head']]=1
    for s,q in(('L',1),('R',-1)):
        m=pt=='a'+s;sv,_,c=proj(ARM[s],co);chain(m,CORPO,[(f'{b}.{s}',v) for b,v in zip(('UpperArm','Forearm','Hand','Fingers','Claws'),[.012,c[1],c[2],c[3],c[4]+.006])],sv,[.018,.013,.011,.012,.013])
        esp=m&perto(co,[(.165,-.112,.385),(.166,-.12,.365),(.164,-.10,.40)] if s=='L' else [(-.03,-.018,.312),(-.042,-.034,.303),(-.035,-.03,.31)],.024);W[esp]=0;W[esp,ix[f'Forearm.{s}']]=1
        m=pt=='l'+s;l=A(LEG[s]);kn=l[1];b_=nz(nz(l[0]-kn)-nz(l[2]-kn));lado2=(co-kn)@b_;can=1-ss(lado2,-.012,.016)
        eh=nz(l[3]-l[2]);bh=nz(eh-nz(l[1]-l[2]));baixo=ss((co-l[2])@bh+.004,-.014,.014)*(proj(l[1:4],co)[0]>.3*np.linalg.norm(l[2]-l[1]));baixo=np.maximum(baixo,ss(-z,-.10,-.075))
        toe=ss(-(z-l[3][2]),-.012,.010)
        w=np.zeros((n,4));w[:,3]=toe;w[:,2]=baixo*(1-toe);w[:,1]=can*(1-baixo)*(1-toe);w[:,0]=1-w[:,1:].sum(1)
        r=np.maximum(ss((co-l[0])@nz(kn-l[0]),-.030,.040),1-w[:,0]);W[m]=CORPO[m]*(1-r[m])[:,None]
        for i,nm in enumerate(('Thigh','Shin','Foot','Toes')):W[m,ix[f'{nm}.{s}']]+=w[m,i]*r[m]
        m=pt=='w'+s;w_,fd,sp,LS,md,ts=EIX[s];u=(co-md)@sp/LS;h=(co-w_[1])@fd/np.linalg.norm(w_[2]-w_[1]);hu=(co-w_[0])@(w_[1]-w_[0])/((w_[1]-w_[0])**2).sum()
        c1=np.maximum(ss(h,-.10,.22),ss(u,.03,.20));N0=W.copy();chain(m,CORPO,[(f'Wing1.{s}',.16)],hu,[.18]);W1=W[m].copy();W[m]=0;chain(m,f'Wing2.{s}',[(f'Wing{k+2}.{s}',ts[k]) for k in range(1,4)],u,[.10,.12,.12]);W[m]=W[m]*c1[m][:,None]+W1*(1-c1[m])[:,None]
    W/=np.maximum(W.sum(1),1e-9)[:,None];d=np.maximum(np.bincount(E.ravel(),minlength=n),1)
    def lap(M):
        o=np.zeros_like(M)
        for c in np.where(M.any(0))[0]:o[:,c]=(np.bincount(E[:,0],M[E[:,1],c],n)+np.bincount(E[:,1],M[E[:,0],c],n))/d
        return o
    j=jb.astype(float);hd=pt=='hd'
    for _ in range(12):j2=.5*j+.5*lap(j[:,None])[:,0];k=(U<.012)&(hd|(pt=='nk'));j[k]=j2[k]   # garganta estica macio, dentes e bico rigidos
    for _ in range(2):j=np.where(hd,.5*j+.5*lap(j[:,None])[:,0],j)
    W=W*(1-j)[:,None];W[:,ix['Jaw']]+=j
    jn=np.zeros(n);jn[E[pt[E[:,0]]!=pt[E[:,1]]].ravel()]=1
    for _ in range(3):jn=np.maximum(jn,lap(jn[:,None])[:,0]>0)
    fixo=hd&((U>-.004)|(V>.045))
    for _ in range(12):N=.5*W+.5*lap(W);k=(jn>0)&~fixo;W[k]=N[k]
    for _ in range(3):N=.5*W+.5*lap(W);k=~fixo;W[k]=N[k]
    return W,B,BN,pt,EIX,j
