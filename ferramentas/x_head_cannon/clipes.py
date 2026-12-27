from math import sin,cos,pi
# canal: p posicao do corpo (x,y,z); r giro do corpo (pitch+ = inclina para a frente, roll, yaw)
# hd cabeca; cL/cR canhao (elevacao em graus sobre o horizonte), rc recuo do cano; uL/uR ombro; fL/fR cotovelo (pitch,roll,yaw; valores para o lado esquerdo, direito espelha)
HOV=.085
BASE=dict(p=(0,0,HOV),r=(5,0,0),hd=(0,0,0),cL=(40,),cR=(40,),rc=(0,0),uL=(-6,-4,0),uR=(-6,-4,0),fL=(-14,0,0),fR=(-14,0,0),rz=(0,))
def osc(base,N,br=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);l=sin(a-.8)-sin(-.8);m=sin(a-1.4)-sin(-1.4)
        P['p'][2]+=.014*br*s;P['r'][0]+=.9*br*l;P['r'][1]+=.8*br*(sin(a+.5)-sin(.5))*.6;P['hd'][0]+=-1.2*br*m;P['hd'][2]+=3*br*(sin(a+.9)-sin(.9))
        for k in('uL','uR'):P[k][0]+=2.0*br*m;P[k][1]+=-1.3*br*l
        for k in('fL','fR'):P[k][0]+=-2.6*br*(sin(a-1.9)-sin(-1.9))
        P['cL'][0]+=1.6*br*l;P['cR'][0]+=1.6*br*(sin(a-1.1)-sin(-1.1));return P
    return f
IDLE=osc(BASE,90)
GUARD={**BASE,**D2(p=(0,.05,HOV-.015),r=(9,0,0),hd=(4,0,0),cL=(80,),cR=(80,),uL=(-40,1.5,-10.7),uR=(-40,1.5,-10.7),fL=(-46.5,2.4,-15),fR=(-46.5,2.4,-15))}
DEFI=osc(GUARD,60,.55)
DEF=curve([(0,'idle'),(5,D2(p=(0,.02,HOV+.02),r=(-2,0,0),cL=(50,),cR=(52,),uL=(-2,-9,4),uR=(-2,-9,4),fL=(-20,0,4),fR=(-20,0,4))),
 (13,{**GUARD,'p':(0,.065,HOV-.035),'r':(12,0,0),'cL':(84,),'cR':(83,),'uL':(-43,1,-10),'uR':(-43,1,-10),'fL':(-47,2.4,-14),'fR':(-47,2.4,-14)}),(21,GUARD),(30,GUARD)])
# ATAQUE: abre e recua erguendo os canhoes, abaixa e trava a mira, carrega, dispara os dois juntos com coice
AIM=D2(p=(0,.04,HOV+.005),r=(7,0,0),hd=(-5,0,0),cL=(8,),cR=(8,),uL=(10,-7,6),uR=(10,-7,6),fL=(-34,0,0),fR=(-34,0,0))
FIRE=40
ATK=curve([(0,'idle'),(10,D2(p=(0,.05,HOV+.03),r=(-7,0,0),hd=(5,0,0),cL=(66,),cR=(66,),uL=(-16,-8,2),uR=(-16,-8,2),fL=(-26,0,0),fR=(-26,0,0))),
 (18,D2(p=(0,-.035,HOV-.012),r=(12,0,0),hd=(-9,0,0),cL=(3,),cR=(3,),uL=(8,-7,5),uR=(8,-7,5),fL=(-36,0,0),fR=(-36,0,0))),
 (22,D2(p=(0,-.02,HOV),r=(8,0,0),cL=(11,),cR=(11,),hd=(-6,0,0))),(25,AIM),(FIRE-3,{**AIM,'p':(0,.055,HOV-.008),'r':(9,0,0),'hd':(-7,0,0)}),
 (FIRE,{**AIM,'p':(0,.05,HOV-.008),'r':(9,0,0),'hd':(-7,0,0)}),
 (FIRE+2,D2(p=(0,.11,HOV+.02),r=(-6,0,0),hd=(9,0,0),cL=(14,),cR=(14,),rc=(.055,.055),uL=(-20,-12,8),uR=(-20,-12,8),fL=(-20,0,0),fR=(-20,0,0))),
 (FIRE+6,D2(p=(0,.165,HOV+.035),r=(-12,0,0),hd=(8,0,0),cL=(22,),cR=(22,),rc=(.045,.045),uL=(-26,-13,8),uR=(-26,-13,8),fL=(-30,0,0),fR=(-30,0,0))),
 (FIRE+16,D2(p=(0,.12,HOV+.0),r=(7,0,0),hd=(-3,0,0),cL=(24,),cR=(24,),rc=(0,0),uL=(0,-5,3),uR=(0,-5,3),fL=(-10,0,0),fR=(-10,0,0))),
 (FIRE+28,D2(p=(0,.025,HOV+.008),r=(4,0,0),hd=(0,0,0),cL=(42,),cR=(42,),uL=(-8,-4,0),uR=(-8,-4,0),fL=(-16,0,0),fR=(-16,0,0))),(80,'idle')])
