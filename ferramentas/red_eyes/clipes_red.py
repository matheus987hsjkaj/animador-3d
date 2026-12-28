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
# ataque: agacha, bate as asas e sobe; na subida as asas se fecham em volta do corpo e ele gira; para no ar e abre as asas ja cuspindo a bola; pousa
FOGO=70;VOO=9;ALVO_=(0,-2.30,.42);GIRO=(19,58);POUSO=112;NA=136
PE=D2(pL=(-.010,.045,-.005),pLr=(30,0),pR=(.010,.030,-.018),pRr=(34,0),mm=(-20,))   # pernas soltas no ar, pontas dos pes para baixo
CHAO_=D2(mm=(0,),pL=(0,0,0),pLr=(0,0),pR=(0,0,0),pRr=(0,0))
CASULO=D2(wu=(-24.6,),ws=(-69,),wp=(-10.8,),wb=(-26.4,),wc=(18.6,),dL=(12,12,6),aL=(-15.1,27.9,-22.8),aR=(-1.6,7.9,8.2),eL=(-26.9,15.7,-10.3),eR=(-20.7,-13.1,-23.8),fL=(8,),fR=(8,))   # asas em volta do corpo (busca sem cruzamento e com pouca pele esticada)
_atk=curve([(0,'idle'),
 (12,D2(hp=(0,.022,-.075),hr=(10,0,0),sp=(7,0,0),ch=(5,0,0),n=(-3,0,0),h=(2,0,0),j=(.2,),wu=(32,),ws=(12,),wp=(4,),wb=(5,),wc=(1,),dL=(-10,5,0),aL=(-6,-4,6),aR=(-6,-4,6),eL=(0,0,0),eR=(0,0,0),fL=(8,),fR=(8,),tl=(2,-3))),
 (17,D2(hp=(0,.005,.030),hr=(-1,0,0),sp=(-1,0,0),ch=(-2,0,0),wu=(4,),ws=(3,),wp=(8,),vo=(.02,),pLr=(6,0),pRr=(6,0),dL=(0,0,0))),
 (23,D2(**PE,hp=(0,0,.020),hr=(1,0,0),sp=(1,0,0),ch=(1,0,0),n=(-2,0,0),h=(-4,0,0),j=(.35,),wu=(-28,),ws=(-12,),wp=(8,),wb=(-4,),wc=(3,),vo=(.17,),tl=(4,0),aL=(-8,6,-8),aR=(-6,2,-2))),
 (28,D2(ws=(-42,),wb=(-14,),wc=(9,),wu=(-26,),wp=(-1,),dL=(8,-12,4),dR=(0,12,0),aL=CASULO['aL'],aR=CASULO['aR'],eL=CASULO['eL'],eR=CASULO['eR'])),   # uma asa fecha antes da outra
 (36,D2(**CASULO,dR=(0,0,0),hr=(-2,0,0),sp=(5,0,0),ch=(5,0,0),n=(2,0,0),h=(8,0,0),j=(.25,),vo=(.38,),tl=(2,0))),
 (48,D2(**CASULO,hr=(-2,0,0),sp=(5,0,0),ch=(5,0,0),n=(2,0,0),h=(8,0,0),j=(.30,),vo=(.53,),am=(0,),mx=(0,-2.3,.65))),
 (61,D2(**CASULO,dR=(8,0,0),hp=(0,.030,.015),hr=(-5,0,0),sp=(5,0,0),ch=(4,0,0),n=(1,0,0),h=(5,0,0),j=(.40,),vo=(.57,),am=(.15,),tl=(2,3),tr=(.35,))),
 (FOGO,D2(hp=(0,-.055,.010),hr=(10,0,0),sp=(4,0,0),ch=(2,0,0),n=(2,0,0),am=(1,),mx=ALVO_,j=(1.40,),wu=(12,),ws=(0,),wp=(6,),wb=(0,),wc=(1,),dL=(0,0,0),vo=(.53,),aL=(8,-9,14),aR=(8,-9,14),eL=(4,0,4),eR=(4,0,4),gL=(10,0,0),gR=(10,0,0),fL=(-6,),fR=(-6,),tl=(6,-2),tr=(.5,))),
 (FOGO+7,D2(hp=(0,-.040,.012),hr=(9,0,0),sp=(5,0,0),ch=(4,0,0),j=(1.30,),wu=(20,),ws=(10,),wp=(4,),wb=(5,),vo=(.52,),tr=(.25,))),
 (FOGO+15,D2(hp=(0,-.015,.015),hr=(5,0,0),sp=(3,0,0),ch=(2,0,0),n=(0,0,0),am=(.8,),j=(.9,),wu=(-14,),ws=(-3,),wp=(10,),wb=(-3,),vo=(.47,),tr=(.05,),aL=(0,-3,3),aR=(0,-3,3),eL=(0,0,0),eR=(0,0,0),gL=(0,0,0),gR=(0,0,0),fL=(0,),fR=(0,),tl=(3,0))),
 (FOGO+25,D2(hp=(0,.005,.022),hr=(0,0,0),sp=(0,0,0),ch=(-2,0,0),n=(-2,0,0),am=(.45,),h=(-12,0,-3),j=(.6,),wu=(22,),ws=(6,),wp=(4,),wb=(3,),vo=(.30,))),
 (FOGO+35,D2(pL=(0,.018,0),pLr=(12,0),pR=(0,.012,0),pRr=(14,0),mm=(-7,),hp=(0,.008,.030),wu=(-10,),ws=(-2,),wp=(8,),wb=(-1,),vo=(.085,),am=(.2,))),
 (POUSO,D2(**CHAO_,hp=(0,.006,-.010),vo=(0,),wu=(10,),wp=(4,),am=(.1,),h=(-10,0,-4))),
 (POUSO+6,D2(hp=(0,.014,-.060),hr=(7,0,0),sp=(5,0,0),ch=(3,0,0),n=(0,0,0),am=(0,),h=(-4,0,-4),j=(.45,),wu=(-6,),ws=(1,),wp=(7,),aL=(-4,2,-3),aR=(-4,2,-3),fL=(5,),fR=(5,),tl=(-2,0))),
 (NA,'idle')])
