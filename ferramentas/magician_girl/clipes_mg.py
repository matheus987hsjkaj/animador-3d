from math import sin,cos
from scipy.interpolate import PchipInterpolator as PC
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
# ATAQUE: toma impulso, salta com os joelhos dobrados para tras e o cajado aberto ao lado, junta a bola na ponta, lanca para a frente ainda no ar e pousa macio
FIRE=36;NA=90
EX=lambda s:tuple(EIXO-BOLA[s])   # leva a ponta do pe para o eixo do giro (Summon)
def mist(a,b,u,**k):   # pose no meio do caminho entre duas
    a,b={**BASE,**a},{**BASE,**b};return {**{q:tuple(np.atleast_1d(A(a[q],float))*(1-u)+np.atleast_1d(A(b[q],float))*u) for q in BASE},**k}
COUPE=(1.,-.060,.080,.142,46)
AGACHA=D2(hp=(-.004,.016,-.085),hr=(14,0,-8),ch=(8,0,-6),hd=(-14,0,8),wR=(-.150,-.030,.520),aw=(0,-30,0),wL=(.170,.020,.500),tL=(0,),gL=(0,0,0),dd=(22,),shr=(-2,-2))
SOBE=D2(hp=(0,.0,.075),hr=(4,0,-10),ch=(-4,2,-8),hd=(-4,2,10),wR=(-.175,-.045,.640),aw=(-4,-36,0),wL=(.186,-.070,.600),dd=(50,),po=(14,),shr=(4,5))
KLA,KRA=(1.,.105,.185,.400,112),(1.,-.075,.150,.300,96)
VOA=D2(hp=(.004,.020,.170),hr=(16,8,-16),ch=(-10,5,-10),hd=(-6,-6,20),wR=(-.196,-.036,.690),aw=(-4,-44,0),wL=(.186,-.074,.640),tL=(0,),gL=(0,0,0),dd=(80,),ds=(0,),po=(25,),shr=(5,8),kL=KLA,kR=KRA,ab=(.008,))
ARMA={**VOA,**D2(hp=(.004,.034,.182),hr=(12,8,-24),ch=(-12,5,-16),hd=(-4,-6,32),wR=(-.186,.020,.705),aw=(-16,-46,0),wL=(.176,-.092,.648),shr=(5,10))}
LANCA={**VOA,**D2(hp=(-.004,-.030,.160),hr=(20,0,4),ch=(6,-3,6),hd=(-20,3,-8),wR=(-.100,-.156,.615),aw=(66,-10,-7),wL=(.225,.030,.565),tL=(0,),gL=(0,0,0),dd=(16,),ds=(6,),po=(0,),shr=(5,2),kL=(1.,.105,.200,.390,116),kR=(1.,-.075,.200,.330,104))}
POUSA=D2(hp=(0,.0,-.075),hr=(12,0,4),ch=(6,0,4),hd=(-10,0,-6),wR=(-.120,-.120,.560),aw=(20,-14,0),wL=(.205,-.030,.560),tL=(0,),gL=(0,0,0),dd=(14,),shr=(2,1),kL=(0,.105,.10,.20,60),kR=(0,-.075,.10,.18,60),ab=(0,))
_a=curve([(0,'idle'),(8,AGACHA),(10,AGACHA),(14,{**AGACHA,**SOBE}),(20,VOA),(26,{**VOA,'hp':(.004,.024,.182)}),(31,ARMA),(33,mist({**ARMA},{**LANCA},.25)),(FIRE,LANCA),(FIRE+3,{**LANCA,'hp':(-.004,-.036,.150),'ch':(8,-3,8)}),(FIRE+8,{**LANCA,'hp':(-.003,-.024,.110)}),(FIRE+14,{**LANCA,**POUSA,'hp':(0,-.006,-.030)}),(FIRE+18,{**LANCA,**POUSA}),(FIRE+22,{**LANCA,**POUSA,'hp':(0,0,-.066)}),
 (FIRE+36,D2(hp=(.004,0,-.016),hr=(2,-1,0),ch=(1,2,2),hd=(1,2,-3),wR=WRr(-.004,0,.012),aw=AWr(3,0,0),wL=WLr(.004,0,.008),dd=(8,),shr=(0,0),kL=(0,.105,.10,.20,60),kR=(0,-.075,.10,.18,60))),(NA,'idle')])
