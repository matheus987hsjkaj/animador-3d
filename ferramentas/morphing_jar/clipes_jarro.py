# Morphing Jar: os 7 clipes. O pote apoia no aro; o rosto afunda na boca escura e salta para fora
def salto(P,t,t0,t1,h):
    if t0<t<t1:u=(t-t0)/(t1-t0);P['ar'][0]+=h*4*u*(1-u)
sm=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(max((t-a)/(b-a),0.),1.))
jan=lambda t,a,b,c,d:sm(t,a,b)*(1-sm(t,c,d))   # sobe de a a b, segura, desce de c a d
FECHA=A([55.,42.,.05])                      # palpebras coladas: cima, baixo, iris recolhida
def pisca(P,t,t0,ab=2.,seg=1.,forca=1.):    # fecha em ab quadros, segura, abre no dobro
    k=forca*jan(t,t0,t0+ab,t0+ab+seg,t0+ab+seg+2*ab)
    for c,v in zip(('lt','lb','ip'),FECHA):P[c][0]=P[c][0]*(1-k)+v*k
BASE.update(nk=(12,0,0),fc=(.022,),fa=(3,0,0),ey=(4,0),ir=(10,0));curve=fcurva(BASE)
def osc(base,N,br=1.,voltas=2):   # respira: o barro incha e achata, o pescoco balanca devagar, o rosto sobe e desce atrasado
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p,k=1:sin(k*a-p)
        P['sq'][0]+=.0075*br*S(0,voltas);P['bj'][0]+=.004*br*S(.5,voltas);P['nk']+=A([1.6*S(.7,voltas),2.6*S(0),1.2*S(.6)])*br;P['fc'][0]+=.008*br*S(1.1,voltas);P['fa'][1]+=1.6*br*S(.9);P['op'][0]+=.0022*br*S(.3,voltas);P['ov'][0]+=.003*br*S(.9);return P
    return f
_i=osc(BASE,120)
def IDLE(t):   # olha para um lado, pisca, olha para o outro, encara
    P=_i(t);e=jan(t,14,20,42,48);d=jan(t,62,68,92,98);P['ir'][1]+=-17*e+17*d;P['ir'][0]+=3*e+2*d;P['ey'][1]+=-4*e+4*d;P['fa'][1]+=-2*e+2*d;P['lb'][0]+=7*(e+d);P['lt'][0]+=6*(e+d);P['jw'][0]+=2.2*jan(t,98,103,110,116);pisca(P,t,51.);pisca(P,t,104.);return P
