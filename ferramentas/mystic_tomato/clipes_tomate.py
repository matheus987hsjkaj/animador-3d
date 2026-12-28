from math import sin,cos,tanh
def salto(P,t,t0,t1,h):
    if t0<t<t1:u=(t-t0)/(t1-t0);P['ar'][0]+=h*4*u*(1-u)
def osc(base,N,br=1.,voltas=2):   # respira (achata e estica), balanca de um lado para o outro rolando no fundo redondo, lingua pendurada mexe
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p,k=1:sin(k*a-p)
        P['sq'][0]+=.011*br*S(0,voltas);P['bj'][0]+=.0;P['hr'][1]+=2.6*br*S(0);P['hr'][0]+=1.0*br*S(.8,voltas);P['hd'][0]+=-1.6*br*S(.5,voltas);P['jw'][0]+=1.6*br*S(.5,voltas);P['hd'][1]+=-1.0*br*S(.5)
        P['br']+=A([.004*S(1.1,voltas),.004*S(.7,voltas)])*br;P['ck']+=A([.003,.003])*S(.9,voltas)*br;P['tg']+=A([3.2*S(1.3,voltas),4.5*S(.9)])*br;P['cb']+=A([2.*S(1.,voltas),3.*S(.6)])*br;P['fo'][0]+=2.2*S(.9,voltas)*br
        return P
    return f
IDLE=osc(BASE,120)
# DEFESA: recua, achata, cerra os dentes, franze a testa e deixa as folhas de pe
GUARD={**BASE,**D2(hp=(0,.055,0),hr=(-5,0,0),sq=(-.095,),hd=(2.5,0,0),jw=(-4,),br=(-.030,-.030),ck=(.014,.014),tg=(3,0),cb=(16,0),fo=(-5,),bj=(.004,))}
DEFI=osc(GUARD,60,.45,1)
DEF=curve([(0,'idle'),(5,D2(hp=(0,.004,0),hr=(5,0,0),sq=(.050,),hd=(-6,0,0),jw=(5,),br=(.012,.012),tg=(-6,0),cb=(-10,0),fo=(8,))),(9,D2(hp=(0,.032,0),hr=(-4,0,0),sq=(.02,))),(15,{**GUARD,'sq':(-.125,),'cb':(24,0),'hr':(-7,0,0)}),(22,GUARD),(30,GUARD)])
_f=DEF
def DEF(t):P=_f(t);salto(P,t,5.5,13.5,.045);return P
# ATAQUE: enche o corpo com energia pela boca aberta, da um bote e cospe a esfera; a mordida fecha no alvo no mesmo instante em que ele fecha a boca
FIRE,BITE,NA=37,53,94
ENCHE=D2(hp=(0,.030,0),hr=(-13,0,0),sq=(.030,),bj=(.026,),hd=(-13,0,0),jw=(11,),br=(-.012,-.012),ck=(.004,.004),tg=(4,0),cb=(-14,0),fo=(12,))
COSPE=D2(hp=(0,-.085,0),hr=(9,0,0),sq=(.040,),bj=(-.010,),hd=(-15,0,0),jw=(9,),br=(-.020,-.020),ck=(.006,.006),tg=(-13,0),cb=(20,0),fo=(-4,))
MORDE=D2(hp=(0,-.100,0),hr=(12,0,0),sq=(-.055,),bj=(.006,),hd=(3.5,0,0),jw=(-5,),br=(-.030,-.030),ck=(.014,.014),tg=(-13,0),cb=(24,0),fo=(-5,))
ATK=curve([(0,'idle'),(7,D2(hr=(6,0,0),sq=(-.075,),bj=(.004,),hd=(2.5,0,0),jw=(-3,),br=(-.022,-.022),ck=(.010,.010),tg=(-9,0),cb=(14,0),fo=(-3,))),
 (15,{**ENCHE,'hr':(-8,0,0),'sq':(.012,),'bj':(.012,),'hd':(-9,0,0),'jw':(7,)}),(24,ENCHE),(30,{**ENCHE,'hp':(0,.042,0),'hr':(-17,0,0),'sq':(-.020,),'bj':(.036,),'hd':(-15,0,0),'jw':(12,)}),
 (34,D2(hp=(0,-.040,0),hr=(-1,0,0),sq=(.070,),bj=(.004,),hd=(-12,0,0),jw=(9,),tg=(-4,0),cb=(4,0))),(FIRE,COSPE),(FIRE+3,{**COSPE,'sq':(-.045,),'hr':(6,0,0),'bj':(.010,)}),(FIRE+8,{**COSPE,'sq':(.010,),'hr':(4,0,0),'tg':(-4,0),'cb':(4,0)}),
 (BITE-5,{**COSPE,'sq':(.022,),'hr':(-3,0,0),'hd':(-17,0,0),'jw':(12,),'tg':(-3,0),'cb':(-8,0),'hp':(0,-.078,0)}),(BITE,MORDE),(BITE+4,{**MORDE,'sq':(-.030,),'jw':(-3.5,),'hr':(9,0,0)}),(BITE+9,{**MORDE,'jw':(-4.5,),'hr':(8,3,0),'sq':(-.040,)}),(BITE+14,{**MORDE,'jw':(-3,),'hd':(3,0,0),'hr':(6,-3,0),'sq':(-.022,),'cb':(6,0),'br':(-.012,-.012)}),
 (BITE+19,D2(hp=(0,-.090,0),hr=(-3,0,0),sq=(-.050,),hd=(1,0,0),jw=(-2,),cb=(6,0),br=(-.006,-.006),ck=(.004,.004))),(BITE+24,D2(hp=(0,-.045,0),hr=(-6,0,0),sq=(.030,),cb=(-8,0),fo=(6,))),(BITE+29,D2(hp=(0,.0,0),hr=(-3,0,0),sq=(-.045,),bj=(.004,),cb=(8,0),fo=(-3,),br=(0,0),ck=(0,0))),(BITE+34,D2(hp=(0,0,0),hr=(1,0,0),sq=(.012,),cb=(-3,0),fo=(1,))),(NA,'idle')])
