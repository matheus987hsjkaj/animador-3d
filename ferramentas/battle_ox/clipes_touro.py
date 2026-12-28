from math import sin,cos
def pe(P,t,s,t0,t1,h,g=0.):  # levanta o casco enquanto ele anda
    if t0<t<t1:k=sin(pi*(t-t0)/(t1-t0))**.6;P['f'+s][2]+=h*k;P[f'f{s}r'][0]+=g*k
def V(a,b):return tuple(A(a,float)+A(b,float))
WLr=lambda *d:V(WL0,d)
WRr=lambda *d:V(WR0,d)
AWr=lambda *d:V(AW0,d)
def osc(base,N,br=1.):  # respiracao pesada: peito enche, ombros sobem, o machado acompanha com atraso
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);S=lambda p:sin(a-p)+sin(p)
        P['hp']+=A([.003*s,0,-.0055*(1-cos(a))])*br;P['ch'][0]+=-2.0*br*s;P['sp'][0]+=-.9*br*s;P['shr']+=2.0*br*s;P['hd'][0]+=1.8*br*S(.6);P['hd'][2]+=2.6*br*S(.4)
        P['wL']+=A([.002,-.004,.007])*br*S(.7);P['aw'][0]+=-1.8*br*S(1.0);P['aw'][1]+=1.2*br*S(.8);P['wR']+=A([-.004,-.004,.007])*br*S(.8);P['gR'][0]+=2.*br*S(1.3)
        return P
    return f
IDLE=osc(BASE,90)
def pz(P):return {k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**P}.items()}
def noM(P,alvo,w='wL'):  # pulso pedido no espaco do mundo -> espaco do peito
    Q,X,_=solve(pz(P));P[w]=tuple(H['Chest']+Q['Chest'].inv().apply(A(alvo,float)-X['Chest']));return P
# DEFESA: base larga e baixa, machado atravessado na frente do peito com a lamina de frente, punho direito fechado atras da lamina
GUARD={**BASE,**D2(hp=(.004,.040,-.070),hr=(7,0,4),sp=(6,0,0),ch=(5,0,0),hd=(9,0,0),fL=(.018,-.020,0),fLr=(0,4),fR=(-.022,.050,0),fRr=(0,-6),wL=WLr(.020,-.010,.075),aw=AWr(4,-14,0),wR=(-.262,-.085,.490),eR=(-.7,.7,-.1),gR=(-10,0,0),shr=(4,5),rb=(4,-8,0))}
GUARD=soma(GUARD,'Defense_Idle');DEFI=osc(GUARD,60,.5)
DEF=curve([(0,'idle'),(5,D2(hp=(0,.004,-.004),hr=(-3,0,5),sp=(-3,0,0),ch=(-4,0,0),hd=(-3,0,0),wL=WLr(.035,.010,.020),aw=AWr(-8,10,8),wR=WRr(-.015,-.03,.04),fL=(0,0,0),fR=(0,0,0),rb=(0,6,0))),
 (9,D2(hp=(.002,.018,-.034),hr=(2,0,5),fL=GUARD['fL'],fLr=GUARD['fLr'],fR=(0,0,0),wR=(-.262,-.050,.47))),(15,{**GUARD,'hp':(.004,.046,-.080),'hr':(9,0,4),'ch':(6,0,0),'wL':WLr(.026,-.026,.072)}),(22,GUARD),(30,GUARD)])
_f=DEF
def DEF(t):
    P=_f(t);pe(P,t,'L',3,9,.030);pe(P,t,'R',9,15,.034);return P
