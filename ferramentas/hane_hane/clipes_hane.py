from math import sin,cos
T0,R0,Y0,S0=AO0
def osc(base,N,br=1.,v=2):   # flutua: sobe e desce, balanca, a onda passa pela gola, o machado vem atrasado e os punhos se ajeitam no cabo
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(x,float)).copy() for k,x in base.items()};S=lambda p,k=1:sin(k*a-p)
        P['hp']+=A([.006*S(.4),.004*S(1.2,v),.015*S(0,v)])*br;P['hr'][1]+=1.6*br*S(.2);P['hr'][0]+=.9*br*S(.9,v)
        P['hd']+=A([1.8*S(.6,v),2.6*S(.5),3.0*S(1.1)])*br;P['ht'][2]+=.005*br*S(.5,v);P['nz']+=A([3.2*S(1.4,v),4.0*S(1.0)])*br;P['ey']+=A([5*S(.9,v),5*S(1.2,v)])*br;P['ck']+=A([.0035*S(.3,v)]*2)*br
        P['go'][0]+=2.5*br*S(.2,v);P['gw'][0]+=2.6*br;P['gp'][0]+=360*t/N*(2 if v==2 else 1)
        P['pA']+=A([5*S(1.0,v),4*S(.6)])*br;P['pB']+=A([5*S(1.5,v),4*S(1.1)])*br;P['pC']+=A([5*S(2.0,v),-4*S(.9)])*br
        P['ax']+=A([.004*S(1.2),0,-.009*S(.9,v)])*br;P['ao']+=A([1.6*S(1.0,v),2.4*S(.9),0,2.5*S(.4)])*br;P['hs']+=A([.004*S(.8,v),.006*S(1.6,v)])*br;P['hg']+=A([4*S(.5),4*S(1.4)])*br
        return P
    return f
IDLE=osc(BASE,120)
# DEFESA: encolhe atras do machado deitado na frente do rosto; a gola fecha como concha
GUARD={**BASE,**D2(hp=(.045,.075,-.030),hr=(-3,0,0),ht=(.045,.02,-.035),hd=(9,14,0),nz=(-10,4),ey=(12,12),ck=(-.004,-.004),go=(16,),pA=(14,-14),pB=(12,14),pC=(14,14),ax=(-.13,-.135,.150),ao=(4,52,0,S0+6),hs=(.0,.03),hg=(0,0))}
DEFI=osc(GUARD,60,.45,1)
DEF=curve([(0,'idle'),(5,D2(hp=(0,-.005,.015),hr=(4,0,0),hd=(-9,-3,0),go=(-9,),pA=(-10,6),pB=(-10,-6),pC=(-10,-6),ax=(.02,-.05,-.02),ao=(T0+6,R0-8,0,S0),nz=(8,0))),
 (10,D2(hp=(.015,.025,.0),hr=(0,0,0),hd=(2,6,0),go=(6,),ax=(.0,-.15,.06),ao=(T0+3,R0+6,0,S0))),(16,{**GUARD,'hp':(.045,.092,-.046),'go':(21,),'hd':(12,15,0)}),(23,GUARD),(30,GUARD)])