_a=ATK
def ATK(t):
    P=_a(t);salto(P,t,31.5,FIRE+1.,.085);salto(P,t,BITE-4,BITE+.5,.030);salto(P,t,BITE+20,BITE+28,.055)
    if 12<t<32:k=min(1,(t-12)/8)*min(1,(32-t)/3);P['hr'][1]+=1.1*k*sin(t*2.6);P['bj'][0]+=.004*k*sin(t*2.1)   # treme enquanto enche
    return P
# DANO: pancada no primeiro quadro, voa para tras, balanca como joao-bobo e volta
HIT=D2(hp=(0,.055,0),hr=(-15,5,-7),sq=(-.050,),bj=(.018,),hd=(-13,3,0),jw=(9,),br=(.018,.010),ck=(-.004,.012),tg=(-14,10),cb=(-26,8),fo=(16,))
DMG=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.105,0),'hr':(-20,6,-8),'sq':(.030,),'bj':(0,)}),(11,D2(hp=(0,.110,0),hr=(-15,3,-6),sq=(-.050,),bj=(.004,),hd=(-6,0,0),jw=(4,),cb=(-6,0),tg=(0,0))),
 (17,D2(hp=(0,.100,0),hr=(10,-4,2),sq=(.012,),hd=(2,-2,0),jw=(-2.5,),br=(-.012,-.012),ck=(.010,.010),tg=(6,-6),cb=(12,-4),fo=(-3,))),(23,D2(hp=(0,.090,0),hr=(-6,3,0),sq=(-.030,),hd=(-2,1,0),jw=(1,),br=(-.006,-.006),ck=(.004,.004),tg=(0,0),cb=(-6,3),fo=(3,))),
 (27,D2(hp=(0,.045,0),hr=(1,0,0),sq=(.026,))),(31,D2(hp=(0,.003,0),hr=(2,-1,0),sq=(-.026,),hd=(1,0,0),jw=(-1,),br=(0,0),ck=(0,0),cb=(3,0),fo=(0,))),(36,'idle')])