kL_=PC([0,13,18,FIRE+7,FIRE+14,NA],[0,0,1,1,0,0]);kR_=PC([0,12,17,FIRE+9,FIRE+16,NA],[0,0,1,1,0,0])
def ATK(t):
    P=_a(t);P['kL'][0]=float(kL_(t));P['kR'][0]=float(kR_(t));P['fLr'][:]=(28*jan(t,10,13,15,18),0);P['fRr'][:]=(28*jan(t,9,12,14,17),0)
    e=jan(t,18,22,28,32);P['hp'][2]+=.006*e*sin(t*.5);return P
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
# SUMMON: sobe da carta girando na ponta do pe com o cajado junto ao peito, da mais uma volta, para com um passinho cruzado e acena com o cajado no alto
PK={**BASE,**D2(hp=(-.004,.002,.004),hr=(1,0,0),ch=(3,0,0),hd=(13,0,0),fL=EX('L'),fLr=(26,0),kR=COUPE,jo=(.10,.18),wR=(-.055,-.135,.575),eR=(-.90,.15,-.5),aw=(3,-4,0),wL=(.092,-.140,.600),eL=(.90,.15,-.5),tL=(-15,),gL=(0,16,0),dd=(24,),po=(8,),shr=(-2,-2),ab=(.004,))}
ABERTO={**PK,**D2(ch=(-4,3,0),hd=(-4,4,0),wR=(-.133,-.089,.635),eR=(-.92,.32,-.21),aw=(-1,-33,0),wL=(.195,-.090,.625),eL=(.75,.30,-.6),tL=(-10,),gL=(0,0,0),dd=(8,),ds=(4,),po=(0,),shr=(5,6),ab=(.008,))}
CRUZ=(1.,-.074,.092,.100,46)   # pe direito cruzado atras, na pontinha
ACENO=D2(hp=(.010,-.002,-.006),hr=(0,-3,5),ch=(-4,6,3),hd=(-5,9,-8),fL=EX('L'),fLr=(0,0),kR=CRUZ,jo=(.05,.22),wR=(-.143,-.092,.690),eR=(-.82,.55,.10),aw=(-7,-15,0),wL=(.198,-.085,.672),eL=(.80,.10,-.6),tL=(-62,),gL=(0,0,0),ds=(7,),dd=(4,),po=(-4,),shr=(7,11),ab=(.004,))
SMN_=curve([(0,{**PK,'rz':(-1.16,)}),(3,{**PK,'rz':(-1.14,)}),(20,{**PK,'rz':(-.56,)}),(33,{**PK,'rz':(-.10,)}),(37,{**PK,'rz':(-.022,)}),(40,{**PK,'rz':(0,)}),(48,ABERTO),(54,{**ABERTO,'hp':(0,.002,-.010),'fLr':(10,0)}),(60,{**ACENO,'hp':(.012,.0,-.020)}),(64,ACENO),(70,{**ACENO,'hp':(.012,0,-.010),'hd':(-4,7,-7)}),(76,ACENO),
 (81,mist({**PK,**ACENO},BASE,.55,kR=(.45,-.071,.070,.100,40),fL=EX('L'))),(88,D2(wL=BL,wR=BR,aw=AW,hp=(.006,0,-.018),hr=(0,-1.5,0),ch=(0,2.5,2),hd=(2,2,-3),eL=EL0,eR=ER0,tL=(0,),gL=(0,0,0),ds=(0,),dd=(6,),po=(0,),shr=(0,0),ab=(0,),jo=(0,0),kR=(0,-.071,.070,.100,40),fLr=(0,0),fL=(0,0,0))),(92,'idle')])
gira_s=PC([0,6,20,34,44,54,60,92],[-745,-715,-520,-265,-95,-12,0,0])   # duas voltas, freando
def SMN(t):
    P=SMN_(t);P['gy'][0]=float(gira_s(t)) if t<60 else 0.
    P['fL'][:]=A(EX('L'));
    if t>80:passo(P,t,'L',81,89,EX('L'),(0,0,0),.022,10)
    e=jan(t,59,64,73,79);P['gL'][0]+=13*e*sin(2*pi*(t-60)/9);P['tL'][0]+=7*e*sin(2*pi*(t-60)/9+.5);P['wd'][0]+=5*e;P['wd'][1]+=t*.5;return P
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
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(cola(ATK,NA,1,1),NA,False),'Damage':(cola(DMG,36,1,1),36,False),'Defense':(liga(cola(DEF,30,1,0),30,DEFI(0)),30,False),'Destroy':(cola(DST,96,1,0),96,False),'Summon':(cola(SMN,92,0,1),92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
