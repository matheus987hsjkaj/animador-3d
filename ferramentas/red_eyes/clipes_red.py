from math import sin,cos
def batida(t,T_=60,amp=1.):   # descida rapida (42% do tempo) com a asa aberta, subida mais lenta; o corpo sobe na descida
    x=(t/T_)%1;ps=pi*x/.42 if x<.42 else pi+pi*(x-.42)/.58;d=(1-cos(ps))/2;return sin(ps)*amp,d*amp
def liso(fn,N,w=2.):   # media no tempo: tira o para-e-anda entre as poses, sem mexer no primeiro e no ultimo quadro
    K=[-1.,-.66,-.33,0,.33,.66,1.];G=A([exp_(-(k/.6)**2) for k in K]);G/=G.sum();a,b=fn(0),fn(N)
    def f(t):
        r=None
        for k,g in zip(K,G):
            u=t+k*w;P=fn(u) if 0<=u<=N else {c:2*a[c]-v for c,v in fn(-u).items()} if u<0 else {c:2*b[c]-v for c,v in fn(2*N-u).items()}
            r={c:v*g for c,v in P.items()} if r is None else {c:r[c]+v*g for c,v in P.items()}
        return r
    return f
from math import exp as exp_
def osc(base,N,nb=2,br=1.,asa=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p,k=1:sin(k*a-p)+sin(p);v,d=batida(t,N/nb)
        P['wu']+=asa*(-24*d+12);P['ws']+=asa*(-7*d+2);P['wp']+=asa*(6*d+5*v);P['wb']+=asa*(-1.5*v);P['wc']+=asa*(2.*d-1.5*v)
        P['hp']+=A([.004*S(.3),0,.009*v*asa-.004*(1-cos(a))])*br;P['ch'][0]+=-1.8*v*br*asa-.6*br*S(.2);P['sp'][0]+=-.9*v*br*asa;P['n'][0]+=1.2*v*br*asa+1.0*S(.6)*br;P['n'][2]+=1.2*br*S(.5)
        P['h'][0]+=2.2*br*S(.9);P['h'][2]+=7*br*S(.8);P['h'][1]+=1.5*br*S(.4);P['j'][0]+=.10*br*S(1.)
        P['aL'][1]+=(-2*v*asa+1.5*S(.7))*br;P['aR'][1]+=(-2*v*asa+1.5*S(1.1))*br;P['eL'][0]+=3*S(1.2)*br;P['eR'][0]+=3*S(1.6)*br;P['gL'][0]+=3*S(1.5)*br;P['gR'][0]+=3*S(1.9)*br;P['fL'][0]+=5*S(1.7)*br;P['fR'][0]+=5*S(2.1)*br
        for i in range(NT):k=1.3 if i<3 else 1.4 if i<9 else 2.;P['tw'][2*i+1]+=br*k*S(.42*i+.3);P['tw'][2*i]+=br*k*.25*S(.42*i+.9)
        return P
    return f
IDLE=osc(BASE,120);BASE={k:tuple(v) for k,v in IDLE(0).items()};curve=fcurva(BASE)
# guarda: agachado, asas trazidas para a frente dos lados, garras erguidas diante do peito, cabeca baixa olhando por cima do escudo
GUARD=D2(hp=(0,.040,-.050),hr=(6,0,0),sp=(5,0,0),ch=(3,0,0),n=(-5,0,0),h=(-6,0,-3),j=(.25,),wu=(-6,),ws=(-24,),wp=(-3,),wb=(-9,),wc=(3,),aL=(-14,4,-10),aR=(-18,2,-8),eL=(-12,0,-8),eR=(-16,0,-8),gL=(6,0,0),gR=(6,0,0),fL=(10,),fR=(10,),dL=(6,2,0),tl=(0,5),tc=(0,3))
DEFI=osc({**BASE,**GUARD},60,1,.35,.12);G0={k:tuple(v) for k,v in DEFI(0).items()}
DEF=curve([(0,'idle'),(6,D2(hp=(0,-.006,.008),hr=(-2,0,0),ch=(-4,0,0),n=(-4,0,0),h=(-22,0,-5),j=(.95,),wu=(22,),ws=(12,),wp=(5,),wb=(5,),aL=(0,-9,8),aR=(0,-9,8))),(16,{**G0,'hp':(0,.046,-.058),'ws':(-27,),'ch':(5,0,0)}),(23,{**G0,'hp':(0,.039,-.048)}),(30,G0)])
# ataque proprio: junta o fogo no peito agachado, ergue-se com as asas no alto e atira o corpo para a frente ao cuspir uma unica bola
FOGO=50;VOO=9;ALVO_=(0,-2.30,.42)
ATK=curve([(0,'idle'),
 (13,D2(hp=(0,.018,-.046),hr=(7,0,0),sp=(6,0,0),ch=(5,0,0),n=(3,0,0),h=(8,0,0),j=(.15,),wu=(-14,),ws=(-8,),wp=(8,),wb=(-4,),aL=(-8,2,-8),aR=(-10,2,-6),fL=(10,),fR=(10,),tl=(0,-5))),
 (30,D2(hp=(0,.066,.008),hr=(-8,0,0),sp=(-7,0,0),ch=(-8,0,0),n=(-6,0,0),h=(-36,0,0),j=(.55,),am=(.15,),mx=(0,-2.3,.75),wu=(27,),ws=(15,),wp=(4,),wb=(6,),aL=(2,-10,8),aR=(2,-10,8),eL=(-6,0,4),eR=(-6,0,4),gL=(-8,0,0),gR=(-8,0,0),fL=(-8,),fR=(-8,),tl=(2,6),tr=(.15,))),
 (43,D2(hp=(0,.092,.010),hr=(-10,0,0),sp=(-8,0,0),ch=(-10,0,0),n=(-9,0,0),h=(-40,0,0),j=(.80,),am=(.45,),wu=(33,),ws=(17,),tr=(.45,))),
 (FOGO,D2(hp=(0,-.060,-.030),hr=(8,0,0),sp=(6,0,0),ch=(7,0,0),n=(4,0,0),am=(1,),mx=ALVO_,j=(1.40,),wu=(-8,),ws=(-6,),wp=(13,),wb=(-3,),aL=(8,-5,12),aR=(8,-5,12),eL=(4,0,4),eR=(4,0,4),gL=(10,0,0),gR=(10,0,0),tl=(-3,-3),tr=(.6,))),
 (FOGO+7,D2(hp=(0,-.066,-.034),hr=(9,0,0),ch=(8,0,0),j=(1.30,),wu=(-13,),ws=(-7,),tr=(.35,))),
 (FOGO+20,D2(hp=(0,-.050,-.030),hr=(6,0,0),sp=(4,0,0),ch=(4,0,0),n=(0,0,0),am=(.85,),j=(.95,),wu=(6,),ws=(0,),wp=(7,),tr=(.10,),tl=(0,0))),
 (FOGO+38,D2(hp=(0,.004,-.016),hr=(1,0,0),sp=(0,0,0),ch=(-1,0,0),n=(-3,0,0),am=(.2,),h=(-18,0,-3),j=(.62,),wu=(20,),ws=(7,),wp=(3,),wb=(3,),aL=(0,0,0),aR=(0,0,0),eL=(0,0,0),eR=(0,0,0),gL=(0,0,0),gR=(0,0,0),fL=(0,),fR=(0,),tr=(0,))),
 (FOGO+52,D2(hp=(0,.001,-.008),am=(0,),h=(-13,0,-6),wu=(9,),ws=(5,))),(118,'idle')])
HIT=D2(hp=(.010,.052,-.004),hr=(-7,3,5),sp=(-7,2,4),ch=(-8,3,6),n=(-6,2,3),h=(-42,6,12),j=(1.3,),wu=(20,),ws=(12,),wp=(4,),wb=(-2,),aL=(0,-12,10),aR=(0,-12,10),gL=(-12,0,0),gR=(-12,0,0),fL=(-8,),fR=(-8,),tl=(-2,6))
DMG=curve([(0,'idle'),(3,HIT),(9,D2(hp=(.012,.068,-.026),hr=(-4,2,4),ch=(-4,2,4),n=(-2,0,1),h=(-20,-6,14),j=(.9,),wu=(0,),ws=(10,),wp=(9,),aL=(0,0,4),aR=(0,0,4))),
 (18,D2(hp=(.004,.026,-.028),hr=(4,0,0),sp=(3,0,0),ch=(2,0,0),n=(0,0,0),h=(-4,-2,0),j=(.5,),wu=(5,),ws=(5,),wb=(2,),aL=(-5,0,-3),aR=(-7,0,-2),gL=(4,0,0),gR=(4,0,0),fL=(5,),fR=(5,),tl=(0,-2))),(33,'idle')])
KN=D2(dL=(0,0,0),hp=(0,-.015,-.085),hr=(12,3,0),sp=(10,2,1),ch=(9,2,0),n=(3,0,0),h=(16,-8,6),j=(.40,),am=(0,),wu=(-18,),ws=(10,),wp=(11,),wb=(4,),wc=(4,),aL=(-14,0,4),aR=(-16,0,6),eL=(6,0,0),eR=(2,0,0),gL=(-10,0,0),gR=(-10,0,0),fL=(5,),fR=(5,),tl=(2,-4),tc=(0,1),tr=(0,))
DST=curve([(0,'idle'),(4,{**HIT,'j':(1.4,),'h':(-46,6,10)}),(12,D2(hp=(.018,.060,-.024),hr=(-4,3,5),ch=(-4,2,4),n=(-2,0,1),h=(-18,-8,12),j=(.9,),wu=(2,),ws=(12,),wp=(9,),aL=(0,2,4),aR=(0,2,4))),
 (22,D2(hp=(-.014,.030,-.036),hr=(6,-4,-3),sp=(4,-2,0),ch=(4,-3,0),n=(1,0,-1),h=(4,-8,-10),j=(.5,),wu=(-8,),ws=(7,),aL=(-7,0,0),aR=(-9,0,2),fL=(8,),fR=(8,))),
 (36,D2(dL=(-3,9,0),hp=(-.004,.030,-.030),hr=(-4,-1,-1),sp=(-4,0,0),ch=(-8,0,0),n=(-7,0,0),h=(-44,4,0),j=(1.35,),wu=(20,),ws=(9,),wp=(4,),tr=(.45,),aL=(0,-10,8),aR=(0,-10,8),fL=(-8,),fR=(-8,))),
 (54,{**KN,'j':(.7,)}),(60,{**KN,'hp':(0,-.018,-.091),'h':(21,-8,6),'wu':(-21,)}),(70,KN),(75,{**KN,'rz':(-.02,)}),(94,{**KN,'rz':(-.52,),'wu':(-4,),'tr':(.12,)}),(110,{**KN,'rz':(-1.10,),'wu':(4,)}),(120,{**KN,'rz':(-1.48,),'wu':(6,)})])
# sobe da carta agachado e recolhido, ergue a cabeca ainda subindo, assenta e abre as asas com um rugido
LOW=D2(hp=(0,.030,-.044),hr=(7,0,0),sp=(7,0,0),ch=(5,0,0),n=(3,0,0),h=(16,0,0),j=(.1,),wu=(-8,),ws=(-22,),wp=(-3,),wb=(-9,),wc=(3,),aL=(-14,4,-10),aR=(-18,2,-8),eL=(-12,0,-8),eR=(-16,0,-8),gL=(6,0,0),gR=(6,0,0),fL=(10,),fR=(10,),tl=(0,3))
SMN=curve([(0,{**LOW,'rz':(-1.48,)}),(12,{**LOW,'rz':(-1.42,)}),(42,{**LOW,'rz':(-.62,)}),(58,{**LOW,'rz':(-.20,),'h':(6,0,0)}),(72,{**LOW,'rz':(-.005,),'h':(0,0,0),'hp':(0,.030,-.044)}),(77,{**LOW,'rz':(0,),'h':(2,0,0),'hp':(0,.032,-.056)}),
 (84,{**LOW,'rz':(0,),'hp':(0,.036,-.056),'hr':(8,0,0),'h':(8,0,0),'ws':(-24,),'tr':(.15,)}),
 (95,D2(hp=(0,.016,.012),hr=(-7,0,0),sp=(-7,0,0),ch=(-8,0,0),n=(-7,0,0),h=(-40,0,0),j=(1.35,),wu=(20,),ws=(9,),wp=(4,),wb=(1,),wc=(-1,),aL=(0,-10,12),aR=(0,-10,12),eL=(0,0,6),eR=(0,0,6),gL=(-12,0,0),gR=(-12,0,0),fL=(-9,),fR=(-9,),tl=(0,7),tr=(.5,))),
 (106,D2(wu=(2,),ws=(6,),wp=(10,),hp=(0,.016,.002),h=(-37,3,6))),(116,D2(wu=(20,),ws=(8,),wp=(4,),hp=(0,.016,.008),h=(-38,-2,-6),tl=(0,-4))),
 (131,D2(hp=(0,.002,-.022),hr=(4,0,0),sp=(2,0,0),ch=(1,0,0),n=(-1,0,0),h=(-8,0,-4),j=(.6,),wu=(3,),ws=(4,),wp=(5,),wb=(2,),wc=(1,),aL=(0,2,-4),aR=(0,2,-4),eL=(0,0,0),eR=(0,0,0),gL=(0,0,0),gR=(0,0,0),fL=(5,),fR=(5,),tl=(0,1),tr=(0,))),(154,'idle')])
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(liso(ATK,118,1.8),118,False),'Damage':(DMG,33,False),'Defense':(liso(DEF,30,1.8),30,False),'Destroy':(liso(DST,120,1.2),120,False),'Summon':(liso(SMN,154,3.),154,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