_d=DMG
def DMG(t):P=_d(t);salto(P,t,0,9.5,.070);salto(P,t,23.5,30.5,.040);return P
# DESTROY: pancada, roda tonto como piao que perde forca, tomba para tras, murcha e afunda na carta
MURCHO=D2(hp=(0,-.02,0),hr=(-34,7,0),sq=(-.135,),bj=(.006,),hd=(1,0,0),jw=(5,),br=(-.034,-.036),ck=(.012,.012),tg=(20,10),cb=(-30,10),fo=(-6,))
DST=curve([(0,'idle'),(3,HIT),(9,{**HIT,'gy':(-4,),'hp':(0,.080,0),'hr':(-14,4,0),'sq':(.020,),'bj':(0,)}),(12,D2(hp=(0,.080,0),hr=(-6,8,0),sq=(-.045,),hd=(-3,0,0),jw=(3,),br=(.006,-.010),ck=(0,.006),cb=(-6,8),tg=(0,8),gy=(-22,))),
 (19,D2(hr=(8,4,0),sq=(.0,),gy=(-155,),cb=(4,14))),(27,D2(hp=(0,.050,0),hr=(-5,-9,0),sq=(-.015,),gy=(-290,),cb=(-4,-16),tg=(0,-10))),(35,D2(hp=(0,.020,0),hr=(6,8,0),sq=(-.010,),gy=(-360,),cb=(8,10),br=(-.014,-.018),ck=(.006,.006))),(41,D2(hp=(0,-.02,0),hr=(9,-5,0),sq=(.030,),hd=(-9,0,0),jw=(8,),gy=(-360,),br=(.012,.012),ck=(0,0),cb=(12,-6),tg=(-6,0),fo=(6,))),
 (50,{**MURCHO,'gy':(-360,),'sq':(-.095,),'hr':(-37,8,0),'jw':(7,)}),(55,{**MURCHO,'gy':(-360,),'hr':(-31,6,0)}),(60,{**MURCHO,'gy':(-360,),'rz':(-.012,)}),(72,{**MURCHO,'gy':(-360,),'sq':(-.150,),'rz':(-.20,)}),(92,{**MURCHO,'gy':(-360,),'sq':(-.165,),'rz':(-1.0,)})])
_x=DST
def DST(t):P=_x(t);salto(P,t,0,9.5,.060);return P
# SUMMON: sobe da carta girando, achatado e de boca fechada; assenta, pula e abre a bocarra numa risada
PK={**BASE,**D2(hr=(4,0,0),sq=(-.085,),hd=(2.5,0,0),jw=(-4,),br=(-.032,-.032),ck=(.014,.014),tg=(3,0),cb=(18,0),fo=(-5,))}
RI=D2(hp=(0,0,0),hr=(-10,0,0),sq=(.045,),bj=(-.004,),hd=(-15,0,0),jw=(11,),br=(.010,.010),ck=(.006,.006),tg=(-8,0),cb=(-14,0),fo=(16,))
SMN=curve([(0,{**PK,'rz':(-1.16,),'gy':(-540,)}),(4,{**PK,'rz':(-1.12,),'gy':(-510,)}),(20,{**PK,'rz':(-.56,),'gy':(-265,)}),(34,{**PK,'rz':(-.07,),'gy':(-42,)}),(40,{**PK,'tg':(-9,0),'rz':(0,),'gy':(0,)}),(45,{**PK,'tg':(-13,0),'rz':(0,),'sq':(-.125,),'hr':(7,0,0),'gy':(0,)}),(51,{**PK,'tg':(-15,0),'rz':(0,),'sq':(-.130,),'hr':(8,0,0),'gy':(0,)}),
 (55,D2(hr=(0,0,0),sq=(.060,),hd=(-6,0,0),jw=(3,),cb=(4,0),fo=(4,))),(59,{**RI,'rz':(0,),'gy':(0,)}),(63,{**RI,'sq':(-.040,),'hr':(-8,0,0)}),(67,{**RI,'sq':(.010,)}),(78,{**RI,'sq':(.006,),'hr':(-8,0,0)}),(86,D2(hr=(2,0,0),sq=(-.018,),hd=(2,0,0),jw=(-2,),br=(0,0),ck=(0,0),tg=(2,0),cb=(4,0),fo=(-1,))),(92,'idle')])
