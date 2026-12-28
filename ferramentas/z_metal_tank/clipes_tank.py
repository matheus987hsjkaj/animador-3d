from math import sin,cos,pi
def osc(base,N,br=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);l=sin(a-.8)-sin(-.8);m=sin(a-1.6)-sin(-1.6)
        mo=sin(8*a)*.5+(sin(12*a+.7)-sin(.7))*.35  # motor ligado: tremor fino
        P['p'][2]+=(.006*s+.0008*mo)*br;P['r'][0]+=(1.3*l+.25*mo)*br;P['r'][1]+=.7*br*(sin(a+.5)-sin(.5));P['r'][2]+=2.2*br*(sin(a+1.3)-sin(1.3))
        P['tL'][0]+=.35*br*(1-cos(a));P['tR'][0]+=.35*br*(1-cos(2*a))
        P['gL'][0]+=(3.5*m+.5*mo)*br;P['gR'][0]+=(3.5*(sin(a-2.4)-sin(-2.4))+.5*mo)*br;P['gL'][1]+=2*br*l;P['gR'][1]+=2*br*(sin(a-1.1)-sin(-1.1));return P
    return f
IDLE=osc(BASE,90)
# DEFESA: hastes deitam para tras, corpo se encolhe entre as esteiras e as garras fincam no chao
GUARD={**BASE,**D2(p=(0,.008,-.016),r=(-3,0,0),gL=(-32,-12),gR=(-32,-12),tp=(-.5,))}
DEFI=osc(GUARD,60,.45)
DEF=curve([(0,'idle'),(6,D2(p=(0,-.004,.008),r=(-3,0,0),gL=(20,4),gR=(20,4),tp=(3.2,))),(12,{**GUARD,'p':(0,.010,-.022),'r':(-1,0,0),'gL':(-34,-12),'gR':(-34,-12),'tp':(-1.,)}),(20,GUARD),(30,GUARD)])
# ATAQUE: os paineis azuis abrem, os canhoes sobem, miram e esticam o cano; carga, duas salvas com coice; recolhe tudo e fecha
FIRE=(42,56)
HA=D2(gL=(16,-6),gR=(16,-6))  # hastes um pouco para dentro, longe dos paineis abertos
_atk=curve([(0,'idle'),(5,D2(p=(0,-.003,-.012),r=(4,0,0),tp=(-.5,),**HA)),(7,D2(ht=(6,0),p=(0,-.002,-.010))),(9,D2(ht=(40,6),tp=(.4,))),(13,D2(ht=(104,88),up=(.10,0),p=(0,.004,.004),r=(-3,0,0),tp=(1.8,))),
 (15,D2(ht=(102,104),up=(.42,.10))),(18,D2(ht=(97,100),up=(.90,.60),mi=(.05,0),p=(0,.002,-.004),r=(1,0,0),tp=(.2,))),(20,D2(ht=(100,97),up=(1.06,.98),mi=(.42,.12))),(23,D2(ht=(100,100),up=(1.,1.05),mi=(.97,.70))),
 (25,D2(up=(1,1),mi=(1.03,1.),ex=(.05,0))),(28,D2(mi=(1,1.02),ex=(1.05,.80),p=(0,-.003,-.010),r=(2.5,0,0),tp=(0,))),(30,D2(mi=(1,1),ex=(1,1.04),p=(0,0,-.004),r=(1,0,0))),(32,D2(ex=(1,1))),
 (37,D2(p=(0,.018,.002),r=(-4,0,0),tp=(3.6,))),(FIRE[0]-1,D2(p=(0,-.008,-.016),r=(5,0,0),tp=(0,))),(FIRE[0],D2(p=(0,-.008,-.014),r=(4,0,0),rc=(0,0))),
 (FIRE[0]+2,D2(p=(0,.022,.004),r=(-6,0,0),tp=(4.8,),rc=(.055,.055))),(FIRE[0]+5,D2(p=(0,.020,.002),r=(-4,0,0),tp=(3.6,),rc=(.030,.030))),(FIRE[0]+10,D2(p=(0,-.002,-.010),r=(3,0,0),tp=(0,),rc=(0,0))),
 (FIRE[1]-1,D2(p=(0,-.006,-.014),r=(4,0,0),tp=(0,))),(FIRE[1],D2(p=(0,-.006,-.012),r=(3.5,0,0),rc=(0,0))),(FIRE[1]+2,D2(p=(0,.024,.005),r=(-7,0,0),tp=(5.6,),rc=(.060,.060))),(FIRE[1]+5,D2(p=(0,.020,.002),r=(-4,0,0),tp=(4.,),rc=(.034,.034))),
 (FIRE[1]+11,D2(p=(0,-.003,-.012),r=(4,0,0),tp=(0,),rc=(0,0),ex=(1,1))),(FIRE[1]+15,D2(p=(0,.001,.001),r=(-1,0,0),ex=(.10,.55),tp=(.4,))),(FIRE[1]+17,D2(ex=(0,.10),mi=(1,1))),(FIRE[1]+20,D2(ex=(0,0),mi=(.45,.80),up=(1,1),r=(.3,0,0),tp=(0,))),
 (FIRE[1]+23,D2(mi=(.04,.25),up=(.80,1.))),(FIRE[1]+25,D2(mi=(0,.04),up=(.42,.80),ht=(100,100))),(FIRE[1]+28,D2(mi=(0,0),up=(.03,.25),ht=(97,100))),(FIRE[1]+30,D2(up=(0,.03),ht=(72,97))),(FIRE[1]+33,D2(up=(0,0),ht=(12,62))),
 (FIRE[1]+35,D2(ht=(0,14),p=(0,0,-.006),r=(1.2,0,0))),(FIRE[1]+37,D2(ht=(2.5,0),p=(0,0,-.007),r=(1.4,0,0))),(FIRE[1]+39,D2(ht=(0,2.5),p=(0,0,.001),r=(-.4,0,0),gL=(12,-2),gR=(12,-2))),(FIRE[1]+41,D2(ht=(0,0))),(104,'idle')])
