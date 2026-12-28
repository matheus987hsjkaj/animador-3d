from math import sin,cos
def pe(P,t,s,t0,t1,h,g=0.):  # levanta o pe enquanto ele anda
    if t0<t<t1:k=sin(pi*(t-t0)/(t1-t0))**.6;P['f'+s][2]+=h*k;P[f'f{s}r'][0]+=g*k
def V(a,b):return tuple(A(a,float)+A(b,float))
WLr=lambda *d:V(WL0,d)
WRr=lambda *d:V(WR0,d)
AWr=lambda *d:V(AW0,d)
PJ=json.load(open('/root/w/poses_tigre.json')) if os.path.exists('/root/w/poses_tigre.json') else {}
def aj(n,P):  # troca os canais ajustados por aj_tigre.py (pose sem cruzamento)
    return {**P,**{k:tuple(v) for k,v in PJ.get(n,{}).items() if k in BASE}}
def pz(P):return {k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**P}.items()}
def noM(P,alvo,w='wR'):  # pulso pedido no espaco do mundo -> espaco do peito
    Q,X,_=solve(pz(P));P=dict(P);P[w]=tuple(H['Chest']+Q['Chest'].inv().apply(A(alvo,float)-X['Chest']));return P
BASE.update(D2(hp=(.004,.006,-.026),hr=(3,0,-3),sp=(3,0,-1),ch=(1,0,-2),hd=(4,0,1),fL=(.012,-.030,0),fLr=(0,6),fR=(-.012,.024,0),fRr=(0,-8),wL=WLr(.022,-.050,.030),eL=V(EL0,(.35,.15,0)),gL=(-6,0,0),fg=(10,),jw=(-9,)))
curve=fcurva(BASE)
def osc(base,N,n=2,br=1.):  # respiracao de fera: rapida no peito, ombros sobem, garras abrem e fecham, a cabeca vigia
    def f(t):
        a=2*pi*n*t/N;w=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);S=lambda p:sin(a-p)+sin(p)
        P['hp']+=A([.004*sin(w),0,-.0045*(1-cos(a))])*br;P['ch'][0]+=-1.7*br*s;P['sp'][0]+=-.8*br*s;P['shr']+=1.8*br*s;P['hd'][0]+=1.5*br*S(.6);P['hd'][2]+=3.6*br*sin(w)+1.*br*sin(2*w);P['ch'][2]+=1.2*br*sin(w)
        P['jw'][0]+=3.2*br*S(.4);P['wL']+=A([.003,-.005,.006])*br*S(.8);P['gL'][0]+=3.*br*S(1.2);P['fg'][0]+=7*br*S(1.4);P['wR']+=A([-.001,-.003,.005])*br*S(.7);P['aw'][0]+=-1.2*br*S(1.0);P['aw'][1]+=.9*br*S(.8)
        return P
    return f
IDLE=osc(BASE,120)
# DEFESA: base larga e baixa, o cabo atravessado na frente do peito com as duas maos, lamina no alto a direita dele
GUARD={**BASE,**D2(hp=(-.004,.034,-.080),hr=(8,0,-4),sp=(5,0,0),ch=(4,0,0),hd=(10,0,0),jw=(2,),fL=(.030,-.052,0),fLr=(0,8),fR=(-.030,.050,0),fRr=(0,-10),wR=(-.150,-.165,.675),eR=(-.85,.25,-.45),aw=(4,-38,-8),gw=(1,),gp=(.185,),ga=(0,),wL=(.120,-.170,.560),eL=(.85,.25,-.45),shr=(4,4))}
GUARD=aj('GUARD',GUARD)
DEFI=osc(GUARD,60,1,.5)
DEF=curve([(0,'idle'),(5,D2(hp=(0,.004,-.018),hr=(-2,0,-6),sp=(-2,0,0),ch=(-3,0,-3),hd=(-1,0,3),jw=(-4,),wR=WRr(-.015,-.020,.035),aw=AWr(-8,-6,-8),wL=WLr(.045,-.070,.080),gL=(-14,0,0),fg=(-8,),fL=BASE['fL'],fR=BASE['fR'])),
 (10,D2(hp=(-.002,.018,-.050),hr=(3,0,-6),fL=GUARD['fL'],fLr=GUARD['fLr'],wR=(-.200,-.130,.670),aw=(0,-24,-12),wL=(.185,-.165,.570),fg=(4,))),(15,{**GUARD,'hp':(-.004,.040,-.092),'hr':(10,0,-4),'gw':(.96,)}),(19,GUARD),(30,GUARD)])