_s=SMN
def SMN(t):
    P=_s(t);salto(P,t,52,62,.090)
    if 65<t<82:k=min(1,(t-65)/3)*min(1,(82-t)/4);P['jw'][0]+=-3.2*k*sin((t-65)*1.25);P['hd'][0]+=2.4*k*sin((t-65)*1.25);P['sq'][0]+=.010*k*sin((t-65)*1.25+.6)   # risada
    return P
BASE0=IDLE(0)
def cola(fn,N,ini,fim):
    d={k:BASE0[k]-np.atleast_1d(A(BASE[k],float)) for k in BASE}
    def g(t):
        P=fn(t);w=(max(0,1-t/8.) if ini else 0)+(max(0,1-(N-t)/8.) if fim else 0)
        for k in d:P[k]=P[k]+d[k]*w
        return P
    return g
def liga(fn,N,alvo):
    d={k:alvo[k]-fn(N)[k] for k in BASE}
    def g(t):
        P=fn(t);w=max(0,1-(N-t)/8.)
        for k in d:P[k]=P[k]+d[k]*w
        return P
    return g
def trava(fn,N,fim=None):   # prende o ponto de apoio: o que escorregar com ele no chao vira correcao do corpo, devolvida no salto seguinte
    fim=N if fim is None else fim;pt=[];ar=[]
    def casca(P):
        Q,X,_=solve(P);p=np.zeros((len(AM),3))
        for i,k in enumerate(CB):p+=AW[:,i,None]*(X[k]+Q[k].apply(AM-H[k]))
        p[:,2]-=X['Root'][2];return p
    for f in range(N+1):P=fn(f);ar.append(float(P['ar'][0])>1e-6);pt.append(casca(P))
    C=np.zeros((N+1,2));f=1
    while f<=N:
        if ar[f] or ar[f-1]:
            a=f-1
            while f<=N and (ar[f] or ar[f-1]):f+=1
            b=f-1
            for g in range(a,b+1):u=(g-a)/max(b-a,1);u=u*u*(3-2*u);C[g]=C[a]*(1-u)
            continue
        c=(pt[f][:,2]<.006)&(pt[f-1][:,2]<.006);d=np.median((pt[f]-pt[f-1])[c,:2],axis=0) if c.sum()>2 and f<=fim else np.zeros(2);C[f]=C[f-1]-d;f+=1
    for g in range(max(0,N-9),N+1):   # termina exatamente na pose final
        if fim==N:C[g]=C[g]*(N-g)/9.
    print('correcao do apoio max',np.abs(C).max(0).round(3),'no fim',C[-1].round(3))
    def g(t):P=fn(t);P['hp'][0]+=np.interp(t,range(N+1),C[:,0]);P['hp'][1]+=np.interp(t,range(N+1),C[:,1]);return P
    return g
ATK,DMG,DST=trava(ATK,NA),trava(DMG,36),trava(DST,92,57)
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(cola(ATK,NA,1,1),NA,False),'Damage':(cola(DMG,36,1,1),36,False),'Defense':(liga(cola(DEF,30,1,0),30,DEFI(0)),30,False),'Destroy':(cola(DST,92,1,0),92,False),'Summon':(cola(SMN,92,0,1),92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
