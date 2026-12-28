from math import sin,cos
def V(a,b):return tuple(A(a,float)+A(b,float))
WLr=lambda *d:V(WL0,d)
WRr=lambda *d:V(WR0,d)
AWr=lambda *d:V(AW0,d)
sm=lambda u:min(max(u,0),1)**2*(3-2*min(max(u,0),1))
def passo(P,t,s,t0,t1,de,ate,h=.022):   # um pe por vez: sai do chao, anda e pousa; parado fora do intervalo
    if t<t0:return
    k=sm((t-t0)/(t1-t0));P['f'+s][:]=A(de,float)*(1-k)+A(ate,float)*k
    if t<t1:P['f'+s][2]+=h*sin(pi*(t-t0)/(t1-t0))
def osc(base,N,br=1.,voltas=2):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p:sin(a*voltas-p);L=lambda p:sin(a-p)
        P['hp']+=A([.005*L(0),-.002*L(.6),-.004*(1+S(0))])*br;P['hr'][1]+=.7*br*L(0);P['hr'][2]+=1.2*br*L(.4);P['ch']+=A([1.3*S(.3),-.6*L(.2),.9*L(.7)])*br;P['hd']+=A([-1.6*S(.8),1.2*L(.9),-2.6*L(.9)])*br
        P['shr']+=A([1.6*S(.5),1.6*S(.5)])*br;P['wR']+=A([-.003*S(.6),.004*L(.8),.004*S(.6)])*br;P['gR'][0]+=3*br*S(1.2)
        if P['pl'][0]<.5:P['wL']+=A([0,.003*S(.5),.004*S(.6)])*br;P['aw'][0]+=1.2*br*S(.9);P['aw'][1]+=1.*br*L(.7)
        return P
    return f
IDLE=osc(BASE,120)
# DEFESA: recolhe, cajado na frente do corpo e a mao direita espalmada junto dele
GUARD={**BASE,**D2(hp=(0,.012,-.024),hr=(7,0,0),ch=(5,0,0),hd=(5,0,0),pl=(0,),wL=(.079,-.196,.596),eL=(.49,.35,-.79),aw=(-2,8,0),wR=(-.080,-.168,.640),eR=(-.92,.2,-.45),gR=(-20,0,0),shr=(-3,-3),ab=(.006,))}
DEFI=osc(GUARD,60,.45,1)
DEF=curve([(0,'idle'),(5,D2(hp=(0,.008,.002),hr=(-4,0,-3),ch=(-3,0,0),hd=(-4,0,0),pl=(0,),wL=WLr(.018,.010,.040),aw=AWr(-5,3,0),wR=WRr(-.030,-.01,.03),shr=(3,3))),(15,{**GUARD,'hp':(0,.016,-.033),'hr':(9,0,0)}),(22,GUARD),(30,GUARD)])
# ATAQUE: ergue o cajado e a luz junta dentro da lua; torce o corpo para tras; passo a frente e golpe de cima para baixo que solta uma lua crescente de luz
FIRE=34
ALTO=D2(hp=(0,.012,.0),hr=(-3,0,5),ch=(-4,0,4),hd=(-7,0,-6),pl=(0,),wL=(.209,-.176,.748),eL=(.82,.46,-.35),aw=(3,4,0),wR=(-.120,-.170,.660),eR=(-.92,.2,-.5),gR=(-25,0,0),shr=(9,2))
RECUO=D2(hp=(0,.050,-.018),hr=(-7,2,16),ch=(-6,0,10),hd=(3,0,-20),wL=(.202,-.177,.766),eL=(.53,-.07,-.84),aw=(-34,12,10),wR=(-.105,-.190,.690),shr=(9,1))
GOLPE=D2(hp=(0,-.070,-.026),hr=(10,0,-12),ch=(7,0,-9),hd=(-16,0,14),wL=(.160,-.184,.614),eL=(.93,.29,-.24),aw=(66,0,-8),wR=(-.215,-.045,.555),eR=(-.6,.7,-.4),gR=(10,0,0),shr=(2,4))
_a=curve([(0,'idle'),(6,D2(hp=(0,.004,-.022),hr=(5,0,-2),ch=(3,0,0),hd=(5,0,0),pl=(0,),wL=WLr(0,-.005,.004),aw=AWr(4,0,0),wR=WRr(0,-.03,.03),shr=(-2,-2))),(16,ALTO),(22,{**ALTO,'hp':(0,.018,-.002),'aw':(-3,5,2)}),(29,RECUO),
 (32,D2(hp=(0,-.012,-.020),hr=(1,1,2),ch=(1,0,0),hd=(0,0,-4),wL=(.170,-.145,.800),aw=(18,5,-1),wR=(-.180,-.120,.640),eR=(-.8,.5,-.45))),
 (FIRE,GOLPE),(FIRE+3,{**GOLPE,'hp':(0,-.078,-.034),'hr':(12,0,-14),'aw':(74,0,-9)}),(FIRE+8,GOLPE),(FIRE+22,{**GOLPE,'hp':(0,-.066,-.022),'aw':(64,0,-8)}),
 (FIRE+30,D2(hp=(0,-.040,-.024),hr=(5,0,-4),ch=(3,0,-3),hd=(0,0,4),wL=(.212,-.150,.665),aw=(34,-12,-6),wR=WRr(-.03,-.01,.03),eR=ER0,gR=(0,0,0),shr=(1,1))),
 (FIRE+35,D2(wL=(.186,-.132,.605),aw=(12,-3,-1))),(FIRE+39,D2(hp=(0,.0,-.014),hr=(2,0,0),ch=(1,0,0),hd=(2,0,0),pl=(.7,),wL=WLr(0,0,.014),eL=EL0,aw=AWr(5,0,0),wR=WRr(-.006,0,.004),shr=(0,0))),(FIRE+44,D2(hp=(0,0,-.006),hr=(0,0,0),ch=(0,0,0),pl=(1,),wL=WL0,aw=AW0,wR=WR0)),(84,'idle')])
