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
# ATAQUE: empina devagar enquanto as hastes se juntam e carregam, bate as garras no chao e o olho dispara um raio continuo
FIRE,FIM=40,75
_atk=curve([(0,'idle'),(6,D2(p=(0,-.003,-.012),r=(4,0,0),gL=(24,-2),gR=(24,-2),tp=(-.5,))),(14,D2(p=(0,.010,-.002),r=(-2,0,0),gL=(30,-20),gR=(30,-20),tp=(3.5,))),
 (28,D2(p=(0,.022,.006),r=(-5,0,0),gL=(36,-24),gR=(36,-24),tp=(8.2,))),(34,D2(p=(0,.026,.007),r=(-6,0,0),tp=(9.,))),
 (FIRE-1,D2(p=(0,-.010,-.020),r=(6,0,0),gL=(32,-20),gR=(32,-20),tp=(0,))),(FIRE,D2(p=(0,-.012,-.018),r=(5,0,0))),(FIRE+3,D2(p=(0,.018,-.002),r=(-3,0,0),gL=(20,-14),gR=(20,-14),tp=(3.4,))),(FIRE+8,D2(p=(0,.014,-.004),r=(-1.6,0,0),gL=(26,-18),gR=(26,-18),tp=(2.,))),
 (FIRE+20,D2(p=(0,.017,-.003),r=(-1.8,0,0),tp=(2.5,))),(FIM-2,D2(p=(0,.014,-.002),r=(-1.2,0,0),gL=(26,-16),gR=(26,-16),tp=(1.8,))),(FIM+4,D2(p=(0,-.004,-.010),r=(4,0,0),gL=(24,-4),gR=(24,-4),tp=(-.4,))),
 (FIM+10,D2(p=(0,.001,.002),r=(-1.2,0,0),gL=(6,2),gR=(6,2),tp=(.3,))),(FIM+16,D2(p=(0,0,-.001),r=(.4,0,0),gL=(14,0),gR=(14,0),tp=(0,))),(96,'idle')])
def ATK(t):  # tremor: cresce na carga, forte no raio
    P=_atk(t);k=np.interp(t,[12,34,FIRE-2,FIRE+2,FIM-3,FIM+3],[0,1,.6,1.6,1.1,0]);P={q:v.copy() for q,v in P.items()}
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
CL={'Idle':(IDLE,90,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,96,False),'Damage':(DMG,34,False),'Defense':(DEF,30,False),'Destroy':(DST,92,False),'Summon':(SMN,92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