# ATAQUE (Axe Slam Attack / Axe Crusher): ergue o machado acima da cabeca, avanca com o pe esquerdo e desce a lamina ate o chao
FIRE=36
CIMA=D2(hp=(-.004,.050,-.026),hr=(-5,0,12),sp=(-5,0,5),ch=(-8,0,6),hd=(-11,0,5),wL=(.225,-.075,1.000),eL=(.20,-.95,.3),aw=(-76,-18,36),wR=(-.225,-.120,.560),eR=(-.8,.6,-.2),gR=(-8,0,0),shr=(15,3),rb=(10,14,0))
BATE=noM(D2(hp=(.012,-.140,-.130),hr=(26,0,-8),sp=(14,0,-6),ch=(10,0,-8),hd=(27,0,0),fL=(.010,-.210,0),fR=(0,0,0),fRr=(26,0),eL=(.82,.45,.25),aw=(92,-28,-37),wR=(-.270,.115,.520),eR=(-.5,.9,.2),gR=(0,0,0),shr=(3,2),rb=(26,-10,0)),(.205,-.500,.262))
BATE2=noM({**BATE,'hp':(.012,-.146,-.142),'hr':(28,0,-9),'aw':(93,-28,-37)},(.203,-.504,.262))
ATK=curve([(0,'idle'),
 (7,D2(hp=(0,-.008,-.036),hr=(6,0,-6),sp=(4,0,-3),ch=(3,0,-4),hd=(8,0,0),wL=WLr(.010,-.010,-.020),aw=AWr(8,0,-6),wR=WRr(-.01,-.02,.01),shr=(-1,-1),rb=(0,-8,0))),
 (14,D2(hp=(-.002,.018,-.022),hr=(0,0,4),sp=(0,0,2),ch=(-2,0,2),hd=(2,0,3),wL=(.215,-.230,.780),eL=(.8,-.35,-.5),aw=(-14,-18,-14),wR=(-.24,-.03,.48),shr=(8,1))),
 (22,CIMA),(29,{**CIMA,'hp':(-.004,.062,-.034),'hr':(-7,0,14),'ch':(-10,0,7),'aw':(-84,-20,38)}),
 (32,D2(hp=(.002,-.030,-.060),hr=(8,0,4),sp=(4,0,0),ch=(0,0,0),hd=(4,0,2),wL=(.215,-.150,.970),eL=(.65,-.7,.1),aw=(-34,-22,14),wR=(-.250,-.05,.54),shr=(12,3))),
 (34,D2(hp=(.008,-.105,-.110),hr=(20,0,-2),sp=(11,0,-3),ch=(7,0,-4),hd=(14,0,0),wL=(.170,-.330,.800),eL=(.9,-.1,.2),aw=(42,-26,-16),fL=(.010,-.210,0),fRr=(12,0))),
 (FIRE,BATE),(FIRE+3,BATE2),(FIRE+16,{**BATE2,'hd':(18,0,2)}),
 (FIRE+24,D2(hp=(.008,-.110,-.110),hr=(20,0,-3),sp=(10,0,-3),ch=(7,0,-3),hd=(14,0,0),wL=(.190,-.265,.600),aw=(66,-30,-42),wR=(-.262,.05,.46),shr=(2,0),rb=(12,0,0))),
 (FIRE+34,D2(hp=(.002,-.026,-.040),hr=(6,0,0),sp=(3,0,0),ch=(2,0,0),hd=(3,0,0),fL=(0,0,0),fRr=(4,0),wL=WLr(.012,-.020,.020),aw=AWr(14,0,8),eL=EL0,wR=WR0,eR=ER0,shr=(0,0),rb=(0,4,0))),
 (FIRE+43,D2(hp=(0,-.002,-.010),hr=(1,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),fR=(0,0,0),fRr=(0,0),wL=WLr(.001,-.002,.002),aw=AWr(1,0,1))),(90,'idle')])
_a=ATK
def ATK(t):
    P=_a(t);pe(P,t,'L',28,34,.050,-10);pe(P,t,'L',FIRE+24,FIRE+34,.036,-4);return P
