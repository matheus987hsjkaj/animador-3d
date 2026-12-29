from math import sin,cos
def V(a,b):return tuple(A(a,float)+A(b,float))
BL,BR,AW,BW=BASE['wL'],BASE['wR'],BASE['aw'],BASE['bw']
WLr=lambda *d:V(BL,d)
WRr=lambda *d:V(BR,d)
AWr=lambda *d:V(AW,d)
sm=lambda u:min(max(u,0),1)**2*(3-2*min(max(u,0),1))
jan=lambda t,a,b,c,d:sm((t-a)/(b-a))*(1-sm((t-c)/(d-c)))
def passo(P,t,s,t0,t1,de,ate,h=.022,cal=12):   # um pe por vez: sai do chao, anda e pousa
    if t<t0:return
    k=sm(((t-t0)/(t1-t0)-.12)/.72);P['f'+s][:]=A(de,float)*(1-k)+A(ate,float)*k
    if t<t1:e=sin(pi*(t-t0)/(t1-t0));P['f'+s][2]+=h*e;P[f'f{s}r'][0]+=cal*e
def pulo(t,a,b,h):u=(t-a)/(b-a);return h*4*u*(1-u) if 0<u<1 else 0.
def osc(base,N,br=1.,voltas=2):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p:sin(a*voltas-p);L=lambda p:sin(a-p)
        P['hp']+=A([.006*L(0),-.001*L(.6),-.003*(1+S(0))])*br;P['hr'][1]+=1.4*br*L(0);P['hr'][2]+=1.6*br*L(.4);P['ch']+=A([1.2*S(.3),-1.8*L(.2),1.2*L(.7)])*br;P['hd']+=A([-1.4*S(.8),3.4*L(1.1),-2.6*L(.9)])*br
        P['shr']+=A([1.6*S(.5),1.6*S(.5)])*br;P['wL']+=A([.005*L(.8),-.004*L(.5),.005*S(.6)])*br;P['wR']+=A([-.002*L(.7),-.002*S(.4),.004*S(.6)])*br;P['aw']+=A([.8*S(.9),2.4*L(.9),1.6*L(1.2)])*br
        P['bw']+=A([2.2*S(1.),2.*L(1.),0])*br;P['dd'][0]+=5*br*S(1.);P['po'][0]+=4*br*S(1.4);return P
    return f
_i=osc(BASE,120)
def IDLE(t):   # no meio do loop espia por um lado do espelho, depois pelo outro, e mexe os dedos da mao do olho
    P=_i(t);a=jan(t,22,31,43,52);b=jan(t,60,69,80,90);P['hd'][1]+=9*a-9*b;P['hd'][2]+=7*a-7*b;P['hp'][0]+=.006*a-.006*b;P['wR'][0]+=-.012*a+.012*b;P['aw'][1]+=-3*a+3*b
    e=jan(t,58,70,86,98);P['wd'][0]+=16*e;P['wd'][1]+=2*pi*(t-58)/16;P['ds'][0]+=5*e;P['wL']+=A([.006,-.006,.018])*e;return P