_f=DEF
def DEF(t):
    P=_f(t);pe(P,t,'L',3,10,.032);pe(P,t,'R',9,16,.036);return P
# ATAQUE: agacha como fera com o machado puxado para tras, salta e corta de cima para baixo, da direita para a esquerda dele; o corte solta tres garras de energia
FIRE=34;WLB=(.330,.130,.640)
CR=noM(D2(hp=(-.010,.075,-.165),hr=(26,0,-12),sp=(10,0,-6),ch=(8,0,-8),hd=(12,0,0),jw=(-6,),fL=BASE['fL'],fR=(-.030,.130,0),fRr=(24,-10),aw=(-58,4,4),wR=(-.325,-.030,.850),eR=(-.85,.10,-.50),eL=(.85,.45,.1),gL=(-30,0,0),fg=(-10,),shr=(2,8)),(.185,-.250,.330),'wL')
CR=aj('CR',CR)
AR=D2(hp=(-.004,-.210,.075),hr=(4,0,-6),sp=(-3,0,-3),ch=(-8,0,-8),hd=(6,0,0),jw=(14,),fL=(.020,-.360,.150),fLr=(-14,6),fR=(-.030,-.030,.120),fRr=(44,-8),wR=(-.225,-.060,.990),eR=(-.25,-.90,.35),aw=(-62,16,-10),wL=(.235,-.215,.640),eL=(.8,.4,-.4),gL=(-34,0,0),fg=(-14,),shr=(6,16))
AR=aj('AR',AR)
CT=noM(D2(hp=(.016,-.330,-.105),hr=(20,0,10),sp=(10,0,6),ch=(9,0,8),hd=(12,0,0),jw=(16,),fL=(.026,-.440,0),fLr=(0,6),fR=(-.030,-.130,0),fRr=(30,-10),eR=(-.6,.2,-.7),aw=(78,-14,24),wL=WLB,eL=(.5,.8,-.2),gL=(-10,0,0),fg=(-14,),shr=(5,4)),(-.200,-.590,.500))
CT=aj('CT',CT)
CF=noM({**CT,**D2(hp=(.022,-.345,-.135),hr=(25,0,16),sp=(12,0,8),ch=(10,0,11),aw=(112,-10,40),jw=(12,))},(-.130,-.590,.400))
CF=aj('CF',CF)
ATK=curve([(0,'idle'),(5,D2(hp=(0,.010,-.050),hr=(8,0,-6),sp=(4,0,-2),ch=(3,0,-4),hd=(8,0,2),jw=(-12,),wR=WRr(-.030,-.010,.030),aw=AWr(-16,2,2),wL=WLr(.010,-.040,.050),fg=(-4,))),
 (13,CR),(23,{**CR,'hp':(-.012,.092,-.180),'jw':(-12,),'hr':(28,0,-14)}),(27,{**CR,'hp':(-.008,-.040,-.070),'hr':(22,0,-10),'fRr':(46,-10),'jw':(4,),'fL':(.014,-.10,.03)}),
 (31,AR),(FIRE,CT),(FIRE+3,CF),(FIRE+9,{**CF,'hp':(.022,-.340,-.142)}),(FIRE+15,{**CF,'hp':(.020,-.330,-.140),'jw':(0,),'hd':(9,0,0)}),
 (FIRE+22,D2(hp=(.004,-.150,.020),hr=(8,0,4),sp=(4,0,2),ch=(2,0,2),hd=(6,0,0),jw=(-6,),fL=(.018,-.260,.070),fLr=(18,6),fR=(-.020,-.060,.070),fRr=(26,-8),wR=(-.215,-.130,.640),eR=(-.8,.3,-.5),aw=(52,-10,10),wL=WLr(.060,-.030,.060),eL=(.8,.5,-.2),shr=(2,2))),
 (FIRE+28,D2(hp=(.002,.022,-.075),hr=(8,0,-4),sp=(5,0,0),ch=(3,0,-2),hd=(8,0,3),jw=(-9,),fL=BASE['fL'],fLr=BASE['fLr'],fR=BASE['fR'],fRr=BASE['fRr'],wR=WRr(.006,-.020,-.010),eR=ER0,aw=AWr(14,0,0),wL=WLr(.030,-.055,.040),eL=BASE['eL'],gL=BASE['gL'],fg=BASE['fg'],shr=(0,0))),
 (FIRE+39,D2(hp=(.004,.004,-.020),hr=(2,0,-3),sp=(2,0,-1),ch=(0,0,-2),hd=(3,0,4),wR=WRr(0,-.002,.003),aw=AWr(-2,0,0),wL=WLr(.022,-.050,.032))),(84,'idle')])