# DEFESA: assusta e estica; depois achata, aperta a boca do pote e esconde o rosto la dentro, so o olho espiando
GUARD={**BASE,**D2(hp=(0,.030,0),sq=(-.072,),bj=(.006,),nk=(-1,0,0),op=(-.022,),fc=(-.062,),fa=(9,0,0),ey=(6,0),ir=(17,0),lt=(17,),lb=(13,))}
_g=osc(GUARD,60,.5,1)
def DEFI(t):P=_g(t);P['ir'][1]+=9*sin(2*pi*t/60);return P
DEF=curve([(0,'idle'),(5,D2(hp=(0,.004,0),sq=(.050,),nk=(4,0,0),fc=(.055,),op=(.008,),lt=(-6,),lb=(-6,),jw=(7,),ir=(6,0))),(9,D2(hp=(0,.022,0),sq=(.012,),fc=(-.005,),lt=(10,),lb=(8,),jw=(0,))),(15,{**GUARD,'sq':(-.098,),'fc':(-.078,),'op':(-.028,),'lt':(28,),'lb':(22,)}),(22,GUARD),(30,GUARD)])
_f=DEF
def DEF(t):P=_f(t);salto(P,t,5.5,13.5,.035);return P
# ATAQUE (anime, episodio 37): o pote sai da carta, voa para o meio dos inimigos e explode; o estouro o joga de volta numa cambalhota
SAL,FIRE,REB,CAI,NA=31,39,42,63,96;YA,ZA=-1.80,.52;AR0=A([0,0,0.])
CHEIO=D2(hp=(0,.050,0),hr=(-9,0,0),sq=(-.022,),bj=(.026,),nk=(10,0,0),op=(.014,),fc=(.030,),fa=(0,0,0),jw=(12,),tu=(2,),ey=(2,0),ir=(12,0),lt=(20,),lb=(14,))
BOTE=D2(hr=(66,0,0),sq=(.050,),bj=(-.010,),nk=(6,0,0),op=(.022,),fc=(.095,),fa=(-4,0,0),jw=(27,),tu=(6,),ey=(4,0),ir=(14,0),lt=(-6,),lb=(-6,))
ATK=curve([(0,'idle'),(8,D2(hp=(0,.012,0),hr=(3,0,0),sq=(-.066,),bj=(.004,),nk=(6,0,0),op=(-.016,),fc=(-.050,),fa=(5,0,0),jw=(0,),ir=(15,0),lt=(22,),lb=(16,))),(16,{**CHEIO,'hp':(0,.030,0),'hr':(-4,0,0),'bj':(.016,),'fc':(.004,),'jw':(6,)}),(24,CHEIO),
 (28,{**CHEIO,'hp':(0,.056,0),'hr':(-13,0,0),'nk':(3,0,0),'sq':(-.056,),'bj':(.024,),'fc':(-.010,),'jw':(5,),'lt':(30,),'lb':(22,)}),(SAL,D2(hp=(0,.0,0),hr=(12,0,0),sq=(.085,),bj=(-.012,),nk=(10,0,0),op=(.006,),fc=(.045,),jw=(12,),tu=(2,),lt=(4,),lb=(4,))),(FIRE-4,{**BOTE,'hr':(44,0,0)}),(FIRE,BOTE),(FIRE+1,{**BOTE,'sq':(-.060,),'bj':(.030,)}),(REB,{**BOTE,'hr':(62,0,0),'sq':(.030,),'bj':(.020,),'fc':(.080,),'jw':(20,)}),
 (48,D2(hp=(0,0,0),hr=(30,0,0),sq=(.030,),bj=(0,),nk=(4,0,0),op=(.004,),fc=(.050,),fa=(0,0,0),jw=(12,),tu=(0,),ir=(0,0),lt=(-6,),lb=(-6,))),(56,D2(hr=(8,0,0),sq=(.010,),fc=(.030,),jw=(6,),nk=(8,0,0),lt=(0,),lb=(0,))),(CAI,D2(hr=(0,0,0),sq=(.040,),nk=(6,0,0),fc=(.045,),jw=(8,))),
 (CAI+3,D2(sq=(-.078,),bj=(.008,),nk=(13,0,0),fc=(-.030,),fa=(4,0,0),jw=(0,),lt=(42,),lb=(32,),ip=(.03,),op=(-.006,))),(CAI+8,D2(sq=(.038,),bj=(0,),nk=(9,0,0),fc=(.045,),jw=(5,),lt=(4,),lb=(4,),ip=(0,),op=(.004,))),(CAI+12,D2(sq=(-.034,),nk=(13,0,0),fc=(.012,),jw=(0,),lt=(12,),lb=(9,))),(CAI+18,D2(sq=(.012,),nk=(12,0,0),fc=(.036,),jw=(9,),tu=(2,),lt=(15,),lb=(17,),ir=(11,0))),(CAI+25,D2(sq=(0,),fc=(.030,),jw=(6,),tu=(1,),lt=(12,),lb=(14,),ir=(11,0))),(NA,'idle')])
_a=ATK;_zc={}
def centro(t):   # altura do centro quando o pote esta no chao nessa pose
    if t not in _zc:P=_a(t);P['ar'][0]=0;_zc[t]=float(solve(P)[1]['Hips'][2])
    return _zc[t]
def ATK(t):
    P=_a(t)
    if 10<t<30:k=min(1,(t-10)/10)*min(1,(30-t)/3);P['wa'][0]+=1.5*k;P['wp'][0]+=t*71;P['nk'][1]+=1.8*k*sin(t*2.6);P['ov'][0]+=.007*k*sin(t*2.1)   # treme enchendo
    if SAL<t<CAI:
        P['ar'][0]=.01
        if t<=FIRE:u=(t-SAL)/(FIRE-SAL);y=P['hp'][1]*(1-u)+YA*u**1.15;z=centro(SAL)*(1-u)+ZA*u+.17*4*u*(1-u)
        elif t<REB:y,z=YA+.012*(t-FIRE),ZA+.010*(t-FIRE)
        else:u=(t-REB)/(CAI-REB);y0=YA+.012*(REB-FIRE);y=y0*(1-u)**1.12;z=(ZA+.03)*(1-u)+centro(CAI)*u+.50*4*u*(1-u);P['hr'][0]-=360*(u**.92)
        P['hp'][1]=y;P['cz']=z
    if t>=CAI-.001:P['hp'][1]=0*P['hp'][1]
    salto(P,t,CAI+4,CAI+11,.050)
    if t>CAI+10:k=max(0,1-(t-CAI-10)/17.)**1.4*sm(t,CAI+10,CAI+13);P['wa'][0]+=6.*k;P['wp'][0]+=(t-CAI-10)*47;P['ir'][0]+=9*k*sin((t-CAI)*.95);P['ir'][1]+=16*k*cos((t-CAI)*.95)   # bamboleia no aro ate parar, zonzo
    if CAI+17<t<NA-6:k=min(1,(t-CAI-17)/3)*min(1,(NA-6-t)/4);P['jw'][0]+=3.2*k*sin((t-CAI)*1.35);P['fc'][0]+=.006*k*sin((t-CAI)*1.35)   # risadinha
    return P