# DEFESA: encolhe atras do espelho, com a palma do olho aberta ao lado
GUARD={**BASE,**D2(hp=(0,.012,-.052),hr=(8,0,-4),ch=(9,0,-3),hd=(-8,3,7),wR=WRr(-.002,-.040,.004),aw=(0,0,0),wL=(.140,-.128,.452),bw=(0,0,0),dd=(-6,),ds=(9,),po=(-8,),shr=(4,4),ab=(-.02,))}
DEFI=osc(GUARD,60,.40,1)
DEF=curve([(0,'idle'),(5,D2(hp=(0,.010,-.004),hr=(-5,0,5),ch=(-6,0,4),hd=(-5,-4,-4),wL=WLr(.030,.020,.045),wR=WRr(-.030,.010,.030),aw=(4,-14,0),dd=(22,),shr=(6,6),ab=(.10,))),(15,{**GUARD,'hp':(0,.018,-.066),'hr':(11,0,-4),'ds':(15,),'ab':(-.05,)}),(22,GUARD),(30,GUARD)])
# ATAQUE: a palma do olho mira o rival, o espelho puxa a luz dele, recua e devolve a copia num feixe
FIRE=36;NA=90
MIRA=D2(hp=(.004,-.018,-.026),hr=(7,0,-9),ch=(6,0,-9),hd=(-8,-6,14),wL=(.150,-.168,.480),bw=(0,0,-6),dd=(-10,),ds=(12,),po=(-10,),wR=(-.165,-.090,.465),aw=(-4,-18,6),shr=(-3,3),ab=(.03,))
PUXA={**MIRA,**D2(hp=(-.002,-.004,-.022),hr=(3,0,-4),ch=(2,0,-6),hd=(-4,-3,8),wL=(.150,-.130,.500),dd=(12,),ds=(4,),wR=(-.120,-.140,.510),aw=(-3,-8,2),ab=(.05,))}
RECUA={**PUXA,**D2(hp=(-.012,.072,-.034),hr=(-6,-2,-18),ch=(-7,0,-16),hd=(3,2,26),wR=(-.185,-.075,.500),aw=(-14,-24,-12),eR=(-.80,.06,-.6),wL=(.170,-.135,.480),bw=(0,0,-10),dd=(40,),po=(20,),ds=(0,),shr=(2,9),ab=(.09,))}
LANCA={**RECUA,**D2(hp=(.012,-.050,-.050),hr=(13,1,9),ch=(9,0,12),hd=(-14,2,-14),wR=(-.050,-.225,.530),aw=(5,0,0),eR=(-.85,.25,-.5),wL=(.255,-.060,.440),eL=(.55,.20,-.8),bw=(0,26,16),dd=(-6,),po=(-8,),ds=(12,),shr=(4,-4),ab=(.16,))}
SEGURA={**LANCA,**D2(hp=(.010,-.034,-.040),hr=(8,1,7),ch=(5,0,9),hd=(-9,2,-10),aw=(1,0,0),ab=(.12,))}
_a=curve([(0,'idle'),(8,MIRA),(13,MIRA),(20,PUXA),(24,{**PUXA,'hp':(-.004,.010,-.026)}),(30,RECUA),(32,{**RECUA,'hp':(-.012,.078,-.036)}),(FIRE,LANCA),(FIRE+3,{**LANCA,'hp':(.012,-.058,-.054)}),(FIRE+9,SEGURA),(FIRE+20,{**SEGURA,'hp':(.010,-.028,-.034),'hr':(6,1,6)}),
 (FIRE+27,{**SEGURA,**D2(hp=(.004,.016,-.030),hr=(-3,0,-3),ch=(-4,0,-3),hd=(4,-8,2),wR=(-.135,-.080,.500),aw=(-6,-22,0),wL=(.180,-.080,.500),eL=EL0,bw=(0,8,0),ds=(6,),dd=(4,),shr=(2,4),ab=(.06,))}),
 (FIRE+38,D2(hp=(.004,.004,-.020),hr=(3,1.5,0),ch=(3,-2,0),hd=(4,3,0),wR=WRr(0,-.004,.006),eR=ER0,aw=AWr(0,2,0),wL=WLr(0,0,.006),eL=EL0,bw=BW,dd=(10,),ds=(0,),po=(0,),shr=(0,0),ab=(.01,))),(NA,'idle')])
PF=(.012,-.070,0);PT=(-.010,.045,0)
def ATK(t):
    P=_a(t);passo(P,t,'R',24,30,(0,0,0),PT,.022)
    if t>31:passo(P,t,'L',31,36,(0,0,0),PF,.030,4)
    if t>FIRE+22:passo(P,t,'L',FIRE+22,FIRE+30,PF,(0,0,0),.020)
    if t>FIRE+31:passo(P,t,'R',FIRE+31,FIRE+39,PT,(0,0,0),.020)
    P['fRr'][0]+=26*jan(t,31,36,FIRE+20,FIRE+27)
    e=jan(t,FIRE,FIRE+2,FIRE+18,FIRE+24);P['wR']+=A([.003*sin(t*2.6),.004*sin(t*3.1),.003*sin(t*2.2)])*e;P['hp'][1]+=.004*e*sin(t*1.3);return P
