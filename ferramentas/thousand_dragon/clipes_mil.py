from math import sin,cos
from scipy.ndimage import gaussian_filter1d as gf1
FIXO=('pL','pLr','pR','pRr','rz')
def macio(fn,N,sg,fora=FIXO):
    """filtra as curvas no tempo para nao haver tranco nem parada seca nas chaves; as pontas ficam exatas"""
    t=np.arange(0,N+.01,.25);L=[fn(x) for x in t];G={}
    for k in L[0]:
        y=np.stack([np.atleast_1d(q[k]) for q in L])
        if k not in fora:
            p=int(sg*16);e=np.pad(y,((p,p),(0,0)),mode='edge');z=gf1(e,sg*4,axis=0)[p:-p];w=np.clip(np.minimum(t,N-t)/(sg*1.6),0,1)[:,None];w=w*w*(3-2*w);y=y+(z-y)*w
        G[k]=y
    return lambda u:{k:A([np.interp(np.clip(u,0,N),t,y[:,i]) for i in range(y.shape[1])]) for k,y in G.items()}
def batida(t,T_=60):   # desce rapido (42% do tempo), sobe devagar
    x=(t/T_)%1;ps=pi*x/.42 if x<.42 else pi+pi*(x-.42)/.58;return sin(ps),(1-cos(ps))/2
