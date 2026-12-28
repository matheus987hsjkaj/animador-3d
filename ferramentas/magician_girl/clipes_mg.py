from math import sin,cos
def V(a,b):return tuple(A(a,float)+A(b,float))
BL,BR,AW=BASE['wL'],BASE['wR'],BASE['aw']
WLr=lambda *d:V(BL,d)
WRr=lambda *d:V(BR,d)
AWr=lambda *d:V(AW,d)
sm=lambda u:min(max(u,0),1)**2*(3-2*min(max(u,0),1))
jan=lambda t,a,b,c,d:sm((t-a)/(b-a))*(1-sm((t-c)/(d-c)))
def passo(P,t,s,t0,t1,de,ate,h=.022,cal=14):   # um pe por vez: sai do chao, anda e pousa; o calcanhar sobe no caminho
    if t<t0:return
    k=sm((t-t0)/(t1-t0));P['f'+s][:]=A(de,float)*(1-k)+A(ate,float)*k
    if t<t1:e=sin(pi*(t-t0)/(t1-t0));P['f'+s][2]+=h*e;P[f'f{s}r'][0]+=cal*e
def osc(base,N,br=1.,voltas=2):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p:sin(a*voltas-p);L=lambda p:sin(a-p)
        P['hp']+=A([.007*L(0),-.002*L(.6),-.003*(1+S(0))])*br;P['hr'][1]+=1.3*br*L(0);P['hr'][2]+=1.5*br*L(.4);P['ch']+=A([1.3*S(.3),-1.6*L(.2),1.*L(.7)])*br;P['hd']+=A([-1.6*S(.8),2.6*L(1.1),-3.2*L(.9)])*br
        P['shr']+=A([1.6*S(.5),1.6*S(.5)])*br;P['wL']+=A([.005*L(.8),-.004*L(.5),.004*S(.6)])*br;P['wR']+=A([-.003*L(.7),-.002*S(.4),.004*S(.6)])*br;P['aw']+=A([1.6*S(.9),1.5*L(.7),4.*L(1.2)])*br
        P['gL'][0]+=3*br*S(1.2);P['dd'][0]+=4*br*S(1.);P['po'][0]+=3*br*S(1.4);return P
    return f
_i=osc(BASE,120)
def IDLE(t):   # um gesto pequeno no meio do loop: ela balanca os dedos da mao livre
    P=_i(t);e=jan(t,46,58,82,96);P['wd'][0]+=15*e;P['wd'][1]+=2*pi*(t-46)/18;P['wL']+=A([.010,-.022,.020])*e;P['gL'][1]+=-14*e;P['ds'][0]+=5*e;P['hd'][1]+=2.5*e;return P
# DEFESA: recolhe atras do cajado, com a palma livre aberta na frente
GUARD={**BASE,**D2(hp=(0,.016,-.030),hr=(6,0,0),ch=(5,0,4),hd=(4,0,-5),wR=(-.045,-.150,.585),eR=(-.85,.15,-.5),aw=(6,14,10),wL=(.110,-.150,.625),eL=(.80,.25,-.55),tL=(-50,),gL=(0,-35,0),dd=(-4,),ds=(9,),po=(-8,),shr=(-2,-2),ab=(.008,))}
DEFI=osc(GUARD,60,.40,1)
DEF=curve([(0,'idle'),(5,D2(hp=(.004,.008,-.004),hr=(-4,0,-3),ch=(-4,0,-3),hd=(-4,0,0),wL=WLr(.012,.004,.040),wR=WRr(-.012,.004,.030),aw=AWr(-6,-5,0),dd=(20,),shr=(4,4))),(15,{**GUARD,'hp':(0,.022,-.042),'hr':(8,0,0),'ds':(14,)}),(22,GUARD),(30,GUARD)])
# ATAQUE: desenha uma voluta de luz no ar com a ponta do cajado, recua e estoca atraves dela
FIRE=34;R0A,R1A=8,25
DESE=D2(hp=(.002,.006,-.012),hr=(2,0,4),ch=(1,0,4),hd=(-2,3,-4),wR=(-0.11,-0.127,0.607),eR=(-0.55,-0.83,-0.03),aw=(48,0,16),wL=(.190,-.060,.560),eL=(.75,.45,-.5),gL=(-10,-15,0),ds=(8,),dd=(0,),po=(-6,),shr=(3,4))
RECUO=D2(hp=(.004,.052,-.026),hr=(-5,1,-14),ch=(-6,0,-13),hd=(4,3,22),wR=(-.175,-.03,.634),eR=(-.86,.41,.3),aw=(-22,-24,0),wL=(.095,-.158,.640),eL=(.80,.10,-.6),tL=(-55,),gL=(0,-35,0),ds=(12,),dd=(-6,),po=(-10,),shr=(3,9))
GOLPE=D2(hp=(-.004,-.078,-.040),hr=(9,0,13),ch=(6,0,11),hd=(-14,-2,-18),wR=(-.042,-.132,.612),eR=(-.95,-.13,.18),aw=(77,0,4),wL=(.225,-.002,.555),eL=(.6,.6,-.5),tL=(0,),gL=(0,-22,0),ds=(14,),dd=(-8,),po=(-8,),shr=(5,2),fLr=(26,0))
def mist(a,b,u,**k):   # pose no meio do caminho entre duas
    d={**BASE,**DESE};a,b={**d,**a},{**d,**a,**b};return {**{q:tuple(np.atleast_1d(A(a[q],float))*(1-u)+np.atleast_1d(A(b[q],float))*u) for q in BASE},**k}