# DANO: tranco no primeiro quadro, o espelho voa para o lado, tropeca para tras e se recompoe
HIT=D2(hp=(0,.050,-.020),hr=(-14,3,-10),ch=(-13,4,-8),hd=(-16,-10,-8),wR=(-.225,-.100,.490),eR=(-.85,.05,-.5),aw=(-18,-38,0),wL=(.262,-.090,.500),eL=(.70,.10,-.7),bw=(-14,20,0),ds=(16,),dd=(-10,),po=(-14,),shr=(9,9),ab=(.24,))
_d=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.086,-.030),'hr':(-9,3,-8),'hd':(-8,-9,-5),'aw':(-10,-32,0)}),
 (15,D2(hp=(.004,.056,-.044),hr=(10,-2,0),ch=(11,-2,2),hd=(12,8,0),wR=WRr(-.010,-.020,-.020),eR=ER0,aw=(8,2,0),wL=WLr(.010,.010,-.020),eL=EL0,bw=(6,0,0),ds=(2,),dd=(34,),po=(8,),shr=(-3,-3),ab=(.02,))),
 (23,D2(hp=(.004,.026,-.026),hr=(0,2,0),ch=(1,2,0),hd=(-2,-7,0),wR=WRr(0,-.004,.008),aw=AWr(-2,-3,0),wL=BL,bw=BW,dd=(14,),shr=(1,1))),(30,D2(hp=(.004,.004,-.016),hr=(3,1.5,0),ch=(3,-2,0),hd=(5,-2,0),wR=BR,aw=AW,ds=(0,),dd=(8,),po=(0,),shr=(0,0),ab=(0,))),(36,'idle')])
RT=(-.012,.082,0);LT=(.010,.060,0)
def DMG(t):
    P=_d(t);passo(P,t,'R',0,7,(0,0,0),RT,.028);passo(P,t,'L',4,11,(0,0,0),LT,.022)
    if t>16:passo(P,t,'L',16,23,LT,(0,0,0),.020)
    if t>22:passo(P,t,'R',22,30,RT,(0,0,0),.020)
    return P
# DESTROY: golpe, gira tonto, desmaia de costas com o espelho no peito e afunda
TONTO=D2(hp=(-.012,.020,-.040),hr=(4,-6,0),ch=(3,-6,0),hd=(8,-14,0),wR=(-.170,-.105,.470),eR=(-.8,.06,-.6),aw=(0,-20,0),wL=(.225,-.085,.480),eL=(.6,.10,-.8),bw=(0,16,0),ds=(10,),dd=(4,),po=(0,),shr=(4,4),ab=(.05,))
TONTO2={**TONTO,**D2(hp=(.014,.014,-.046),hr=(5,7,0),ch=(4,6,0),hd=(8,15,0),aw=(0,6,0),bw=(0,-6,0))}
CAI=D2(hp=(0,.050,-.190),hr=(-76,0,0),ch=(2,0,0),hd=(16,0,0),lf=(1,),fL=(.02,-.02,.03),fR=(-.02,-.02,.03),fLr=(0,0,0),fRr=(0,0,0),wR=(-.060,-.120,.385),eR=(-.95,.0,-.35),aw=(-62,-26,0),wL=(.345,.030,.440),eL=(.6,.3,-.7),bw=(-80,75,0),ds=(6,),dd=(16,),po=(6,),shr=(2,2),ab=(.10,),wv=(0,),cg=(.15,))
_x=curve([(0,'idle'),(3,HIT),(8,{**HIT,'hp':(0,.080,-.030),'hr':(-8,3,-8),'hd':(-8,-9,-5)}),(16,TONTO),(24,TONTO2),(31,{**TONTO,'hp':(-.010,.018,-.048)}),(36,{**TONTO,**D2(hp=(0,.0,-.060),hr=(10,0,0),ch=(9,0,0),hd=(12,0,0),wR=WRr(-.02,-.02,-.02),aw=(8,-6,0),wL=WLr(.02,0,-.02),bw=(6,0,0),dd=(24,))}),
 (40,{**TONTO,**D2(hp=(0,.030,-.050),hr=(-16,0,0),ch=(-6,0,0),hd=(-8,0,0),wR=(-.150,-.120,.470),aw=(-22,-16,0),wL=(.270,-.070,.500),bw=(-20,30,0),wv=(.5,),cg=(.7,))}),
 (46,{**CAI,'hp':(0,.064,-.112),'hr':(-52,0,0),'ch':(4,0,0),'hd':(18,0,0),'lf':(.55,),'aw':(-46,-18,0),'wR':(-.120,-.130,.440),'wL':(.290,-.050,.500),'bw':(-48,45,0),'cg':(.35,)}),(51,{**CAI,'hd':(8,0,0)}),(54,{**CAI,'hp':(0,.050,-.178),'hr':(-73,0,0),'hd':(19,0,0)}),(57,CAI),(60,{**CAI,'rz':(-.004,)}),(76,{**CAI,'rz':(-.17,),'wR':(-.050,-.105,.385),'aw':(-76,-20,0),'hd':(12,-6,0)}),(96,{**CAI,'rz':(-.68,),'wR':(-.050,-.105,.385),'aw':(-76,-20,0),'hd':(12,-6,0)})])
