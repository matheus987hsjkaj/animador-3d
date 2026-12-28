from math import sin,cos,tanh
def V(a,b):return tuple(A(a,float)+A(b,float))
WLr=lambda *d:V(WL0,d)
WRr=lambda *d:V(WR0,d)
AWr=lambda *d:V(AW0,d)
def pulo(P,t,t0,t1,h,pes='LR',corpo=1.):  # salto: corpo e pes saem do chao juntos, os pes um pouco menos
    if t0<t<t1:
        u=(t-t0)/(t1-t0);k=4*u*(1-u);P['hp'][2]+=h*k*corpo
        for s in pes:P['f'+s][2]+=h*k*.92
def osc(base,N,br=1.,voltas=2):  # balanco de pendulo: inclina para um lado, segura, inclina para o outro
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};tk=lambda p:tanh(1.7*sin(voltas*a-p))/tanh(1.7);S=lambda p:sin(a*voltas-p);S2=lambda p:cos(2*voltas*a-p)
        P['hr'][1]+=2.2*br*tk(0);P['hp'][0]+=.004*br*tk(0);P['hp'][2]+=-.004*br*(1+S2(0))+.0;P['hr'][2]+=1.6*br*sin(a);P['ch'][1]+=-1.*br*tk(.35);P['hd'][1]+=-5.*br*tk(.6)
        P['wR']+=A([0,-.004*S(.4),.007*S(.7)])*br;P['aw'][1]+=3.*br*tk(.5);P['aw'][0]+=2.*br*S(.9);P['wL']+=A([.004*S(.5),.006*S(.5),.006*S(1.)])*br;P['gL'][0]+=4.*br*S(1.2);P['ca'][0]+=2.5*br*S(1.1);P['cg'][0]+=1.*br*S(.8)
        return P
    return f
IDLE=osc(BASE,120)
def pz(P):return {k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**P}.items()}
# DEFESA: agacha, cruza o cajado na frente do mostrador, mao esquerda espalmada atras dele, capa fecha
GUARD={**BASE,**D2(hp=(0,.015,-.026),hr=(7,0,0),ch=(3,0,0),hd=(4,0,0),fL=(.012,0,0),fR=(-.012,0,0),wR=(-.235,-.205,.480),eR=(-.9,.1,-.35),aw=(8,38,0),wL=(.268,-.150,.545),eL=(.92,.1,-.3),gL=(0,0,0),shr=(-3,-3),ca=(-6,26))}
DEFI=osc(GUARD,60,.45,1)
DEF=curve([(0,'idle'),(5,D2(hp=(0,.006,.004),hr=(-4,0,0),ch=(-2,0,0),hd=(-4,0,0),wR=WRr(-.02,.0,.03),aw=AWr(-6,-6,0),wL=WLr(.02,.0,.03),ca=(8,-6))),(15,{**GUARD,'hp':(0,.018,-.034),'hr':(9,0,0)}),(22,GUARD),(30,GUARD)])
_f=DEF
def DEF(t):P=_f(t);pulo(P,t,7,14,.028);return P
# ATAQUE: agacha, ergue o cajado enquanto a luz junta na ponta, toma impulso para tras, salta para a frente e aponta; a esfera sai no pouso
FIRE=34
ALTO=D2(hp=(0,.020,.0),hr=(-5,-3,-10),ch=(-3,0,-3),hd=(-6,0,0),wR=(-.400,-.105,.770),eR=(-.75,.1,-.65),aw=(-8,-4,-4),wL=(.415,-.060,.560),eL=(.75,.5,-.35),gL=(-10,0,0),shr=(3,7),ca=(14,-8))
APONTA=D2(hp=(0,-.105,-.022),hr=(9,2,12),ch=(4,0,5),hd=(5,0,0),fL=(0,-.072,0),fR=(0,-.118,0),fLr=(0,8),fRr=(0,8),wR=(-.255,-.280,.590),eR=(-.85,.1,-.5),aw=(76,0,0),wL=(.430,-.035,.590),eL=(.75,.45,-.35),gL=(6,0,0),shr=(2,-4),ca=(16,-14))
ATK=curve([(0,'idle'),
 (6,D2(hp=(0,.004,-.030),hr=(6,0,4),ch=(3,0,0),hd=(5,0,0),wR=WRr(0,-.02,-.02),aw=AWr(10,0,0),wL=WLr(-.005,-.01,-.01),shr=(-2,-2),ca=(-8,4))),
 (15,ALTO),(22,{**ALTO,'hp':(0,.045,-.004),'fL':(0,.014,0),'fR':(0,.050,0),'fLr':(0,-6),'fRr':(0,-6),'aw':(-16,-6,-4)}),
 (28,D2(hp=(0,.090,-.030),hr=(-8,-3,-15),ch=(-5,0,-5),hd=(-7,0,0),fL=(0,.036,0),fR=(0,.092,0),fLr=(0,-9),fRr=(0,-9),wR=(-.400,-.050,.760),aw=(-26,-8,-6),shr=(2,7),ca=(10,4))),
 (31,D2(hp=(0,.0,.0),hr=(2,0,-2),ch=(0,0,0),hd=(0,0,0),fL=(0,-.010,0),fR=(0,-.010,0),fLr=(0,0),fRr=(0,0),wR=(-.370,-.200,.730),aw=(22,-5,-2),ca=(16,-18))),
 (FIRE,APONTA),(FIRE+3,{**APONTA,'hp':(0,-.098,-.034),'hr':(5,2,12),'wR':(-.265,-.252,.605),'aw':(68,0,0)}),(FIRE+8,APONTA),(FIRE+22,{**APONTA,'hp':(0,-.102,-.018),'hr':(8,1,11)}),
 (FIRE+28,D2(hp=(0,-.090,-.028),hr=(5,0,6),ch=(2,0,2),hd=(3,0,0),wR=(-.290,-.235,.580),aw=(44,2,0),wL=(.385,-.010,.520),shr=(0,0),ca=(4,0))),
 (FIRE+38,D2(hp=(0,.002,-.022),hr=(3,0,0),ch=(1,0,0),hd=(2,0,0),fL=(0,0,0),fR=(0,0,0),fLr=(0,0),fRr=(0,0),wR=WRr(0,-.006,-.006),eR=ER0,aw=AWr(4,0,0),wL=WLr(0,0,-.004),eL=EL0,gL=(0,0,0),ca=(-4,2))),(84,'idle')])