_a=ATK
def ATK(t):
    P=_a(t);pe(P,t,'R',4,14,.034);pe(P,t,'L',22.5,28,.022);pe(P,t,'R',26,36,.036);pe(P,t,'L',48.5,54,.022);pe(P,t,'R',48.5,55,.026);pe(P,t,'L',56,66,.024);pe(P,t,'R',56,65,.022);return P
# DANO: golpe seco no peito, leve e agil: dobra para tras, recua um passo e volta mostrando os dentes
HIT=D2(hp=(.008,.062,-.034),hr=(-9,3,9),sp=(-8,2,5),ch=(-10,2,7),hd=(-20,5,14),jw=(14,),wR=WRr(-.030,-.010,.040),aw=AWr(-14,-8,-6),wL=(.315,-.060,.600),eL=(.7,.6,-.3),gL=(-24,0,0),fg=(-14,),shr=(10,9))
HIT=aj('HIT',HIT)
DMG=curve([(0,'idle'),(3,HIT),(8,D2(hp=(.010,.100,-.056),hr=(-6,3,8),sp=(-5,2,4),ch=(-6,2,5),hd=(-8,-4,18),jw=(8,),fL=(.020,.075,0),fLr=(0,10),wR=WRr(-.025,-.010,.028),wL=(.320,-.050,.570))),
 (15,D2(hp=(.004,.062,-.066),hr=(9,0,0),sp=(6,0,0),ch=(6,0,0),hd=(12,0,2),jw=(6,),wR=WRr(.004,-.010,-.006),aw=AWr(8,3,2),wL=(.290,-.090,.500),gL=(-10,0,0),fg=(2,),shr=(0,0))),
 (26,D2(hp=(.004,.012,-.034),hr=(4,0,-3),sp=(4,0,-1),ch=(2,0,-2),hd=(6,0,4),jw=(-8,),fL=BASE['fL'],fLr=BASE['fLr'],wR=WRr(0,-.002,0),aw=AWr(1,0,0),wL=WLr(.022,-.052,.030),eL=BASE['eL'],gL=BASE['gL'],fg=BASE['fg'])),(35,'idle')])
_d=DMG
def DMG(t):
    P=_d(t);pe(P,t,'L',3,8,.028);pe(P,t,'L',15,26,.024);return P
# DESTROY: golpe, cambaleia, cai de joelhos apoiado no machado, tomba de frente e afunda na carta
KN=noM(D2(hp=(.004,.050,-.200),hr=(10,-2,-2),sp=(9,0,0),ch=(9,-2,0),hd=(26,-5,-4),jw=(-2,),fL=(.008,.190,.010),fLr=(56,4),fR=(-.012,.024,0),fRr=(0,-8),aw=AWr(8,2,0),eR=(-.85,.45,.3),wL=(.310,-.090,.540),eL=(.9,.5,-.3),gL=(-6,0,0),fg=(6,),shr=(-3,5),sk=(0,0)),(-.265,-.215,.488))
KN=aj('KN',KN)
DWN=noM(noM(D2(hp=(0,.030,-.330),hr=(80,-3,-3),sp=(9,0,0),ch=(4,0,0),hd=(70,8,-14),jw=(-12,),fR=(-.02,.300,.020),fRr=(60,-6),fL=(.02,.320,.030),fLr=(64,6),eR=(-1.,-.2,-.2),aw=(90,0,14),ax=(-10,),eL=(.26,.97,0.),gL=(-6,0,0),fg=(8,),shr=(2,6),sk=(-28,0)),(-.330,-.500,.070)),(.400,-.200,.070),'wL')
DWN=aj('DWN',DWN)
DST=curve([(0,'idle'),(3,HIT),(10,D2(hp=(.016,.092,-.052),hr=(-3,-4,6),sp=(-2,-3,3),ch=(-2,-3,3),hd=(5,-8,8),jw=(6,),fL=(.020,.075,0),fLr=(0,10),wR=WRr(-.020,-.010,.020),aw=AWr(0,-6,-2),wL=(.300,-.060,.500))),
 (18,D2(hp=(-.012,.066,-.074),hr=(8,4,0),sp=(6,3,0),ch=(6,3,0),hd=(18,6,-2),jw=(0,),fLr=(10,10),wR=WRr(-.015,-.015,.000),aw=AWr(12,4,0),wL=(.305,-.070,.520),shr=(1,0))),
 (28,KN),(33,{**KN,'hp':(.004,.052,-.190),'hd':(21,-3,-2)}),(39,{**KN,'hp':(0,.040,-.215),'hr':(28,-2,-3),'sp':(12,0,0),'hd':(36,0,-8),'fR':(-.01,.05,.010),'fRr':(24,-4),'fL':(.01,.215,.020),'wR':(-.300,-.200,.700),'aw':(46,2,-10),'ax':(0,),'wL':(.290,-.080,.590)}),
 (42,noM({**KN,'hp':(0,.035,-.260),'hr':(48,-3,-3),'sp':(11,0,0),'ch':(7,-1,0),'hd':(48,4,-11),'fR':(-.014,.15,.015),'fRr':(42,-5),'fL':(.014,.255,.025),'fLr':(59,5),'eR':(-1.,0,-.2),'aw':(66,1,4),'ax':(-5,),'wL':(.310,-.030,.610),'shr':(3,3)},(-.320,-.400,.270))),
 (46,DWN),(49,{**DWN,'hp':(0,.030,-.318),'hr':(77,-3,-3),'hd':(64,8,-14)}),(53,DWN),(60,{**DWN,'rz':(-.01,)}),(74,{**DWN,'rz':(-.18,)}),(92,{**DWN,'rz':(-.56,)})])