VOLTA=D2(hp=(.002,-.040,-.030),hr=(4,0,5),ch=(3,0,4),hd=(0,0,-5),wR=(-.148,-.122,.543),eR=(-.55,.70,-.5),aw=(34,-10,3),wL=WLr(.012,-.004,.030),eL=EL0,gL=(0,-6,0),ds=(4,),dd=(10,),po=(0,),shr=(1,1),fLr=(8,0))
_a=curve([(0,'idle'),(5,D2(hp=(.004,.002,-.026),hr=(5,0,0),ch=(4,0,0),hd=(5,0,0),wR=WRr(.004,-.03,.02),aw=AWr(10,2,0),wL=WLr(0,-.01,-.004),dd=(22,),shr=(-2,-2))),(10,DESE),(23,{**DESE,'hp':(.002,.012,-.010)}),(29,RECUO),(31,mist(RECUO,GOLPE,.17)),(32,mist(RECUO,GOLPE,.42,hp=(0,-.006,-.036))),(33,mist(RECUO,GOLPE,.74)),
 (FIRE,GOLPE),(FIRE+3,{**GOLPE,'hp':(-.004,-.088,-.046),'hr':(11,0,15),'aw':(82,0,4),'fLr':(30,0)}),(FIRE+8,GOLPE),(FIRE+22,{**GOLPE,'hp':(-.004,-.072,-.036),'aw':(72,0,4),'dd':(4,)}),
 (FIRE+30,VOLTA),
 (FIRE+39,D2(hp=(.006,0,-.016),hr=(1,-1,0),ch=(1,2,2),hd=(3,2,-3),wR=WRr(-.002,0,.008),aw=AWr(4,0,0),wL=WLr(.002,0,.004),gL=(0,0,0),ds=(0,),dd=(8,),shr=(0,0),fLr=(0,0))),(FIRE+44,D2(hp=(.006,0,-.012))),(84,'idle')])
PF=(.006,-.112,0)
def voluta(t):   # (angulo, raio) da ponta do cajado enquanto desenha: uma volta e meia abrindo
    u=min(max((t-R0A)/(R1A-R0A),0),1);k=u*u*(3-2*u)*.5+u*.5;return pi*.5+2*pi*1.5*k,.30+.70*k
def ATK(t):
    P=_a(t);th,ra=voluta(t);e=jan(t,6,11,23,29);P['aw']+=A([-34*sin(th),36*cos(th),0])*ra*e;P['wR']+=A([.030*cos(th),0,.030*sin(th)])*ra*e;P['hd']+=A([-3*sin(th),0,4*cos(th)])*ra*e;P['ch']+=A([0,1.5*cos(th),0])*ra*e
    P['wd'][0]+=9*jan(t,8,13,22,28);P['wd'][1]+=t*.42
    passo(P,t,'R',27,FIRE,(0,0,0),PF,.040,10)
    if t>FIRE+28:passo(P,t,'R',FIRE+28,FIRE+38,PF,(0,0,0),.026)
    return P