def osc(base,N,nb=2,br=1.,asa=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p,k=1:sin(k*a-p)+sin(p);v,d=batida(t,N/nb)
        P['wu']+=asa*(-20*d+8);P['ws']+=asa*(5*d);P['wb']+=asa*(-2*v)
        P['hp']+=A([.004*S(.3),0,.006*v*asa-.004*(1-cos(a))])*br;P['ch'][0]+=(-1.4*v*asa-1.2*S(.2))*br;P['sp'][0]+=-.8*v*br*asa;P['n'][0]+=1.*S(.6)*br;P['n'][2]+=.8*br*S(.5)
        P['h'][0]+=2.5*br*S(.9);P['h'][2]+=6*br*S(.8);P['h'][1]+=1.5*br*S(.4);P['j'][0]+=.12*br*S(1.)
        for s,p in(('L',.7),('R',1.1)):P['a'+s][1]+=2*S(p)*br;P['a'+s][0]+=-2*S(p+.4)*br;P['e'+s][0]+=4*S(p+.6)*br;P['g'+s][0]+=4*S(p+.9)*br;P['f'+s][0]+=6*S(p+1.1)*br
        for i in range(NT):P['tw'][2*i+1]+=br*(1.0+.28*i)*S(.42*i+.3);P['tw'][2*i]+=br*.5*S(.42*i+.9)
        return P
    return f
IDLE=osc(BASE,120);BASE={k:tuple(v) for k,v in IDLE(0).items()};curve=fcurva(BASE)
# guarda: agachado, bracos dobrados na frente do peito, asas fecham dos lados como um manto, cabeca baixa atras das garras
GUARD=D2(hp=(0,.035,-.045),hr=(6,0,0),sp=(4,0,0),ch=(3,0,0),n=(-1,0,0),h=(8,0,0),j=(0,),wu=(-2,),ws=(-46,),wp=(2,),wb=(-9,),aL=(-20,-4,-4,14),aR=(-26,-4,-2,12),eL=(88,),eR=(80,),gL=(10,0,0),gR=(10,0,0),fL=(14,),fR=(14,),tl=(0,6),tc=(0,3))
DEFI=osc({**BASE,**GUARD},60,1,.35,.10);G0={k:tuple(v) for k,v in DEFI(0).items()}
DEF=macio(curve([(0,'idle'),(6,D2(hp=(0,.004,.004),hr=(0,0,0),ch=(-4,0,0),h=(-8,0,0),j=(.5,),wu=(-14,),ws=(16,),aL=(-4,-8,6,0),aR=(-4,-8,6,0),eL=(16,),eR=(16,))),(17,{**G0,'hp':(0,.038,-.052),'ws':(-49,)}),(24,G0),(30,G0)]),30,1.5)
FIRE,END=38,72
ATK=macio(curve([(0,'idle'),
 (10,D2(hp=(0,.012,-.034),hr=(6,0,0),sp=(3,0,0),ch=(3,0,0),n=(1,0,0),h=(10,0,0),j=(0,),wu=(2,),ws=(4,),aL=(-10,4,-4,8),aR=(-10,4,-4,8),eL=(22,),eR=(22,),fL=(14,),fR=(14,),tl=(0,-4))),
 (24,D2(hp=(0,.045,.004),hr=(-6,0,0),sp=(-6,0,0),ch=(-8,0,0),n=(-3,0,0),h=(-26,0,0),j=(.25,),wu=(4,),ws=(4,),wp=(-6,),wb=(4,),aL=(10,-10,28,0),aR=(10,-10,28,0),eL=(44,),eR=(44,),gL=(-8,0,0),gR=(-8,0,0),fL=(-6,),fR=(-6,),tl=(2,5))),
 (32,D2(hp=(0,.060,.004),hr=(-8,0,0),ch=(-10,0,0),n=(-4,0,0),h=(-32,0,0),am=(0,),wu=(9,),ws=(8,),tr=(.35,))),
 (FIRE,D2(hp=(0,-.034,-.026),hr=(8,0,0),sp=(6,0,0),ch=(6,0,0),n=(1,0,0),am=(1,),j=(0,),mx=(0,-2.3,.34),wu=(-12,),ws=(5,),wp=(3,),wb=(0,),aL=(-4,-6,8,0),aR=(-4,-6,8,0),eL=(18,),eR=(18,),gL=(8,0,0),gR=(8,0,0),fL=(-8,),fR=(-8,),tl=(-2,-4),tr=(.6,))),
 (FIRE+6,D2(hp=(0,-.026,-.022),hr=(6,0,0),mx=(0,-2.3,.44),wu=(-8,),ws=(6,),wp=(0,))),
 (FIRE+18,D2(hp=(0,-.032,-.024),mx=(0,-2.3,.42),wu=(4,),ws=(6,),wp=(-2,),tl=(-2,4))),
 (END-4,D2(hp=(0,-.028,-.022),mx=(0,-2.3,.42),wu=(-14,),ws=(4,),wp=(3,),tr=(.45,))),
 (END+7,D2(hp=(0,.008,-.022),hr=(3,0,0),sp=(1,0,0),ch=(1,0,0),n=(0,0,0),am=(.0,),h=(6,0,0),j=(.35,),wu=(-14,),ws=(6,),wp=(1,),aL=(0,2,4,0),aR=(0,2,4,0),eL=(10,),eR=(10,),gL=(0,0,0),gR=(0,0,0),fL=(6,),fR=(6,),tl=(0,1),tr=(0,))),
 (96,'idle')]),96,1.0)
HIT=D2(hp=(.008,.050,-.004),hr=(-7,3,5),sp=(-6,2,4),ch=(-8,3,6),n=(-3,2,2),h=(-32,6,10),j=(1.,),wu=(6,),ws=(-8,),wb=(-6,),aL=(-6,-20,10,0),aR=(-6,-20,10,0),eL=(24,),eR=(24,),gL=(-14,0,0),gR=(-14,0,0),fL=(-10,),fR=(-10,),tl=(-2,6))
DMG=curve([(0,'idle'),(3,HIT),(9,D2(hp=(.010,.062,-.024),hr=(-4,2,4),ch=(-4,2,4),h=(-14,-5,8),j=(.7,),wu=(-12,),ws=(14,),aL=(-2,0,4,0),aR=(-2,0,4,0))),
 (18,D2(hp=(.003,.022,-.026),hr=(5,0,0),sp=(3,0,0),ch=(3,0,0),n=(0,0,0),h=(9,-2,2),j=(.3,),wu=(-4,),ws=(6,),wb=(0,),aL=(-6,4,-2,0),aR=(-6,4,-2,0),eL=(12,),eR=(12,),gL=(2,0,0),gR=(2,0,0),fL=(8,),fR=(8,),tl=(0,-2))),(34,'idle')])
# cai de joelhos, tomba para a frente apoiado nas garras e afunda na carta
DWN=D2(hp=(0,.034,-.158),hr=(30,-3,0),sp=(18,-2,0),ch=(14,-2,0),n=(3,0,1),h=(38,-8,8),j=(.3,),am=(0,),wu=(-30,),ws=(20,),wp=(10,),wb=(2,),aL=(-40,-17,6,0),aR=(-40,-17,6,0),eL=(8,),eR=(8,),gL=(-14,0,0),gR=(-14,0,0),fL=(-6,),fR=(-6,),tl=(4,-4),tc=(0,3),tr=(0,))
DST=macio(curve([(0,'idle'),(3,HIT),(11,D2(hp=(.014,.056,-.024),hr=(-4,3,5),ch=(-4,2,4),h=(-10,-6,8),j=(.7,),wu=(-12,),ws=(14,),aL=(-2,0,4,0),aR=(-2,0,4,0))),
 (21,D2(hp=(-.012,.026,-.034),hr=(6,-4,-3),sp=(4,-2,0),ch=(4,-3,0),n=(0,0,-1),h=(12,-8,-6),j=(.4,),wu=(-4,),ws=(6,),aL=(-8,4,0,0),aR=(-8,4,0,0),fL=(8,),fR=(8,))),
 (32,D2(hp=(-.004,.028,-.024),hr=(-4,-1,-1),sp=(-4,0,0),ch=(-7,0,0),n=(-3,0,0),h=(-30,4,2),j=(1.,),wu=(6,),ws=(6,),tr=(.4,),aL=(-4,-16,10,0),aR=(-4,-16,10,0),eL=(20,),eR=(20,),fL=(-8,),fR=(-8,))),
 (48,{**DWN,'j':(.6,)}),(53,{**DWN,'hp':(0,.034,-.166),'h':(42,-8,8),'wu':(-34,)}),(60,DWN),(98,DWN)]),98,1.3,FIXO)
_d=DST;_rz=PC([0,57,64,80,98],[0,0,-.05,-.42,-.92])
def DST(t):P=_d(t);P['rz']=A([float(_rz(np.clip(t,0,98)))]);return P
_h=np.array([0.])
# sobe da carta encolhido dentro das asas, assenta, abre as asas de uma vez e ruge
LOW=D2(hp=(0,.022,-.040),hr=(8,0,0),sp=(6,0,0),ch=(5,0,0),n=(0,0,0),h=(20,0,0),j=(0,),wu=(-2,),ws=(-44,),wp=(2,),wb=(-9,),aL=(-20,-4,-4,14),aR=(-26,-4,-2,12),eL=(88,),eR=(80,),gL=(10,0,0),gR=(10,0,0),fL=(14,),fR=(14,),tl=(0,3))
_s=macio(curve([(0,LOW),(38,LOW),(45,{**LOW,'hp':(0,.028,-.054),'hr':(10,0,0),'h':(24,0,0)}),
 (57,D2(hp=(0,.018,.004),hr=(-5,0,0),sp=(-5,0,0),ch=(-7,0,0),n=(-3,0,0),h=(-26,0,0),j=(1.,),wu=(7,),ws=(4,),wp=(-4,),wb=(5,),aL=(-2,-20,12,0),aR=(-2,-20,12,0),eL=(26,),eR=(26,),gL=(-12,0,0),gR=(-12,0,0),fL=(-10,),fR=(-10,),tl=(0,6),tr=(.4,))),
 (66,D2(wu=(2,),h=(-24,2,5),hp=(0,.018,0))),
 (80,D2(hp=(0,.002,-.018),hr=(3,0,0),sp=(1,0,0),ch=(1,0,0),n=(0,0,0),h=(3,0,2),j=(.3,),wu=(-12,),ws=(7,),wb=(0,),aL=(-2,2,2,0),aR=(-2,2,2,0),eL=(10,),eR=(10,),gL=(0,0,0),gR=(0,0,0),fL=(6,),fR=(6,),tl=(0,0),tr=(0,))),(92,'idle')]),92,1.7)
_rs=PC([0,5,20,34,40,92],[-1.06,-1.02,-.52,-.055,0,0])
def SMN(t):P=_s(t);P['rz']=A([float(_rs(np.clip(t,0,92)))]);return P
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,96,False),'Damage':(DMG,34,False),'Defense':(DEF,30,False),'Destroy':(DST,98,False),'Summon':(SMN,92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