# ATAQUE: ergue o machado acima da cabeca (o punho de cima corre para perto da lamina), se arqueia para tras e desce o corte; a lamina de luz sai no q36
FIRE,NA=36,90
WIND=D2(hp=(0,.085,.030),hr=(-7,0,0),ht=(.02,.0,-.02),hd=(-13,6,0),nz=(-12,0),ey=(-8,-8),ck=(.006,.006),go=(-15,),pA=(-16,8),pB=(-16,-8),pC=(-14,-8),ax=(-.02,-.16,.60),ao=(-46,6,0,2),hs=(0,.060),hg=(0,0))
CORTE=D2(hp=(0,-.150,-.035),hr=(9,0,0),ht=(-.01,.02,.02),hd=(13,3,0),nz=(20,0),ey=(10,10),ck=(-.004,-.004),go=(19,),pA=(18,0),pB=(18,0),pC=(16,0),ax=(-.01,-.52,.115),ao=(74,2,0,0),hs=(.02,-.115),hg=(0,0))
ATK=curve([(0,'idle'),(7,D2(hp=(0,-.02,-.030),hr=(3,0,0),hd=(5,0,0),go=(7,),ax=(-.02,-.13,.01),ao=(T0+8,R0-16,0,S0-22),hs=(0,-.02),pA=(6,0),pB=(6,0),pC=(6,0))),
 (15,D2(hp=(0,.030,.010),hr=(-3,0,0),hd=(-6,4,0),nz=(-8,0),go=(-8,),pA=(-8,4),pB=(-8,-4),pC=(-8,-4),ax=(-.03,-.27,.32),ao=(-6,16,0,24),hs=(0,.03))),
 (23,WIND),(28,{**WIND,'hp':(0,.100,.036),'hr':(-10,0,0),'hd':(-17,7,0),'ax':(-.02,-.13,.62),'ao':(-54,6,0,2),'go':(-18,)}),
 (32.5,D2(hp=(0,-.03,.02),hr=(0,0,0),hd=(-4,5,0),go=(0,),ax=(-.015,-.40,.46),ao=(8,4,0,1),hs=(.01,-.02),nz=(-14,0),pA=(-6,4),pB=(-6,-4),pC=(-6,-4))),
 (FIRE,CORTE),(FIRE+4,{**CORTE,'hp':(0,-.162,-.045),'hr':(11,0,0),'ao':(80,2,0,0),'ax':(-.01,-.53,.125),'hd':(16,2,0)}),(FIRE+12,{**CORTE,'hp':(0,-.155,-.038),'ao':(76,2,0,0),'ax':(-.01,-.52,.110),'hd':(10,2,0),'go':(12,),'nz':(4,0),'ey':(0,0)}),
 (FIRE+22,D2(hp=(0,-.120,-.028),hr=(6,0,0),hd=(2,2,0),ax=(-.01,-.47,.105),ao=(64,4,0,6),go=(4,),nz=(0,0),pA=(4,0),pB=(4,0),pC=(4,0),hs=(.01,-.06))),
 (FIRE+34,D2(hp=(0,-.030,.012),hr=(-1,0,0),ht=(0,0,0),hd=(-4,0,0),ax=(-.01,-.23,.05),ao=(26,24,0,44),go=(-4,),hs=(0,-.01),ck=(0,0),pA=(-3,0),pB=(-3,0),pC=(-3,0))),(FIRE+45,D2(hp=(0,.004,.004),hr=(0,0,0),hd=(1,0,0),ax=(0,-.03,.0),ao=(T0+3,R0-3,0,S0-5),go=(1,),hs=(0,0),pA=(0,0),pB=(0,0),pC=(0,0))),(NA,'idle')])
# DANO: pancada no primeiro quadro; cabeca vira para tras, o machado e jogado de lado
HIT=D2(hp=(.01,.065,.020),hr=(-10,6,6),ht=(-.02,.03,.01),hd=(-20,-8,12),nz=(-26,12),ey=(-14,-6),ck=(.006,-.004),go=(-16,),pA=(-22,8),pB=(-22,-10),pC=(-20,-6),ax=(.055,-.11,-.02),ao=(T0+16,R0+22,-10,S0-12),hs=(-.0,.045),hg=(12,-14))
DMG=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(.012,.100,.026),'hr':(-13,8,8),'hd':(-23,-10,14),'go':(-8,)}),(15,D2(hp=(-.006,.050,-.022),hr=(7,-5,-3),ht=(0,.0,0),hd=(10,6,-6),nz=(14,-6),ey=(8,8),ck=(0,0),go=(9,),pA=(10,-4),pB=(10,4),pC=(8,4),ax=(.015,-.08,-.02),ao=(T0+4,R0-9,2,S0),hs=(0,.0),hg=(-5,5))),
 (23,D2(hp=(.003,.016,.010),hr=(-3,2,1),hd=(-4,-2,2),nz=(-5,3),ey=(0,0),go=(-3,),pA=(-3,0),pB=(-3,0),pC=(-3,0),ax=(0,-.02,.0),ao=(T0,R0+4,0,S0),hg=(0,0))),(30,D2(hp=(0,.0,-.004),hr=(1,0,0),hd=(1,0,0),go=(1,),nz=(1,0),ax=(0,0,0),ao=AO0,pA=(0,0),pB=(0,0),pC=(0,0))),(36,'idle')])