def _giro():   # uma volta: a velocidade sobe e desce macia e uma mola leva o corpo atras dela, com um pouco de sobra no fim. devolve angulo e velocidade (0 a 1)
    a,b=GIRO;n=8;T=np.arange(0,(NA+1)*n)/n;v=np.clip((T-a)/11,0,1)**1.3*np.clip((b-T)/15,0,1)**.8;v=v*v*(3-2*v);al=np.cumsum(v);al*=360/al[-1]
    x=0.;w=0.;g=[]
    for q in al:
        for _ in range(2):w+=(15.*15.*(q-x)-2*.62*15.*w)/(30*n*2);x+=w/(30*n*2)
        g.append(x)
    k=np.clip((T-(FOGO-9))/8,0,1);k=k*k*(3-2*k);g=A(g)*(1-k)+360*k;w_=np.gradient(g)*n;return T,g,w_/w_.max()
_GT,_GA,_GW=_giro();_gw=lambda t:float(np.interp(t,_GT,_GW))
def ATK(t):
    """giro solto: a cabeca olha antes, o peito vai junto, o quadril leva o corpo, as pernas e a cauda chegam depois; o corpo inclina e faz um arco pequeno no ar"""
    P=_atk(t);g=float(np.interp(t,_GT,_GA));P['gi']=A([g]);c,cb,pe=_gw(t+3),_gw(t+5),_gw(t-3);so=_gw(t)
    cb=max(cb,0)
    P['h']=P['h']+[5*cb,-8*cb,24*cb];P['ch']=P['ch']+[-3*c,4*c,10*c];P['sp']=P['sp']+[-3*c,3*c,6*c]
    P['ro']=P['ro']-13*so;P['rp']=P['rp']+[-13*_gw(t+7)+17*_gw(t-7)];a=np.radians(g);P['vd']=P['vd']+A([np.sin(a),.8*(np.cos(a)-1)])*.055*min(1,3*so)
    for s_,q,z_ in(('L',1,.045),('R',-1,-.010)):   # pernas arrastadas pelo giro, uma mais dobrada que a outra
        r=H['Toes.'+s_]-H['Hips'];ang=-20*pe;P['p'+s_]=P['p'+s_]+(E3((0,0,ang)).apply(r)-r)+A([0,.035,z_])*pe;P[f'p{s_}r']=P[f'p{s_}r']+[10*pe,ang]
    return P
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
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(liso(ATK,NA,1.5),NA,False),'Damage':(DMG,33,False),'Defense':(liso(DEF,30,1.8),30,False),'Destroy':(liso(DST,120,1.2),120,False),'Summon':(liso(SMN,154,3.),154,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