_a=ATK
def ATK(t):P=_a(t);pulo(P,t,15,22,.035);pulo(P,t,22,28,.030);pulo(P,t,28.5,FIRE,.085);pulo(P,t,FIRE+28,FIRE+37,.050);return P
# DANO: tranco no primeiro quadro, salta para tras, balanca como joao-bobo e volta
HIT=D2(hp=(0,.060,.012),hr=(-13,5,-9),ch=(-5,2,-4),hd=(-12,6,0),fL=(0,.016,.010),fR=(0,.050,.010),wR=(-.350,-.060,.600),eR=(-.85,.1,-.5),aw=(-18,-16,0),wL=(.395,-.040,.560),eL=(.7,.6,-.3),gL=(-14,0,0),shr=(5,5),ca=(16,-14),cg=(-4,))
DMG=curve([(0,'idle'),(3,HIT),(8,D2(hp=(0,.092,-.006),hr=(-9,6,-10),fL=(0,.060,0),fR=(0,.090,0),wR=(-.345,-.075,.570),aw=(-12,-10,0),wL=(.385,-.02,.54),ca=(10,-6))),
 (15,D2(hp=(0,.072,-.018),hr=(9,-5,2),ch=(3,-1,0),hd=(4,-3,0),wR=WRr(-.015,-.03,-.01),aw=AWr(14,6,0),wL=WLr(.045,-.045,.02),gL=(0,0,0),shr=(-1,-1),ca=(-2,2),cg=(2,))),
 (22,D2(hp=(0,.050,-.006),hr=(-3,3,0),ch=(-1,0,0),hd=(-3,2,0),fL=(0,.060,0),fR=(0,.090,0),wR=WRr(0,0,.01),aw=AWr(-4,-3,0),wL=WLr(0,0,.01),ca=(3,0))),
 (29,D2(hp=(0,.006,-.014),hr=(2,-1,0),ch=(1,0,0),hd=(2,0,0),fL=(0,0,0),fR=(0,0,0),wR=WR0,eR=ER0,aw=AWr(2,0,0),wL=WL0,eL=EL0,gL=(0,0,0),shr=(0,0),ca=(-2,0),cg=(0,))),(36,'idle')])