_x=DST
def DST(t):
    P=_x(t);pe(P,t,'L',3,10,.028);pe(P,t,'L',17.5,28.5,.034);pe(P,t,'L',34,44,.024);pe(P,t,'R',32,46,.034);pe(P,t,'L',42,49,.022);return P
# SUMMON: sobe da carta agachado, cabeca baixa e machado em pe; ergue o machado para o alto, garra aberta a frente e ruge
PK={**BASE,**D2(hp=(0,.026,-.120),hr=(16,0,-4),sp=(9,0,0),ch=(8,0,0),hd=(40,0,0),jw=(-14,),wR=WRr(.010,-.030,.020),aw=AWr(0,0,0),wL=(.225,-.110,.520),eL=(.85,.5,0),fg=(14,),shr=(-2,-2))}
PK=aj('PK',PK)
OPEN=D2(hp=(0,-.010,-.052),hr=(2,0,6),sp=(-4,0,3),ch=(-9,0,5),hd=(-7,0,-2),jw=(17,),wR=(-.300,.000,.940),eR=(-.80,.20,-.50),aw=(-18,-16,0),wL=(.310,-.150,.640),eL=(.75,.55,-.35),gL=(-30,0,0),fg=(-16,),shr=(5,14))
OPEN=aj('OPEN',OPEN)
SMN=curve([(0,{**PK,'rz':(-1.12,)}),(4,{**PK,'rz':(-1.09,)}),(20,{**PK,'rz':(-.56,)}),(34,{**PK,'rz':(-.05,)}),(40,{**PK,'rz':(0,)}),(47,{**PK,'rz':(0,),'hp':(0,.036,-.165),'hr':(21,0,-6),'hd':(44,0,0)}),
 (52,D2(hp=(0,.016,-.090),hr=(10,0,-2),sp=(2,0,0),ch=(1,0,0),hd=(20,0,0),jw=(-4,),wR=(-.290,-.090,.700),eR=(-.85,.35,-.4),aw=(6,-6,-6),wL=(.280,-.150,.560),gL=(-14,0,0),fg=(0,),shr=(0,5))),
 (58,OPEN),(61,{**OPEN,'hp':(0,-.012,-.058),'hd':(-9,0,-2),'jw':(19,)}),(71,{**OPEN,'hp':(0,-.010,-.052),'hd':(-5,0,0),'jw':(15,)}),
 (82,D2(hp=(.004,.004,-.032),hr=(3,0,-2),sp=(3,0,-1),ch=(1,0,-2),hd=(4,0,3),jw=(-7,),wR=WRr(-.004,-.004,.012),eR=ER0,aw=AWr(-2,0,0),wL=WLr(.026,-.056,.036),eL=BASE['eL'],gL=(-9,0,0),fg=(6,),shr=(0,1))),(92,'idle')])
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,84,False),'Damage':(DMG,35,False),'Defense':(DEF,30,False),'Destroy':(DST,92,False),'Summon':(SMN,92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