# DANO: golpe seco no peito, pesado: recua um passo e responde com a cabeca
HIT=D2(hp=(-.008,.062,-.026),hr=(-8,-3,-8),sp=(-7,-2,-5),ch=(-9,-2,-6),hd=(-18,-6,-14),wL=WLr(.045,-.015,.050),aw=AWr(-14,10,6),wR=(-.300,.010,.500),gR=(14,0,0),shr=(9,10),rb=(-6,18,10))
DMG=curve([(0,'idle'),(3,HIT),(8,D2(hp=(-.010,.090,-.044),hr=(-6,-3,-7),sp=(-5,-2,-4),ch=(-6,-2,-5),hd=(-8,4,-18),fR=(-.012,.105,0),fRr=(0,-8),wL=WLr(.035,-.012,.035),wR=(-.300,.000,.470),rb=(0,10,6))),
 (16,D2(hp=(-.004,.062,-.050),hr=(7,0,0),sp=(5,0,0),ch=(6,0,0),hd=(14,0,0),wL=WLr(.005,-.010,-.005),aw=AWr(8,-4,-2),wR=(-.302,-.030,.460),gR=(-6,0,0),shr=(-1,1),rb=(4,-10,0))),
 (27,D2(hp=(0,.010,-.018),hr=(2,0,0),sp=(1,0,0),ch=(1,0,0),hd=(3,0,0),fR=(0,0,0),fRr=(0,0),wL=WLr(.001,-.002,.001),aw=AWr(1,0,0),wR=WRr(.002,-.004,.002),gR=(0,0,0),shr=(0,0),rb=(0,-2,0))),(36,'idle')])
_d=DMG
def DMG(t):
    P=_d(t);pe(P,t,'R',3,8,.026);pe(P,t,'R',16,27,.022);return P
# DESTROY: golpe, cambaleia, cai de joelhos, tomba de frente com o machado estendido e afunda na carta
KN=D2(hp=(-.004,.050,-.190),hr=(10,2,2),sp=(9,0,0),ch=(9,2,0),hd=(28,5,4),fR=(-.008,.200,.010),fRr=(58,-4),wL=WLr(.066,-.052,.075),aw=(46,-20,-32),wR=(-.310,-.090,.560),eR=(-.9,.5,-.3),gR=(-6,0,0),shr=(-3,-3),rb=(10,8,0))
DWN=noM(noM(D2(hp=(0,.030,-.284),hr=(80,3,3),sp=(9,0,0),ch=(4,0,0),hd=(73,-8,14),fL=(.02,.330,.020),fLr=(62,6),fR=(-.02,.350,.030),fRr=(66,-6),eL=(1.,-.2,-.2),aw=(0,-95,-14),eR=(-.26,.97,0.),gR=(-6,0,0),shr=(6,2),rb=(40,10,0),rw=(0,)),(.330,-.560,.070)),(-.430,-.200,.080),'wR')
DST=curve([(0,'idle'),(3,HIT),(10,D2(hp=(-.016,.084,-.042),hr=(-3,4,-5),sp=(-2,3,-3),ch=(-2,3,-3),hd=(5,8,-8),fR=(-.012,.105,0),fRr=(0,-8),wL=WLr(.030,-.012,.020),aw=AWr(0,6,2),wR=(-.290,-.010,.470),rb=(0,8,0))),
 (18,D2(hp=(.012,.060,-.064),hr=(7,-4,0),sp=(6,-3,0),ch=(6,-3,0),hd=(18,-6,2),fRr=(10,-8),wL=WLr(.020,-.015,.000),aw=AWr(12,-4,0),wR=(-.312,-.050,.530),shr=(0,1),rb=(4,-8,0))),
 (23,D2(wR=(-.318,-.070,.560))),(28,KN),(33,{**KN,'hp':(-.004,.052,-.180),'hd':(22,3,2)}),(39,{**KN,'hp':(0,.040,-.200),'hr':(28,2,3),'sp':(12,0,0),'hd':(36,0,8),'fL':(.01,.05,.010),'fLr':(24,4),'fR':(-.01,.235,.020),'wL':(.300,-.250,.770),'aw':(24,-58,-22),'wR':(-.290,-.080,.600)}),
 (42,noM({**KN,'hp':(0,.035,-.235),'hr':(48,3,3),'sp':(11,0,0),'ch':(7,1,0),'hd':(50,-4,11),'fL':(.014,.16,.015),'fLr':(42,5),'fR':(-.014,.285,.025),'fRr':(61,-5),'eL':(1.,0,-.2),'aw':(10,-76,-18),'wR':(-.310,-.030,.620),'shr':(3,3),'rb':(24,9,0)},(.330,-.545,.300))),
 (46,DWN),(49,{**DWN,'hp':(0,.030,-.272),'hr':(77,3,3),'hd':(66,-8,14)}),(53,DWN),(60,{**DWN,'rz':(-.01,)}),(74,{**DWN,'rz':(-.18,)}),(92,{**DWN,'rz':(-.56,)})])