PF=(.012,-.105,0)
def ATK(t):
    P=_a(t);passo(P,t,'L',27,FIRE,(0,0,0),PF,.040)
    if t>FIRE+28:passo(P,t,'L',FIRE+28,FIRE+38,PF,(0,0,0),.026)
    return P
# DANO: tranco no primeiro quadro, um passo para tras, dobra para a frente e volta
HIT=D2(hp=(0,.048,-.008),hr=(-11,-3,8),ch=(-9,-2,6),hd=(-14,5,6),pl=(0,),wL=(.197,-.072,.640),eL=(.71,.23,-.67),aw=(-13,12,4),wR=(-.225,-.120,.640),eR=(-.8,.3,-.5),gR=(-15,0,0),shr=(6,6))
_d=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.070,-.014),'hr':(-8,-3,7),'hd':(-8,4,4),'aw':(-9,9,3)}),
 (15,D2(hp=(0,.044,-.030),hr=(8,1,0),ch=(9,1,-2),hd=(8,-2,0),wL=(.192,-.125,.605),aw=AWr(8,-6,0),wR=(-.090,-.165,.590),eR=(-.92,.2,-.5),gR=(0,0,0),shr=(-2,-2))),
 (22,D2(hp=(0,.028,-.016),hr=(2,0,0),ch=(3,0,0),hd=(3,0,0),wL=WLr(.014,-.012,.014),eL=EL0,aw=AWr(3,-4,0),wR=(-.125,-.115,.545))),
 (30,D2(hp=(0,.002,-.010),hr=(1,0,0),ch=(1,0,0),hd=(1,0,0),pl=(1,),wL=WL0,aw=AW0,wR=WR0,eR=ER0,shr=(0,0))),(36,'idle')])
PT=(-.008,.075,0)
def DMG(t):
    P=_d(t);passo(P,t,'R',0,8,(0,0,0),PT,.026)
    if t>20:passo(P,t,'R',20,29,PT,(0,0,0),.020)
    return P