DMG=curve([(0,'idle'),(3,D2(p=(.015,.085,HOV+.015),r=(-15,5,9),hd=(-14,4,10),cL=(58,),cR=(50,),uL=(-20,-12,6),uR=(-12,-9,4),fL=(-32,0,0),fR=(-26,0,0))),
 (8,D2(p=(.02,.14,HOV-.01),r=(-11,4,8),hd=(-3,2,6),cL=(52,),cR=(47,),uL=(-14,-9,4),uR=(-8,-7,3),fL=(-12,0,0),fR=(-10,0,0))),
 (17,D2(p=(.008,.075,HOV-.02),r=(9,-1,-2),hd=(5,0,0),cL=(33,),cR=(35,),uL=(1,-3,0),uR=(-1,-3,0),fL=(-8,0,0),fR=(-9,0,0))),(26,D2(p=(.002,.015,HOV+.006),r=(4,0,0),hd=(-1,0,0),cL=(41,),cR=(41,),uL=(-7,-4,0),uR=(-7,-4,0),fL=(-16,0,0),fR=(-16,0,0))),(34,'idle')])
# DESTROY: leva o golpe, perde a sustentacao aos trancos, cai com a bola na carta, tomba para a frente, desliga e afunda
G0=-.045
DOWN=D2(p=(0,.0,G0+.012),r=(20,-6,-5),hd=(20,-6,-4),cL=(4,),cR=(-6,),uL=(-22,-6,0),uR=(-26,-7,0),fL=(-16,0,0),fR=(-38,0,0))
DST=curve([(0,'idle'),(3,D2(p=(.015,.085,HOV+.02),r=(-17,6,10),hd=(-18,5,12),cL=(62,),cR=(52,),uL=(-22,-13,6),uR=(-14,-9,4),fL=(-34,0,0),fR=(-26,0,0))),
 (9,D2(p=(.02,.11,HOV-.03),r=(-6,-5,2),hd=(-2,-6,0),cL=(46,),cR=(56,),uL=(-10,-8,3),uR=(-16,-10,4),fL=(-10,0,0),fR=(-16,0,0))),
 (14,D2(p=(.01,.09,HOV+.012),r=(-3,6,4),hd=(6,7,8),cL=(52,),cR=(44,),uL=(-14,-10,3),uR=(-8,-7,3))),
 (19,D2(p=(.0,.06,HOV+.0),r=(2,-4,0),hd=(10,-4,-4),cL=(44,),cR=(48,))),
 (26,D2(p=(0,.02,G0),r=(9,-2,-2),hd=(18,-2,-2),cL=(30,),cR=(24,),uL=(-22,-7,0),uR=(-22,-7,0),fL=(-10,0,0),fR=(-12,0,0))),
 (30,D2(p=(0,.012,G0+.018),r=(8,-5,-3),hd=(12,-4,-3),cL=(34,),cR=(26,))),
 (35,{**DOWN,'r':(19,-5,-4)}),(40,{**DOWN,'r':(17,-5,-4),'cL':(8,),'cR':(-1,)}),(46,DOWN),(56,{**DOWN,'hd':(22,-6,-4),'rz':(-.02,)}),
 (68,{**DOWN,'hd':(23,-6,-4),'rz':(-.33,)}),(82,{**DOWN,'hd':(23,-6,-4),'rz':(-.93,)}),(90,{**DOWN,'hd':(23,-6,-4),'rz':(-1.15,)})])
# SUMMON: sobe da carta compacto, canhoes na vertical e cabeca baixa; passa do ponto, abre os bracos, gira a cabeca e baixa os canhoes
PK=D2(p=(0,0,HOV-.01),r=(3,0,0),hd=(22,0,0),cL=(84,),cR=(84,),uL=(-8,2,-3),uR=(-8,2,-3),fL=(-20,0,-8),fR=(-20,0,-8))
SMN=curve([(0,{**PK,'rz':(-1.25,)}),(4,{**PK,'rz':(-1.22,)}),(20,{**PK,'rz':(-.66,)}),(36,{**PK,'rz':(-.05,)}),(43,{**PK,'rz':(.0,),'p':(0,0,HOV+.035),'hd':(18,0,0)}),
 (51,{**PK,'rz':(0,),'p':(0,0,HOV-.02),'r':(7,0,0),'hd':(12,0,0),'uL':(-14,-2,-2),'uR':(-14,-2,-2)}),
 (59,D2(p=(0,.02,HOV+.018),r=(-5,0,0),hd=(-6,0,0),cL=(72,),cR=(74,),uL=(-24,-13,8),uR=(-24,-13,8),fL=(-34,0,4),fR=(-34,0,4))),
 (66,D2(p=(0,-.01,HOV-.012),r=(9,0,0),hd=(1,0,0),cL=(34,),cR=(56,),uL=(0,-6,2),uR=(0,-6,2),fL=(-8,0,0),fR=(-8,0,0))),
 (71,D2(p=(0,-.004,HOV-.002),r=(6,0,0),cL=(43,),cR=(34,))),(78,D2(p=(0,0,HOV+.004),r=(4.5,0,0),cL=(40,),cR=(42,),uL=(-7,-4,0),uR=(-7,-4,0),fL=(-15,0,0),fR=(-15,0,0))),(90,'idle')])
CL={'Idle':(IDLE,90,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,80,False),'Damage':(DMG,34,False),'Defense':(DEF,30,False),'Destroy':(DST,90,False),'Summon':(SMN,90,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