# DESTROY: pancada, perde a forca que o segura no ar, gira tonto, cai de costas na gola, o machado tomba na frente e tudo afunda
CHAO_=D2(hp=(.05,.045,-.335),hr=(0,0,0),ht=(.06,.045,-.224),hd=(-86,0,-8),nz=(-16,10),ey=(6,6),ck=(-.004,-.004),go=(8,),pA=(26,0),pB=(10,0),pC=(16,0),ax=(-.02,-.21,.099),ao=(4,88,0,13),hs=(0,.03),hg=(0,0))
DST=curve([(0,'idle'),(3,HIT),(9,{**HIT,'hp':(.012,.090,.035),'hr':(-12,8,8),'go':(-9,)}),(17,D2(hp=(-.03,.03,.0),hr=(8,-11,-8),ht=(0,.0,0),hd=(12,-10,-14),nz=(14,-10),ey=(8,2),ck=(0,0),go=(8,),pA=(8,-6),pB=(8,6),pC=(8,6),ax=(-.01,-.11,-.03),ao=(T0+6,R0-16,4,S0-10),hs=(0,.0),hg=(0,0))),
 (26,D2(hp=(.035,.035,.035),hr=(-5,11,8),hd=(-14,12,12),nz=(-12,10),go=(-10,),pA=(-10,5),pB=(-10,-5),pC=(-10,-5),ax=(.02,-.14,.02),ao=(T0+4,R0+18,-4,S0-6),hs=(0,.02))),
 (34,D2(hp=(.03,.02,.045),hr=(-6,-3,0),hd=(-24,-2,-4),nz=(-18,0),ey=(-10,-10),go=(-16,),pA=(-18,0),pB=(-18,0),pC=(-18,0),ax=(-.01,-.18,.06),ao=(-6,R0+20,0,S0-30))),
 (45,{**CHAO_}),(49,{**CHAO_,'hp':(.05,.045,-.318),'hd':(-80,0,-8),'go':(5,),'ax':(-.02,-.21,.128),'nz':(6,10)}),(54,CHAO_),(58,{**CHAO_,'rz':(-.012,)}),(72,{**CHAO_,'rz':(-.13,),'hd':(-86,3,-8)}),(96,{**CHAO_,'rz':(-.42,),'hd':(-86,5,-8)})])
# SUMMON: sobe da carta fechado na gola, com o machado em pe na frente, girando; roda o machado como bastao, crava a pose e ri
PK={**BASE,**D2(hp=(.05,.02,-.02),hr=(4,0,0),ht=(.06,.0,-.01),hd=(12,12,0),nz=(-8,0),ey=(10,10),go=(26,),pA=(26,-22),pB=(24,26),pC=(24,24),ax=(-.02,-.17,.100),ao=(3,4,0,S0),hs=(0,.03))}
POSE=D2(hp=(.0,-.03,.045),hr=(-5,0,0),ht=(-.02,.0,.02),hd=(-15,-6,4),nz=(-12,0),ey=(-9,-9),ck=(.007,.007),go=(-17,),pA=(-14,6),pB=(-14,-8),pC=(-14,-6),ax=(.08,-.08,.06),ao=(T0-8,R0-17,0,S0+6),hs=(0,.045))
SMN=curve([(0,{**PK,'rz':(-1.12,),'gy':(-360,)}),(4,{**PK,'rz':(-1.09,),'gy':(-342,)}),(20,{**PK,'rz':(-.56,),'gy':(-178,)}),(34,{**PK,'rz':(-.07,),'gy':(-28,)}),(40,{**PK,'rz':(0,),'gy':(0,)}),(46,{**PK,'rz':(0,),'gy':(0,),'hp':(.05,.02,-.065),'go':(31,),'hd':(15,12,0),'ao':(5,-14,0,S0),'ax':(-.01,-.18,.165)}),
 (52,D2(hp=(.02,-.01,.02),hr=(0,0,0),ht=(.02,.0,.0),hd=(-2,2,0),go=(4,),pA=(4,0),pB=(4,0),pC=(4,0),ax=(.03,-.27,.20),ao=(4,150,0,S0),hs=(0,.0),nz=(8,0))),(60,{**POSE,'ao':(T0-6,360+R0-24,0,S0+6),'ax':(.08,-.11,.06),'rz':(0,),'gy':(0,)}),
 (64,{**POSE,'ao':(T0-8,360+R0-12,0,S0+6),'hd':(-19,-6,4)}),(76,{**POSE,'ao':(T0-8,360+R0-17,0,S0+6),'hd':(-13,-4,3)}),(85,D2(hp=(0,.0,-.006),hr=(1,0,0),ht=(0,0,0),hd=(2,0,0),nz=(2,0),ey=(0,0),ck=(0,0),go=(2,),pA=(1,0),pB=(1,0),pC=(1,0),ax=(0,-.01,-.004),ao=(T0,360+R0+2,0,S0),hs=(0,0))),(92,{**{k:BASE[k] for k in BASE},'ao':(T0,360+R0,0,S0)})])
_s=SMN
def SMN(t):
    P=_s(t)
    if 62<t<82:k=min(1,(t-62)/3)*min(1,(82-t)/4);w=(t-62)*1.25;P['hd'][0]+=3.4*k*sin(w);P['ht'][2]+=.008*k*sin(w+.6);P['ck']+=.004*k*sin(w);P['go'][0]+=3*k*sin(w+.5);P['nz'][0]+=6*k*sin(w-.8)   # risada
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
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(cola(ATK,NA,1,1),NA,False),'Damage':(cola(DMG,36,1,1),36,False),'Defense':(liga(cola(DEF,30,1,0),30,DEFI(0)),30,False),'Destroy':(cola(DST,96,1,0),96,False),'Summon':(cola(SMN,92,0,1),92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