# DAMAGE: leva a pancada, sobe no aro de tras, o olho pula para fora, volta e balanca ate parar
HIT=D2(hp=(0,.060,0),hr=(-19,3,0),sq=(-.040,),bj=(.006,),nk=(-6,4,0),op=(.012,),fc=(.088,),fa=(-6,0,0),jw=(17,),tu=(4,),ey=(-7,3),ir=(-8,5),lt=(-9,),lb=(-9,))
DMG=curve([(0,'idle'),(3,HIT),(6,{**HIT,'hp':(0,.085,0),'hr':(-23,4,0),'sq':(.018,),'nk':(-9,5,0),'fc':(.070,)}),(10,D2(hp=(0,.055,0),hr=(-13,2,0),sq=(-.020,),nk=(4,0,0),fc=(-.020,),fa=(4,0,0),jw=(4,),tu=(0,),ey=(4,0),ir=(8,-6),lt=(38,),lb=(28,),ip=(.02,),op=(0,))),(15,D2(hr=(8,-1,0),sq=(-.034,),nk=(19,-3,0),fc=(.0,),jw=(0,),lt=(30,),lb=(22,),ip=(0,),hp=(0,.050,0))),(20,D2(hr=(-4.5,1,0),sq=(.010,),nk=(9,2,0),fc=(.030,),lt=(12,),lb=(9,),hp=(0,.040,0))),(26,D2(hr=(1.8,0,0),sq=(-.014,),nk=(13,-1,0),fc=(.018,),hp=(0,.0,0),lt=(9,),lb=(8,))),(31,D2(hr=(0,0,0),sq=(.004,),lt=(3,),lb=(3,))),(36,'idle')])
_d=DMG
def DMG(t):P=_d(t);salto(P,t,0,8.5,.060);salto(P,t,20.5,27.5,.028);return P
# DESTROY: pancada, bamboleia no aro como moeda cada vez mais inclinado, tomba de boca para a frente, o olho revira e fecha, afunda na carta
ND=96;CAIDO=D2(hr=(80,0,0),sq=(-.018,),bj=(0,),nk=(7,0,0),op=(0,),fc=(.030,),fa=(3,4,0),jw=(9,),tu=(0,),ey=(3,0),ir=(-16,6),lt=(24,),lb=(8,),wa=(0,))
DST=curve([(0,'idle'),(3,HIT),(6,{**HIT,'hp':(0,.150,0),'hr':(-24,4,0),'sq':(.018,),'nk':(-9,5,0),'fc':(.070,)}),(11,D2(hp=(0,.250,0),hr=(-4,0,0),sq=(-.045,),nk=(10,0,0),fc=(-.015,),fa=(2,0,0),jw=(3,),tu=(0,),op=(0,),ey=(3,0),ir=(6,0),lt=(20,),lb=(14,))),(17,D2(hr=(0,0,0),sq=(.012,),fc=(.030,),lt=(2,),lb=(2,),ir=(4,0),jw=(6,))),(38,D2(sq=(.012,),fc=(.040,),nk=(10,0,0),jw=(10,),lt=(6,),lb=(4,),hr=(0,0,0))),(44,D2(hr=(9,0,0),sq=(.026,),fc=(.055,),jw=(14,),nk=(6,0,0),lt=(-8,),lb=(-8,),ir=(9,0))),(48,D2(hr=(22,0,0),jw=(16,),nk=(4,0,0))),(54,{**CAIDO,'fc':(.055,),'jw':(15,),'lt':(-6,),'lb':(-6,),'ir':(12,0),'sq':(.010,)}),(56,{**CAIDO,'sq':(-.040,),'nk':(14,0,0),'lt':(30,),'lb':(20,),'ir':(4,3)}),(60,{**CAIDO,'hr':(76,2,0),'lt':(10,)}),(64,{**CAIDO,'hr':(82,2,0),'rz':(-.015,)}),(76,{**CAIDO,'hr':(92,3,0),'rz':(-.36,),'lt':(38,),'lb':(24,),'ip':(.02,),'fc':(.0,),'jw':(3,)}),(ND,{**CAIDO,'hr':(104,4,0),'rz':(-1.12,),'lt':(55,),'lb':(42,),'ip':(.05,),'fc':(-.03,),'jw':(0,)})])
_x=DST
def DST(t):
    P=_x(t);salto(P,t,0,10,.070)
    if t>13:k=sm(t,13,20)*(1-sm(t,40,46));P['wa'][0]+=(5.5+7.5*min(1,(t-13)/26.))*k;u=t-13;P['wp'][0]+=-(26*u+.36*u*u)-20;P['ir'][0]+=10*k*sin(u*.62);P['ir'][1]+=17*k*cos(u*.62);P['nk'][0]+=-3*k*cos(np.radians(P['wp'][0]));P['nk'][1]+=3*k*sin(np.radians(P['wp'][0]))
    return P