# DANO: tranco no primeiro quadro, um passo para tras, dobra para a frente e volta
HIT=D2(hp=(0,.050,-.022),hr=(-12,3,-8),ch=(-11,3,-6),hd=(-15,-6,-6),wR=(-.161,-.055,.577),eR=(-.95,.26,-.16),aw=(-12,-30,0),wL=(.215,-.075,.615),eL=(.75,.35,-.5),gL=(-20,-15,0),ds=(14,),dd=(-8,),po=(-12,),shr=(7,7))
_d=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.072,-.028),'hr':(-8,3,-7),'hd':(-8,-5,-4),'aw':(-7,-26,0)}),
 (15,D2(hp=(.002,.046,-.040),hr=(8,-1,0),ch=(10,-1,2),hd=(9,3,0),wR=(-.120,-.095,.530),eR=ER0,aw=(14,-12,0),wL=(.075,-.140,.560),eL=(.85,.15,-.5),tL=(-10,),gL=(0,10,0),ds=(2,),dd=(34,),po=(8,),shr=(-3,-3))),
 (22,D2(hp=(.004,.028,-.026),hr=(3,0,0),ch=(4,1,2),hd=(4,2,-2),wR=WRr(0,-.008,.004),aw=AWr(5,2,0),wL=(.140,-.090,.510),dd=(22,),tL=(0,),shr=(0,0))),
 (30,D2(hp=(.006,.002,-.016),hr=(1,-1,0),ch=(1,2,2),hd=(2,2,-3),wR=BR,aw=AW,wL=BL,eL=EL0,gL=(0,0,0),ds=(0,),dd=(9,),po=(0,))),(36,'idle')])
PT=(.008,.078,0)
def DMG(t):
    P=_d(t);passo(P,t,'L',0,8,(0,0,0),PT,.026)
    if t>20:passo(P,t,'L',20,29,PT,(0,0,0),.020)
    return P
# DESTROY: golpe, cambaleia, apoia-se no cajado, as pernas cedem, cai de frente e afunda
APOIO=D2(hp=(-.006,-.004,-.050),hr=(12,-2,-3),ch=(13,-2,-3),hd=(15,-3,0),wR=(-.120,-.120,.560),eR=(-.8,.3,-.5),aw=(8,-8,0),wL=(.070,-.135,.560),eL=(.88,.15,-.45),tL=(-10,),gL=(0,10,0),ds=(0,),dd=(36,),po=(8,),shr=(-3,3))
JOELHO={**APOIO,**D2(hp=(0,.018,-.170),hr=(9,0,-2),ch=(10,0,-2),hd=(17,-3,0),wR=(-.120,-.140,.600),aw=(4,-6,0),wL=(.090,-.140,.550),wv=(.4,))}
CAIDO=D2(hp=(0,-.090,-.385),hr=(87,0,0),ch=(1,0,0),hd=(-20,0,-20),lf=(1,),fLr=(46,0),fRr=(46,0),wR=(-.174,-.059,.695),eR=(-.83,.25,.5),aw=(90,0,16),wL=(.205,-.070,.715),eL=(.85,.2,-.45),tL=(0,),gL=(0,0,0),ds=(6,),dd=(8,),po=(0,),shr=(4,4),wv=(0,))
_x=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.072,-.028),'hr':(-8,3,-7),'hd':(-8,-5,-4)}),(15,D2(hp=(.010,.050,-.030),hr=(4,6,4),ch=(6,4,3),hd=(8,7,0),wR=(-.150,-.085,.560),aw=(8,-16,0),wL=(.180,-.100,.560),dd=(12,),ds=(5,),shr=(2,2))),
 (23,{**APOIO,'hp':(-.008,.012,-.036)}),(28,{**APOIO,'hp':(-.004,.010,-.060),'hd':(18,-3,0)}),(35,{**JOELHO,'hp':(0,.018,-.180)}),(38,JOELHO),(42,{**JOELHO,'hr':(13,0,-1),'hd':(20,-2,0),'hp':(0,.004,-.178)}),
 (46,{**CAIDO,'hp':(0,-.050,-.265),'hr':(46,0,0),'ch':(7,0,0),'hd':(-4,0,-10),'lf':(.5,),'fLr':(30,0),'fRr':(30,0),'aw':(46,0,8),'wR':(-.150,-.100,.650),'wL':(.160,-.140,.660)}),(50,CAIDO),(52,{**CAIDO,'hp':(0,-.090,-.375),'hr':(84,0,0)}),(55,CAIDO),(57,{**CAIDO,'rz':(-.004,)}),(74,{**CAIDO,'rz':(-.13,)}),(96,{**CAIDO,'rz':(-.46,)})])