_d=DMG
def DMG(t):P=_d(t);pulo(P,t,0,8,.030);pulo(P,t,22,29,.024);return P
# DESTROY: golpe, roda tonto como piao que perde forca, cai de cara com os bracos abertos e afunda na carta
TONTO=D2(hr=(5,7,0),ch=(2,3,0),hd=(4,10,0),wR=(-.390,-.150,.620),eR=(-.8,.2,-.5),aw=(12,-34,0),wL=(.420,-.060,.610),eL=(.7,.5,-.4),gL=(0,0,0),shr=(3,3),ca=(16,-12))
CAIDO=D2(hp=(0,-.060,-.018),hr=(82,0,0),ch=(2,0,0),hd=(-4,0,0),lf=(1,),fLr=(14,0),fRr=(14,0),wR=(-.445,-.002,.715),eR=(-.8,.1,-.5),aw=(88,-46,0),wL=(.440,-.050,.665),eL=(.8,.4,-.45),gL=(0,0,0),shr=(0,0),ca=(8,-12),cg=(3,))
DST=curve([(0,'idle'),(3,HIT),(9,D2(hp=(0,.080,-.010),hr=(-6,-6,-4),ch=(-2,-2,0),fL=(0,.060,0),fR=(0,.060,0),wR=(-.380,-.08,.60),aw=(-6,-20,0),ca=(12,-6),gy=(0,))),(10,D2(gy=(0,))),
 (14,{**TONTO,'hp':(.010,.060,-.004),'gy':(-70,)}),(24,{**TONTO,'hp':(-.012,.060,-.010),'hr':(-4,-8,0),'gy':(-255,)}),(34,{**TONTO,'hp':(.012,.055,-.012),'hr':(4,8,0),'gy':(-360,)}),
 (39,{**TONTO,'hp':(0,.050,-.012),'hr':(-7,-3,0),'gy':(-360,),'ca':(8,0),'lf':(0,)}),(43,{**CAIDO,'hp':(0,.040,.015),'hr':(16,0,0),'fLr':(2,0),'fRr':(2,0),'aw':(20,-40,0),'gy':(-360,),'lf':(.3,),'wR':(-.415,-.05,.68),'wL':(.43,-.03,.65)}),
 (49,{**CAIDO,'gy':(-360,)}),(52,{**CAIDO,'hp':(0,-.060,.000),'hr':(78,0,0),'gy':(-360,)}),(55,{**CAIDO,'gy':(-360,)}),(60,{**CAIDO,'gy':(-360,),'rz':(-.01,)}),(74,{**CAIDO,'gy':(-360,),'rz':(-.18,)}),(92,{**CAIDO,'gy':(-360,),'rz':(-.60,)})])
_x=DST
def DST(t):
    P=_x(t);pulo(P,t,0,8,.030);pulo(P,t,40,50,.045)
    for a in(9,15,21,27):pulo(P,t,a,a+(7.6 if a==27 else 6.4),.034-.003*(a-9)/6)
    return P
# SUMMON: sobe da carta rodando como piao, encolhido na capa; assenta, da um pulo e abre os bracos com o cajado no alto
PK={**BASE,**D2(hp=(0,0,-.018),hr=(5,0,0),ch=(3,0,0),hd=(6,0,0),wR=WRr(-.012,-.02,.0),aw=AWr(0,6,0),wL=WLr(.012,-.03,.005),shr=(0,0),ca=(-8,12))}
ABRE=D2(hp=(0,-.004,-.004),hr=(-6,0,0),ch=(-3,0,0),hd=(-8,0,0),wR=(-.415,-.080,.770),eR=(-.75,.1,-.65),aw=(-6,-14,0),wL=(.420,-.055,.700),eL=(.8,.35,-.45),gL=(-14,0,0),shr=(6,7),ca=(14,-8),cg=(-3,))
SMN=curve([(0,{**PK,'rz':(-1.12,),'gy':(-540,)}),(4,{**PK,'rz':(-1.09,),'gy':(-510,)}),(20,{**PK,'rz':(-.56,),'gy':(-265,)}),(34,{**PK,'rz':(-.07,),'gy':(-42,)}),(40,{**PK,'rz':(0,),'gy':(0,)}),(45,{**PK,'rz':(0,),'hp':(0,.002,-.034),'hr':(8,0,0),'gy':(0,)}),(51,{**PK,'rz':(0,),'hp':(0,.004,-.036),'hr':(9,0,0),'gy':(0,)}),
 (54,D2(wR=(-.36,-.13,.66),wL=(.425,-.105,.58),ca=(0,4))),(58,{**ABRE,'rz':(0,),'gy':(0,)}),(62,{**ABRE,'hp':(0,-.002,-.022),'hr':(-3,0,0)}),(67,ABRE),(74,{**ABRE,'hr':(-4,0,0)}),(84,D2(hp=(0,0,-.012),hr=(2,0,0),ch=(1,0,0),hd=(2,0,0),wR=WRr(0,-.004,0),eR=ER0,aw=AWr(2,0,0),wL=WLr(0,0,.004),eL=EL0,gL=(0,0,0),shr=(0,0),ca=(-3,2),cg=(0,))),(92,'idle')])
_s=SMN
def SMN(t):P=_s(t);pulo(P,t,52,62,.065);return P
BASE0=IDLE(0)
def cola(fn,N,ini,fim):  # o pendulo nao comeca exatamente na pose base: soma a diferenca nas pontas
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
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(cola(ATK,84,1,1),84,False),'Damage':(cola(DMG,36,1,1),36,False),'Defense':(liga(cola(DEF,30,1,0),30,DEFI(0)),30,False),'Destroy':(cola(DST,92,1,0),92,False),'Summon':(cola(SMN,92,0,1),92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