# SUMMON: sobe girando com o rosto no fundo e o olho fechado; assenta, o olho abre no escuro e espia, e ele salta para fora numa gargalhada
PK={**BASE,**D2(sq=(-.030,),bj=(-.004,),nk=(0,0,0),op=(-.022,),fc=(-.092,),fa=(6,0,0),ey=(4,0),ir=(10,0),lt=(55,),lb=(42,),ip=(.05,))}
RI=D2(hr=(-5,0,0),sq=(.048,),bj=(-.002,),nk=(8,0,0),op=(.014,),fc=(.088,),fa=(2,0,0),jw=(23,),tu=(5,),ey=(3,0),ir=(12,0),lt=(-5,),lb=(4,),ip=(0,))
SMN=curve([(0,{**PK,'rz':(-.74,),'gy':(-540,)}),(5,{**PK,'rz':(-.68,),'gy':(-500,)}),(20,{**PK,'rz':(-.36,),'gy':(-262,)}),(34,{**PK,'rz':(-.045,),'gy':(-42,)}),(40,{**PK,'rz':(0,),'gy':(0,)}),(43,{**PK,'rz':(0,),'gy':(0,),'sq':(-.060,)}),(46,{**PK,'lt':(14,),'lb':(10,),'ip':(0,),'ir':(16,-17),'sq':(-.050,)}),(49,{**PK,'lt':(12,),'lb':(9,),'ip':(0,),'ir':(16,-17),'sq':(-.060,)}),(52,{**PK,'lt':(16,),'lb':(12,),'ip':(0,),'ir':(16,15),'sq':(-.088,),'bj':(.006,)}),(54,{**PK,'lt':(20,),'lb':(14,),'ip':(0,),'ir':(15,4),'sq':(-.092,),'bj':(.006,)}),
 (57,D2(sq=(.075,),bj=(-.006,),nk=(5,0,0),op=(.006,),fc=(.060,),fa=(0,0,0),jw=(12,),tu=(2,),lt=(-8,),lb=(-6,),ir=(11,0))),(60,RI),(63,{**RI,'sq':(-.040,),'hr':(-3,0,0)}),(67,{**RI,'sq':(.012,)}),(78,{**RI,'sq':(.004,),'hr':(-3,0,0),'fc':(.080,)}),(86,D2(hr=(0,0,0),sq=(-.014,),op=(0,),fc=(.012,),jw=(0,),tu=(0,),lt=(8,),lb=(8,),nk=(14,0,0))),(92,'idle')])
_s=SMN
def SMN(t):
    P=_s(t);salto(P,t,55,62.5,.085)
    if 62<t<83:k=min(1,(t-62)/3)*min(1,(83-t)/4);w=sin((t-62)*1.25);P['jw'][0]+=-5.*k*w;P['fc'][0]+=-.010*k*w;P['sq'][0]+=.011*k*sin((t-62)*1.25+.6);P['nk'][1]+=3.*k*sin((t-62)*.62);P['lb'][0]+=9*k;P['lt'][0]+=5*k   # gargalhada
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
    ult=fim is None;fim=N if ult else fim;pt=[];ar=[]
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
        d=np.zeros(2);a=pt[f-1];ns=8 if max(float(fn(f)['wa'][0]),float(fn(f-1)['wa'][0]))>.3 else 1   # no bamboleio o ponto de apoio corre pelo aro: soma o deslize em passos curtos
        for j in range(1,ns+1 if f<=fim else 1):
            b_=pt[f] if j==ns else casca(fn(f-1+j/ns));lz=.006 if ns==1 else .0025;c=(b_[:,2]<lz)&(a[:,2]<lz)
            if c.sum()>(2 if ns==1 else 0):d+=np.median((b_-a)[c,:2],axis=0)
            a=b_
        C[f]=C[f-1]-d;f+=1
    if ult:
        for g in range(max(0,N-9),N+1):C[g]=C[g]*(N-g)/9.   # termina exatamente na pose final
    print('correcao do apoio max',np.abs(C).max(0).round(3),'no fim',C[-1].round(3))
    def g(t):P=fn(t);P['hp'][0]+=np.interp(t,range(N+1),C[:,0]);P['hp'][1]+=np.interp(t,range(N+1),C[:,1]);return P
    return g
ATK,DMG,DST=trava(ATK,NA),trava(DMG,36),trava(DST,ND,64)
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(cola(ATK,NA,1,1),NA,False),'Damage':(cola(DMG,36,1,1),36,False),'Defense':(liga(cola(DEF,30,1,0),30,DEFI(0)),30,False),'Destroy':(cola(DST,ND,1,0),ND,False),'Summon':(cola(SMN,92,0,1),92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