def DST(t):
    P=_x(t);passo(P,t,'R',0,7,(0,0,0),RT,.028);passo(P,t,'L',4,11,(0,0,0),LT,.022)
    if t>15:passo(P,t,'R',15,21,RT,(-.006,.010,0),.022)
    if t>21:passo(P,t,'L',21,27,LT,(.006,.0,0),.022)
    e=jan(t,40,45,48,53);P['fL'][2]+=.055*e;P['fR'][2]+=.040*e;P['fLr'][2]+=30*e;P['fRr'][2]+=24*e
    if P['lf'][0]>0:k=P['lf'][0];P['fL'][:]=P['fL']*(1-k)+A([.03,-.02,.02])*k;P['fR'][:]=P['fR']*(1-k)+A([-.03,-.02,.02])*k
    return P
# SUMMON: sobe da carta girando, encolhido atras do espelho; pousa, da um pulinho e abre a capa mostrando o rosto vazio; esconde o rosto de novo
FECHA={**BASE,**D2(hp=(0,.010,-.060),hr=(10,0,0),ch=(10,0,0),hd=(4,0,0),wR=WRr(0,-.030,-.004),aw=(6,0,0),wL=(.145,-.115,.420),bw=(6,0,0),dd=(30,),po=(14,),ds=(-2,),shr=(-2,-2),ab=(-.05,))}
ACHATA={**FECHA,**D2(hp=(0,.006,-.082),hr=(14,0,0),ch=(12,0,0),hd=(-4,0,0),ab=(.03,))}
TCHA=D2(hp=(.008,-.004,.0),hr=(-5,-3,6),ch=(-7,-4,6),hd=(-3,14,-8),wR=(-.262,-.085,.500),eR=(-.80,.05,-.55),aw=(-6,-30,0),wL=(.280,-.085,.520),eL=(.65,.10,-.75),bw=(-10,14,0),dd=(-10,),ds=(16,),po=(-12,),shr=(10,10),ab=(.20,))
_s=curve([(0,{**FECHA,'rz':(-1.12,)}),(3,{**FECHA,'rz':(-1.10,)}),(20,{**FECHA,'rz':(-.54,)}),(33,{**FECHA,'rz':(-.09,)}),(37,{**FECHA,'rz':(-.020,)}),(40,{**FECHA,'rz':(0,)}),(46,ACHATA),(49,ACHATA),(53,{**TCHA,'hp':(0,0,.0),'hd':(-6,4,0),'fLr':(20,0,0),'fRr':(20,0,0)}),(58,{**TCHA,'fLr':(0,0,0),'fRr':(0,0,0),'hp':(.008,-.004,-.034),'ab':(.27,)}),(62,{**TCHA,'fLr':(0,0,0),'fRr':(0,0,0)}),(73,{**TCHA,'fLr':(0,0,0),'fRr':(0,0,0),'hd':(-2,-12,-6),'hp':(-.004,-.004,-.004)}),
 (81,{**BASE,**D2(hp=(.004,.0,-.030),hr=(6,1.5,0),ch=(6,-2,0),hd=(7,-3,0),wR=WRr(0,-.012,-.006),aw=AWr(3,3,0),wL=WLr(0,0,-.010),dd=(20,),ab=(.02,))}),(92,'idle')])
gira_s=PC([0,6,20,32,40,92],[-380,-362,-240,-80,0,0])
def SMN(t):
    P=_s(t);P['gy'][0]=float(gira_s(t)) if t<50 else 0.;P['ho'][0]=pulo(t,50,57,.060);e=jan(t,58,62,72,78);P['wd'][0]+=9*e;P['wd'][1]+=t*.6;return P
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