# DESTROY: golpe, cambaleia, apoia-se no cajado, as pernas cedem, cai de frente e afunda
APOIO=D2(hp=(.006,-.004,-.040),hr=(13,2,3),ch=(14,2,3),hd=(16,3,0),wL=(.162,-.118,.607),eL=(.78,.14,-.61),aw=AWr(5,-3,0),wR=(-.050,-.165,.600),eR=(-.92,.2,-.5),gR=(0,0,0),shr=(3,-4))
JOELHO={**APOIO,**D2(hp=(0,.010,-.165),hr=(8,0,2),ch=(9,0,2),hd=(16,3,0),wL=(.163,-.241,.630),eL=(.67,.61,-.41),aw=AWr(5,-2,0),wR=(-.070,-.165,.590),wv=(.4,))}
CAIDO=D2(hp=(0,-.090,-.392),hr=(87,0,0),ch=(1,0,0),hd=(-6,0,24),lf=(1,),fLr=(48,0),fRr=(48,0),pl=(0,),wL=(.235,-.089,.760),eL=(.89,.39,-.22),aw=(90,0,-6),wR=(-.225,-.088,.790),eR=(-.9,.25,-.4),gR=(0,0,0),shr=(4,4),wv=(0,))
_x=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.070,-.014),'hr':(-8,-3,7),'hd':(-8,4,4)}),(15,D2(hp=(-.010,.050,-.018),hr=(4,-6,-4),ch=(6,-4,-3),hd=(8,-7,0),wL=(.180,-.110,.640),aw=(12,-6,0),wR=(-.200,-.110,.600),shr=(2,2))),
 (23,{**APOIO,'hp':(.008,.012,-.028)}),(28,{**APOIO,'hp':(.004,.010,-.050),'hd':(18,3,0)}),(35,{**JOELHO,'hp':(0,.012,-.174)}),(38,JOELHO),(42,{**JOELHO,'hr':(12,0,1),'hd':(20,2,0),'hp':(0,-.002,-.172)}),
 (46,{**CAIDO,'hp':(0,-.050,-.262),'hr':(46,0,0),'ch':(7,0,0),'hd':(2,0,10),'lf':(.5,),'fLr':(30,0),'fRr':(30,0),'aw':(50,0,-4),'wL':(.220,-.164,.787),'eL':(.89,.45,-.08),'wR':(-.190,-.140,.740)}),(50,CAIDO),(52,{**CAIDO,'hp':(0,-.090,-.380),'hr':(84,0,0),'hd':(-9,0,23)}),(55,CAIDO),(57,{**CAIDO,'rz':(-.004,)}),(74,{**CAIDO,'rz':(-.13,)}),(96,{**CAIDO,'rz':(-.46,)})])
PC2=(-.004,.010,0)
def DST(t):
    P=_x(t);passo(P,t,'R',0,8,(0,0,0),PT,.026)
    if t>11:passo(P,t,'R',11,19,PT,PC2,.022)
    if t>20:passo(P,t,'L',20,27,(0,0,0),(.010,-.045,0),.020)
    return P
# SUMMON: sobe da carta de cabeca baixa com a mao no peito, assenta, e ergue o cajado bem alto abrindo o outro braco
PK={**BASE,**D2(hp=(0,0,-.010),hr=(4,0,0),ch=(6,0,0),hd=(15,0,0),wR=(-.055,-.180,.625),eR=(-.92,.25,-.45),shr=(-2,-3))}
ABRE=D2(hp=(0,-.006,.0),hr=(-4,0,-3),ch=(-7,0,-4),hd=(-10,0,4),pl=(0,),wL=(.222,-.165,.747),eL=(.81,.44,-.39),aw=(4,5,0),wR=(-.270,-.080,.610),eR=(-.7,.55,-.4),gR=(-15,0,0),shr=(11,5),ab=(.010,))
SMN=curve([(0,{**PK,'rz':(-1.12,),'gy':(-150,)}),(4,{**PK,'rz':(-1.09,),'gy':(-146,)}),(20,{**PK,'rz':(-.56,),'gy':(-70,)}),(33,{**PK,'rz':(-.09,),'gy':(-4,)}),(36,{**PK,'rz':(-.03,),'gy':(0,)}),(40,{**PK,'rz':(0,)}),(45,{**PK,'hp':(0,.002,-.028),'hr':(7,0,0)}),
 (52,{**PK,'hp':(0,.004,-.024),'hr':(8,0,3),'hd':(12,0,0),'pl':(.2,),'wL':WLr(-.004,-.012,.012),'aw':AWr(5,0,0)}),(58,ABRE),(62,{**ABRE,'hp':(0,-.004,-.008),'hr':(-2,0,-3)}),(66,ABRE),(73,{**ABRE,'hp':(0,-.005,-.004)}),
 (82,D2(hp=(0,0,-.012),hr=(2,0,0),ch=(1,0,0),hd=(3,0,0),pl=(.7,),wL=WLr(0,0,.016),eL=EL0,aw=AWr(3,0,0),wR=WRr(-.012,0,.012),eR=ER0,gR=(0,0,0),shr=(0,0),ab=(0,))),(87,D2(pl=(1,),wL=WL0,aw=AW0,hp=(0,0,-.006))),(92,'idle')])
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
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(cola(ATK,84,1,1),84,False),'Damage':(cola(DMG,36,1,1),36,False),'Defense':(liga(cola(DEF,30,1,0),30,DEFI(0)),30,False),'Destroy':(cola(DST,96,1,0),96,False),'Summon':(cola(SMN,92,0,1),92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
