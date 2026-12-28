from math import sin,cos
# respiracao: as duas bocas alternam (uma abre enquanto a outra fecha), a cabeca fareja e a cauda ondula
def osc(base,N,br=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p,k=1:sin(k*a-p)+sin(p)
        P['hp']+=A([.004*S(.3),.003*S(1.1),-.007*(1-cos(a))])*br;P['hr'][1]+=.8*br*S(.2);P['hr'][0]+=.8*br*S(.9);P['ch'][0]+=-1.6*br*S(.4)
        P['h'][0]+=2.2*br*S(1.);P['h'][2]+=4.5*br*S(.8);P['h'][1]+=1.6*br*S(.4);P['j'][0]+=4.*br*S(.6,2);P['u'][0]+=7.*br*S(.6)+2.*br*S(.3,2);P['tb'][1]+=2.*br*S(.5);P['wf'][0]+=a
        return P
    return f
IDLE=osc(BASE,120)
FIMV=lambda k:{**BASE,'wf':(2*pi*k,)}   # Idle com a onda da cauda k voltas a frente (mesma pose)
# guarda: recua, abaixa, encolhe a cabeca atras do chifre e fecha as duas bocas
GUARD=D2(hp=(0,.085,-.035),hr=(-3,0,0),ch=(-2,0,0),n=(0,0,0),h=(4,0,-3),j=(-15.8,),u=(33,),tb=(-6,10),tl=(-6,24),wa=(.6,),mL=(0,),mR=(0,))
DEFI=osc({**BASE,**GUARD},60,.35);G0={k:tuple(v) for k,v in DEFI(0).items()}
DEF=curve([(0,'idle'),(6,D2(hp=(0,-.018,.016),hr=(-4,0,0),ch=(-3,0,0),h=(-18,0,2),j=(2,),u=(-10,),tb=(4,-4),tl=(6,-8))),(16,{**G0,'hp':(0,.098,-.052),'h':(8,0,-3)}),(23,G0),(30,G0)])
# ataque: o chifre junta eletricidade, o corpo arma para tras e a boca das costas solta o raio
FIRE,END=37,72
ATK=curve([(0,'idle'),
 (9,D2(hp=(0,.018,-.022),hr=(3,0,0),ch=(2,0,0),h=(7,0,-2),j=(-17,),u=(23,),tb=(4,0),tl=(-8,0),wf=(.5,))),
 (22,D2(hp=(0,.058,-.030),hr=(-5,0,0),ch=(-4,0,0),h=(-14,0,-4),j=(-14,),u=(20,),tb=(10,-4),tl=(10,-10),tr=(.35,),wf=(1.3,))),
 (32,D2(hp=(0,.074,-.036),hr=(-8,0,0),ch=(-6,0,0),h=(-20,0,-5),j=(-8,),u=(16,),tb=(14,-6),tl=(16,-14),tr=(.7,),wf=(1.9,))),
 (FIRE,D2(hp=(0,-.066,.034),hr=(8,0,0),ch=(5,0,0),h=(11,0,0),j=(-15,),u=(-12,),tb=(-8,4),tl=(-14,8),tr=(.8,),wf=(2.3,))),
 (FIRE+6,D2(hp=(0,-.052,.026),h=(8,0,0),u=(-12,),j=(-14,),wf=(2.7,))),
 (FIRE+18,D2(hp=(0,-.058,.030),h=(10,0,1),u=(-14,),tl=(-6,-6),wf=(3.6,))),
 (END-2,D2(hp=(0,-.046,.026),h=(8,0,-1),u=(-12,),tl=(-8,6),tr=(.5,),wf=(4.7,))),
 (END+7,D2(hp=(0,.014,-.010),hr=(-2,0,0),ch=(-2,0,0),h=(-9,0,0),j=(-6,),u=(14,),tb=(2,0),tl=(4,0),tr=(0,),wf=(5.4,))),
 (90,FIMV(1))])
HIT=D2(hp=(.012,.066,-.004),hr=(-9,4,6),ch=(-8,3,5),n=(-2,0,2),h=(-32,9,14),j=(9,),u=(-5,),tb=(10,8),tl=(14,-20))
DMG=curve([(0,'idle'),(3,HIT),(9,D2(hp=(.016,.080,-.030),hr=(-5,3,5),ch=(-4,2,4),h=(-17,-6,9),j=(3,),u=(4,),tb=(2,4),tl=(-4,14),wf=(1.6,))),
 (18,D2(hp=(.004,.026,-.022),hr=(4,0,0),ch=(3,0,0),n=(0,0,0),h=(4,3,-3),j=(-16,),u=(22,),tb=(-3,-2),tl=(4,-6),wf=(3.6,))),(35,FIMV(1))])
# queda: um ultimo urro com as duas bocas, as pernas cedem e ele desaba de barriga na carta
DWN=D2(hp=(-.023,-.090,-.153),hr=(1.1,-.5,.9),ch=(25,-14,12.2),n=(0,0,0),h=(-23.4,0,.2),j=(-14,),u=(23,),tb=(-10,4),tl=(-4,10),wa=(.25,),mL=(26.4,),mR=(28.9,),fL=(0,.181,0),fR=(-.066,.202,0))   # achada com queda.py
DST=curve([(0,'idle'),(3,HIT),(10,D2(hp=(.018,.076,-.028),hr=(-5,4,5),ch=(-4,3,4),h=(-16,-8,9),j=(4,),u=(2,),tb=(2,4),tl=(-4,14),wf=(1.2,))),
 (20,D2(hp=(-.008,.037,-.030),hr=(4.3,-5.2,-1),ch=(3.8,-3.3,0),n=(0,0,0),h=(3.,-6,-1),j=(-15,),u=(24,),tb=(-4,-6),tl=(6,-12),wf=(2.2,))),
 (31,D2(hp=(-.008,.034,.010),hr=(-8,-2,-2),ch=(-7,0,0),h=(-30,4,2),j=(10,),u=(-4,),tb=(8,2),tl=(16,8),tr=(.6,),wf=(3.,))),
(38,{**DWN,'hp':(-.016,-.040,-.070),'hr':(-3,-1,-1),'ch':(6,-6,6),'h':(-29,2,1),'j':(4,),'u':(4,),'tb':(0,2),'fL':(0,.075,.012),'fR':(-.028,.085,.012),'mL':(12,),'mR':(13,),'tr':(.2,),'wf':(3.3,)}),(43,{**DWN,'hp':(-.023,-.090,-.156),'h':(-26,0,0),'j':(-8,),'u':(22,),'tr':(0,),'wf':(3.5,)}),(47,{**DWN,'hp':(-.023,-.090,-.143),'h':(-24.5,1,1),'j':(-11,),'u':(23,),'wf':(3.7,)}),(53,{**DWN,'wf':(3.9,)}),(58,{**DWN,'rz':(-.02,),'wf':(4.,)}),
 (72,{**DWN,'rz':(-.20,),'wf':(4.3,)}),(85,{**DWN,'rz':(-.46,),'wf':(4.5,)}),(94,{**DWN,'rz':(-.70,),'wf':(4.6,)})])
# sobe encolhido de dentro da carta, assenta, ergue a cabeca e urra com as duas bocas
LOW=D2(hp=(.012,.035,-.046),hr=(4.7,.7,.6),ch=(2.9,0,0),h=(6.5,0,-1),j=(-17,),u=(38,),tb=(-8,8),tl=(-10,20),wa=(.6,))
SMN=curve([(0,{**LOW,'rz':(-.80,),'wf':(-4*pi,)}),(4,{**LOW,'rz':(-.78,),'wf':(-3.7*pi,)}),(20,{**LOW,'rz':(-.42,),'wf':(-2.6*pi,)}),(34,{**LOW,'rz':(-.045,),'wf':(-1.7*pi,)}),(40,{**LOW,'rz':(0,),'hp':(.010,.030,-.030),'wf':(-1.4*pi,)}),
 (47,{**LOW,'rz':(0,),'hp':(.014,.040,-.056),'hr':(5,.7,.6),'h':(4.5,0,-1),'wf':(-1.1*pi,)}),
 (56,D2(hp=(0,.016,.040),hr=(-10,0,0),ch=(-8,0,0),h=(-32,0,2),j=(10,),u=(-6,),tb=(12,-4),tl=(18,-14),wa=(1.,),tr=(.7,),wf=(-.8*pi,))),
 (64,D2(hp=(0,.014,.034),h=(-30,3,6),tl=(14,10),wf=(-.6*pi,))),
 (72,D2(hp=(0,.016,.036),h=(-31,-3,-3),tl=(12,-10),tr=(.6,),wf=(-.35*pi,))),
 (82,D2(hp=(0,.0,-.014),hr=(2,0,0),ch=(1,0,0),h=(1,0,0),j=(-16,),u=(18,),tb=(-2,0),tl=(-2,0),tr=(0,),wf=(-.12*pi,))),(92,FIMV(0))])
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,90,False),'Damage':(DMG,35,False),'Defense':(DEF,30,False),'Destroy':(DST,94,False),'Summon':(SMN,92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