_x=DST
def DST(t):
    P=_x(t);pe(P,t,'R',3,10,.026);pe(P,t,'R',18,28,.028);pe(P,t,'L',32,46,.030);return P
# SUMMON: sobe da carta encolhido, cabeca baixa e machado em pe junto ao corpo; os cascos batem no chao, ergue o machado de lado com o peito aberto e volta para a guarda
PK={**BASE,**D2(hp=(0,.010,-.040),hr=(6,0,0),sp=(7,0,0),ch=(6,0,0),hd=(30,0,0),wL=WLr(.010,-.010,.000),aw=AWr(0,0,0),wR=WRr(.010,-.020,.010),shr=(-2,-2),rb=(0,0,0))}
OPEN=D2(hp=(0,-.006,-.020),hr=(-3,0,-4),sp=(-4,0,0),ch=(-7,0,2),hd=(-14,0,4),wL=(.350,-.165,.765),eL=(.80,.35,-.60),aw=(-10,4,-36),wR=(-.300,.020,.480),eR=(-.7,.75,-.1),gR=(-8,0,0),shr=(7,7),rb=(12,10,0))
SMN=curve([(0,{**PK,'rz':(-1.12,)}),(4,{**PK,'rz':(-1.09,)}),(20,{**PK,'rz':(-.56,)}),(34,{**PK,'rz':(-.05,)}),(40,{**PK,'rz':(0,)}),(47,{**PK,'rz':(0,),'hp':(0,.018,-.085),'hr':(10,0,0),'ch':(8,0,0),'hd':(34,0,0),'wL':WLr(.012,-.020,.015)}),
 (52,D2(hp=(0,.006,-.055),hr=(4,0,-2),sp=(2,0,0),ch=(1,0,1),hd=(12,0,2),wL=(.235,-.235,.640),eL=(.9,.3,-.5),aw=(12,-12,-46))),
 (58,OPEN),(61,{**OPEN,'hp':(0,-.008,-.024),'hd':(-16,0,4)}),(71,{**OPEN,'hp':(0,-.006,-.018),'hd':(-10,0,3)}),
 (83,D2(hp=(0,-.002,-.010),hr=(0,0,0),sp=(0,0,0),ch=(-1,0,0),hd=(-1,0,0),wL=WLr(.006,-.004,.010),eL=EL0,aw=AWr(-2,1,3),wR=WRr(-.002,0,.004),eR=ER0,gR=(0,0,0),shr=(0,0),rb=(1,2,0))),(92,'idle')])
CL={'Idle':(IDLE,90,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,90,False),'Damage':(DMG,36,False),'Defense':(DEF,30,False),'Destroy':(DST,92,False),'Summon':(SMN,92,False)}
Q_,X_1,_=solve(pz(BATE));print('BATE ombro',X_1['UpperArm.L'].round(3),'punho',X_1['Hand.L'].round(3),'fio',(X_1['Axe']+Q_['Axe'].apply(AX-H['Axe'])).min(0).round(3));Q_,X_1,_=solve(pz(DWN));print('DWN ombros',X_1['UpperArm.L'].round(3),X_1['UpperArm.R'].round(3),'maos',X_1['Hand.L'].round(3),X_1['Hand.R'].round(3),'cabeca',(X_1['Head']+Q_['Head'].apply(co[dm=='Head']-H['Head'])).min(0).round(3))
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