PC2=(.004,.010,0)
def DST(t):
    P=_x(t);passo(P,t,'L',0,8,(0,0,0),PT,.026)
    if t>11:passo(P,t,'L',11,19,PT,PC2,.022)
    if t>20:passo(P,t,'R',20,27,(0,0,0),(-.010,-.045,0),.020)
    return P
# SUMMON: sobe girando de cabeca baixa com a mao no peito, assenta, da um pulinho e cai na pose com o cajado no alto
PK={**BASE,**D2(hp=(0,0,-.014),hr=(4,0,0),ch=(7,0,0),hd=(16,0,0),wL=(.062,-.140,.570),eL=(.88,.15,-.45),tL=(-10,),gL=(0,10,0),dd=(26,),wR=(-.115,-.110,.530),aw=(4,-4,0),shr=(-2,-2))}
ABRE=D2(hp=(.012,-.004,-.012),hr=(-3,-3,4),ch=(-7,-5,4),hd=(-9,9,-6),wR=(-0.142,-0.06,0.686),eR=(-0.79,-0.43,0.43),aw=(6,-20,10),wL=(.232,-.050,.590),eL=(.55,.45,-.7),tL=(0,),gL=(0,-34,0),ds=(14,),dd=(-8,),po=(-10,),shr=(7,13),ab=(.012,),fRr=(24,0))
SMN_=curve([(0,{**PK,'rz':(-1.12,),'gy':(150,)}),(4,{**PK,'rz':(-1.09,),'gy':(146,)}),(20,{**PK,'rz':(-.56,),'gy':(70,)}),(33,{**PK,'rz':(-.09,),'gy':(4,)}),(36,{**PK,'rz':(-.03,),'gy':(0,)}),(40,{**PK,'rz':(0,)}),(46,{**PK,'hp':(0,.004,-.048),'hr':(9,0,0),'hd':(12,0,0)}),
 (50,{**PK,'hp':(.004,.002,-.010),'hr':(2,0,2),'hd':(4,0,0),'wR':(-.140,-.090,.620),'wL':(.130,-.130,.590),'dd':(10,)}),(56,{**ABRE,'fRr':(8,0)}),(60,{**ABRE,'hp':(.012,-.002,-.034),'hr':(0,-3,4)}),(65,ABRE),(74,{**ABRE,'hp':(.012,-.004,-.016),'aw':(4,-17,6)}),
 (83,D2(hp=(.006,0,-.022),hr=(2,-1,0),ch=(1,2,2),hd=(3,2,-3),wR=WRr(-.012,0,.030),eR=ER0,aw=AWr(4,-2,0),wL=WLr(.008,0,.010),eL=EL0,gL=(0,-4,0),ds=(2,),dd=(4,),po=(0,),shr=(0,0),ab=(0,),fRr=(0,0))),(88,D2(wL=BL,wR=BR,aw=AW,hp=(.006,0,-.013))),(92,'idle')])
def SMN(t):
    P=SMN_(t)
    if 49<t<58:h=.060*sin(pi*(t-49)/9);P['hp'][2]+=h;P['fL'][2]+=h*1.05;P['fR'][2]+=h*1.05;P['fLr'][0]+=22*sin(pi*(t-49)/9);P['fRr'][0]+=14*sin(pi*(t-49)/9)
    e=jan(t,58,63,72,80);P['wd'][0]+=8*e;P['wd'][1]+=t*.5;return P
BASE0=IDLE(0)
def cola(fn,N,ini,fim):
    d={k:BASE0[k]-np.atleast_1d(A(BASE[k],float)) for k in BASE if k!='wd'}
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