def ATK(t):  # tremor curto na carga
    P=_atk(t);k=np.interp(t,[30,FIRE[0]-1,FIRE[0]+1],[0,1,0]);P={q:v.copy() for q,v in P.items()}
    P['p'][2]+=.0016*k*sin(t*2.7);P['p'][0]+=.0012*k*sin(t*2.1+1);P['r'][1]+=.45*k*sin(t*2.3);P['r'][0]+=.35*k*sin(t*2.9+2);return P
# DANO: golpe de frente, o tanque empina para tras e volta batendo
DMG=curve([(0,'idle'),(3,D2(p=(.004,.016,.006),r=(-8,3,4),gL=(2,4),gR=(4,2),tp=(4.4,),tR=(1.4,))),(8,D2(p=(.004,.020,.002),r=(-6,2,3),gL=(6,4),gR=(8,2),tp=(5.6,),tR=(1.2,))),(14,D2(p=(.002,-.002,-.012),r=(5,-1,1),gL=(22,2),gR=(22,0),tp=(0,),tR=(0,))),
 (19,D2(p=(0,-.001,.003),r=(-1.5,.5,-.5),gL=(8,1),gR=(8,1),tp=(.8,))),(25,D2(p=(0,.0,-.002),r=(.8,0,0),gL=(14,0),gR=(14,0),tp=(0,))),(34,'idle')])
# DESTROY: golpe, solavancos com faiscas, um lado cede, o corpo despenca entre as esteiras, hastes tombam, afunda na carta
SLUMP=D2(p=(0,-.004,-.030),r=(11,-5,-3),gL=(42,24),gR=(47,-4),tp=(-1.2,),tL=(0,),tR=(0,))
DST=curve([(0,'idle'),(3,D2(p=(.004,.018,.008),r=(-9,4,5),gL=(2,8),gR=(4,3),tp=(6.5,),tL=(2.,))),(10,D2(p=(0,.0,-.012),r=(5,-3,-2),gL=(26,4),gR=(24,0),tp=(0,),tL=(0,))),
 (15,D2(p=(.003,.006,.002),r=(-4,4,3),gL=(8,10),gR=(14,-2),tR=(3.,))),(20,D2(p=(0,.002,-.010),r=(3,-2,-1),gL=(20,12),gR=(20,-2),tR=(0,))),(24,D2(p=(0,.002,-.006),r=(0,-1,-1),tL=(2.,))),
 (30,{**SLUMP,'p':(0,-.006,-.036),'r':(13,-5,-3),'tp':(-2.,)}),(34,{**SLUMP,'r':(10,-5,-3),'p':(0,-.004,-.026),'tp':(-.7,)}),(39,SLUMP),
 (53,SLUMP),(66,{**SLUMP,'rz':(-.18,)}),(80,{**SLUMP,'rz':(-.50,)}),(92,{**SLUMP,'rz':(-.68,)})])
# SUMMON: sobe de dentro da carta com as hastes recolhidas, assenta, empina e bate as garras, ergue as hastes
PK=D2(p=(0,0,-.010),r=(-2,0,0),gL=(-30,-12),gR=(-30,-12))
SMN=curve([(0,{**PK,'rz':(-.66,)}),(4,{**PK,'rz':(-.65,)}),(20,{**PK,'rz':(-.36,)}),(34,{**PK,'rz':(-.05,)}),(41,{**PK,'rz':(0,),'p':(0,0,.002)}),
 (46,{**PK,'p':(0,.002,-.018),'r':(3,0,0)}),(56,D2(p=(0,.004,.006),r=(-4,0,0),gL=(-6,6),gR=(-6,6),tp=(6.5,))),(62,D2(p=(0,-.003,-.018),r=(5,0,0),gL=(26,0),gR=(26,0),tp=(0,))),
 (67,D2(p=(0,0,.004),r=(-1.5,0,0),gL=(6,3),gR=(6,3),tp=(.7,))),(73,D2(p=(0,0,-.002),r=(.8,0,0),gL=(15,0),gR=(15,0),tp=(0,))),(82,D2(p=(0,0,.001),r=(-.2,0,0),gL=(11,0),gR=(11,0))),(92,'idle')])
CL={'Idle':(IDLE,90,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,104,False),'Damage':(DMG,34,False),'Defense':(DEF,30,False),'Destroy':(DST,92,False),'Summon':(SMN,92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
