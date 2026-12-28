from math import sin,cos,exp as exp_
sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def liso(fn,N,w=2.):   # media no tempo: tira o para-e-anda entre as poses, sem mexer no primeiro e no ultimo quadro
    K=[-1.,-.66,-.33,0,.33,.66,1.];G=A([exp_(-(k/.6)**2) for k in K]);G/=G.sum();a,b=fn(0),fn(N)
    def f(t):
        r=None
        for k,g in zip(K,G):
            u=t+k*w;P=fn(u) if 0<=u<=N else {c:2*a[c]-v for c,v in fn(-u).items()} if u<0 else {c:2*b[c]-v for c,v in fn(2*N-u).items()}
            r={c:v*g for c,v in P.items()} if r is None else {c:r[c]+v*g for c,v in P.items()}
        return r
    return f
def osc(base,N,br=1.,asa=1.,vida=1.):   # respira; as duas cabecas em tempos diferentes; a cobra ondula
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};S=lambda p,k=1:sin(k*a-p)+sin(p);C=lambda p,k=1:(cos(p)-cos(k*a-p))
        P['hp']+=A([.005*S(0),.003*S(.5),-.006*C(0,2)])*br;P['sp'][0]+=.8*S(.3,2)*br;P['ch'][0]+=-1.3*S(.5,2)*br;P['ch'][1]+=.8*S(.3)*br
        P['n']+=A([1.6*S(.9,2),0,-2.*S(.4)*vida])*br;P['h']+=A([1.8*S(1.4,2),-1.2*S(.8)*vida,-4.5*S(.9)*vida])*br;P['ng']+=A([1.6*S(1.7,2),0,2.*S(1.6)*vida])*br;P['hg']+=A([1.8*S(2.2,2),1.2*S(1.9)*vida,4.*S(2.2)*vida])*br
        P['j'][0]+=.13*S(.6,2)*br;P['jg'][0]+=.13*S(1.8,2)*br;P['wu'][0]+=5.5*S(.4,2)*asa;P['ws'][0]+=2.5*S(.9,2)*asa;P['wc'][0]+=-1.6*S(1.3,2)*asa;P['wb'][0]+=1.2*S(1.6,2)*asa
        for i in range(NT-1):P['tw'][2*i+1]+=br*(1.2+.16*i)*S(.55*i+.3);P['tw'][2*i]+=br*(.7+.10*i)*S(.55*i+1.,2)
        P['sc']+=A([4*S(4.,2),6*S(5.)])*br;return P
    return f
IDLE=osc(BASE,120);BASE={k:tuple(v) for k,v in IDLE(0).items()};curve=fcurva(BASE)
# guarda: agachada, asas trazidas para a frente dos lados como duas muralhas, cabecas baixas olhando por cima do escudo
GUARD=D2(hp=(0,.055,-.100),hr=(3,4,4),sp=(2,0,0),ch=(2,-1,0),n=(3,0,3),h=(-4,0,1),ng=(5,0,-5),hg=(-4,0,-8),j=(.12,),jg=(.12,),wu=(1,),ws=(-33,),wp=(2,),wb=(-5,),wc=(2,),dL=(2,4,0),dR=(-3,0,0),cF=(8,),tl=(0,-6),tc=(-2,2))
DEFI=osc({**BASE,**GUARD},60,.40,.22,.5);G0={k:tuple(v) for k,v in DEFI(0).items()}
DEF=liso(curve([(0,'idle'),(6,D2(hp=(0,.004,-.040),hr=(0,5,5),ch=(-3,-2,0),n=(-3,0,2),h=(-3,0,2),ng=(-3,0,-6),hg=(-3,0,-10),j=(.85,),jg=(.8,),wu=(17,),ws=(15,),wp=(2,),wb=(3,),wc=(-3,))),
 (17,{**G0,'hp':(0,.060,-.112),'ws':(-37,),'wb':(-7,),'ch':(4,-1,0)}),(24,{**G0,'hp':(0,.054,-.097),'ws':(-32,)}),(30,G0)]),30,1.6)
# ataque proprio: bote. Encolhe com as asas no alto, salta com uma batida, desce as duas patas no alvo e volta com outra batida
SAI,HITQ,POUSO,VOL,FIMV=27,41,44,58,77;AVA=-1.72;ALVO_=(0,-2.30,.42)
ATK_=curve([(0,'idle'),
 (12,D2(hp=(0,.040,-.100),hr=(1,4,4),sp=(2,0,0),ch=(3,0,0),n=(4,0,2),h=(-6,0,2),ng=(4,0,-5),hg=(-6,0,-9),j=(.20,),jg=(.20,),wu=(18,),ws=(12,),wp=(-2,),wc=(-3,),tl=(-3,4))),
 (SAI-4,D2(hp=(0,.088,-.128),hr=(4,2,3),sp=(4,0,0),ch=(4,0,0),n=(5,0,2),h=(-12,0,2),ng=(6,0,-5),hg=(-12,0,-9),j=(.55,),jg=(.60,),wu=(33,),ws=(20,),wp=(-3,),wb=(4,),wc=(-5,),tl=(-6,-4),cF=(14,),tr=(.5,))),
 (SAI+2,D2(hp=(0,-.010,-.030),hr=(-16,1,2),sp=(-6,0,0),ch=(-5,0,0),n=(-2,0,1),h=(4,0,1),ng=(-2,0,-5),hg=(6,0,-9),j=(1.0,),jg=(1.0,),wu=(12,),ws=(8,),wp=(6,),wb=(0,),wc=(1,),tl=(8,0),mb=(20,),cF=(0,),RLr=(16,0),RRr=(16,0),tr=(.2,))),
 (SAI+6,D2(hp=(0,0,0),hr=(-14,0,1),sp=(-6,0,0),ch=(-6,0,0),n=(0,0,1),h=(8,0,1),ng=(0,0,-4),hg=(10,0,-9),wu=(-20,),ws=(4,),wp=(8,),wc=(4,),FL=(0,-.10,.15),FR=(.02,-.10,.15),FLr=(8,0),FRr=(8,0),RL=(0,.10,-.02),RR=(0,.10,-.02),RLr=(38,0),RRr=(38,0),mb=(34,),cF=(0,),cR=(12,),tl=(4,0))),
 (HITQ-4,D2(hp=(0,0,.0),hr=(-9,0,0),sp=(-5,0,0),ch=(-5,0,0),n=(0,0,0),h=(8,0,0),ng=(0,0,-3),hg=(10,0,-8),j=(1.30,),jg=(1.30,),wu=(20,),ws=(14,),wp=(0,),wc=(-3,),FL=(-.01,-.16,.40),FR=(.075,-.16,.38),FLr=(-8,0),FRr=(-8,0),RL=(0,.07,.02),RR=(0,.07,.02),cF=(-7,),tl=(-4,0))),
 (HITQ,D2(hp=(0,-.02,-.03),hr=(8,0,0),sp=(4,0,0),ch=(5,0,0),n=(-2,0,0),h=(6,0,0),ng=(1,0,-3),hg=(5,0,-7),j=(1.35,),jg=(1.35,),wu=(2,),ws=(10,),wp=(6,),wc=(3,),FL=(0,-.17,.22),FR=(.085,-.17,.22),FLr=(6,0),FRr=(6,0),cF=(12,),RL=(0,.04,.02),RR=(0,.04,.02),RLr=(22,0),RRr=(22,0),mb=(16,),tr=(.6,))),
 (POUSO,D2(hp=(0,-.020,-.115),hr=(9,0,0),sp=(4,0,0),ch=(5,0,0),wu=(-4,),ws=(9,),wp=(8,),FL=(0,-.09,0),FR=(.03,-.09,0),FLr=(0,0),FRr=(0,0),cF=(10,),RL=(0,0,0),RR=(0,0,0),RLr=(0,0),RRr=(0,0),mb=(0,),tl=(6,0))),
 (POUSO+3,D2(hp=(0,-.016,-.140),hr=(10,0,0),n=(0,0,0),h=(-3,0,-2),ng=(5,0,-3),hg=(-6,0,-6),j=(1.15,),jg=(1.2,),wu=(-1,),ws=(11,),tl=(2,3),tr=(.35,))),
 (VOL-3,D2(hp=(0,.010,-.110),hr=(5,1,1),sp=(2,0,0),ch=(2,0,0),n=(3,0,0),h=(-8,0,0),ng=(3,0,-4),hg=(-8,0,-7),j=(.7,),jg=(.7,),wu=(28,),ws=(12,),wp=(-2,),wc=(-4,),cF=(0,),tl=(-4,-2),tr=(.05,))),
 (VOL+2,D2(hp=(0,.010,-.045),hr=(-8,1,1),sp=(-3,0,0),ch=(-3,0,0),h=(2,0,1),hg=(2,0,-8),j=(.6,),jg=(.6,),wu=(4,),ws=(2,),wp=(-6,),wc=(2,),tr=(0,),mb=(8,))),
 (VOL+8,D2(hp=(0,0,0),hr=(-9,2,2),sp=(-2,0,0),ch=(-2,0,0),n=(3,0,1),h=(6,0,1),ng=(3,0,-5),hg=(6,0,-9),wu=(-22,),ws=(2,),wp=(-5,),wc=(4,),FL=(0,-.03,.09),FR=(0,-.03,.09),FLr=(18,0),FRr=(18,0),RL=(0,-.05,.05),RR=(0,-.05,.05),RLr=(12,0),RRr=(12,0),mb=(6,),cF=(12,),cR=(8,),tl=(5,0))),
 (FIMV-3,D2(hp=(0,0,-.015),hr=(-6,3,3),wu=(22,),ws=(10,),wp=(0,),wc=(-2,),FL=(0,-.02,.05),FR=(0,-.02,.05),FLr=(4,0),FRr=(4,0),RL=(0,0,.0),RR=(0,0,.0),RLr=(0,0),RRr=(0,0),mb=(0,),cF=(0,),cR=(0,),tl=(-3,0))),
 (FIMV+3,D2(hp=(0,.016,-.108),hr=(5,4,4),sp=(2,0,0),ch=(3,-1,0),n=(4,0,2),h=(-2,0,2),ng=(4,0,-6),hg=(-2,0,-10),j=(.3,),jg=(.3,),wu=(4,),ws=(8,),FL=(0,0,0),FR=(0,0,0),FLr=(0,0),FRr=(0,0),tl=(2,1))),
 (FIMV+13,D2(hp=(0,.002,-.046),hr=(1,5,5),sp=(0,0,0),ch=(-1,-2,0),n=(-1,0,2),h=(1,0,2),ng=(-1,0,-6),hg=(1,0,-10),j=(.5,),jg=(.45,),wu=(7,),ws=(7,),wc=(0,),wb=(0,),tl=(0,0))),(102,'idle')])
vai=lambda t,a,b:(lambda u:.6*u+.4*sm(u))(min(1,max(0,(t-a)/(b-a))));arco=lambda t,a,b:(lambda u:4*u*(1-u))(min(1,max(0,(t-a)/(b-a))))
def ATK(t):
    P=ATK_l(t)
    if t<=VOL-1:
        P['lp']=A([0,AVA*vai(t,SAI-1,HITQ+1),.36*arco(t,SAI,POUSO+1)]);P['lF']=A([0,AVA*vai(t,SAI-1,HITQ+1),.30*arco(t,SAI-1,POUSO)]);P['lB']=A([0,AVA*vai(t,SAI+3,POUSO),.34*arco(t,SAI+3,POUSO)])
    else:
        k=lambda a,b:AVA*(1-vai(t,a,b));P['lp']=A([0,k(VOL,FIMV),.34*arco(t,VOL,FIMV)]);P['lF']=A([0,k(VOL-1,FIMV+1),.30*arco(t,VOL-1,FIMV)]);P['lB']=A([0,k(VOL+3,FIMV-3),.31*arco(t,VOL+3,FIMV-3)])
    return P
ATK_l=liso(ATK_,102,1.3)
HIT=D2(hp=(.010,.050,-.078),hr=(-3,8,2),sp=(-4,2,-2),ch=(-5,3,-3),n=(-4,4,-1),h=(-9,8,-4),ng=(-4,-3,-4),hg=(-9,-8,-4),j=(1.25,),jg=(1.15,),wu=(24,),ws=(20,),wp=(4,),wb=(3,),wc=(-3,),tl=(-6,8),cF=(-8,))
DMG=curve([(0,'idle'),(3,HIT),(9,D2(hp=(.012,.062,-.104),hr=(-1,7,3),sp=(-1,1,-1),ch=(-1,1,-2),n=(2,2,-2),h=(-6,-4,8),ng=(2,-1,-4),hg=(-6,3,-18),j=(.9,),jg=(.95,),wu=(2,),ws=(16,),wp=(7,),wc=(2,),tl=(3,-4),cF=(0,))),
 (18,D2(hp=(.003,.022,-.092),hr=(4,5,4),sp=(2,0,0),ch=(2,-1,0),n=(3,0,2),h=(2,0,2),ng=(3,0,-6),hg=(2,0,-10),j=(.35,),jg=(.35,),wu=(0,),ws=(5,),wp=(2,),wc=(0,),tl=(1,1))),(27,D2(hp=(0,0,-.048),hr=(1,5,5),sp=(0,0,0),ch=(-1,-2,0),n=(-1,0,2),wu=(7,),ws=(7,))),(35,'idle')])
# derrota: leva o golpe, cambaleia, da um ultimo rugido, as patas cedem, deita de barriga com as asas abertas no chao e afunda na carta
LAID=D2(hp=(-.004,.010,-.236),hr=(1,5,5),sp=(2,1,0),ch=(4,2,0),n=(6,4,2),h=(5,6,3),ng=(12,-4,-2),hg=(14,-8,-10),j=(.55,),jg=(.60,),wu=(-2,),ws=(10,),wp=(4,),wb=(3,),wc=(2,),FL=(.07,-.05,0),FR=(.05,-.06,0),FLr=(0,14),FRr=(0,14),RL=(.05,-.05,0),RR=(.07,-.05,0),RLr=(0,16),RRr=(0,16),tl=(15,16),tc=(1,5),dL=(3,10,0),tr=(0,))
DST_=curve([(0,'idle'),(4,{**HIT,'j':(1.4,),'jg':(1.3,)}),(12,D2(hp=(.014,.060,-.106),hr=(-1,7,3),sp=(-1,1,-1),ch=(-1,1,-2),n=(2,2,-2),h=(-5,-4,8),ng=(2,-1,-4),hg=(-6,3,-18),j=(.9,),jg=(.9,),wu=(0,),ws=(17,),wp=(7,),tl=(3,-4),cF=(0,))),
 (21,D2(hp=(-.022,.030,-.090),hr=(4,-1,6),sp=(2,-2,0),ch=(2,-3,1),n=(5,-3,4),h=(4,-6,-6),ng=(5,3,-6),hg=(4,6,-4),j=(.4,),jg=(.5,),wu=(6,),ws=(9,),dR=(-9,0,0),tl=(1,3))),
 (33,D2(hp=(.004,.036,-.086),hr=(-3,5,5),sp=(-3,1,0),ch=(-5,0,0),n=(-6,0,2),h=(-11,3,4),ng=(-6,0,-6),hg=(-10,-4,-8),j=(1.3,),jg=(1.35,),wu=(20,),ws=(14,),wp=(3,),dR=(-3,0,0),tr=(.6,),tl=(-4,0))),
 (41,D2(hp=(.004,.033,-.090),hr=(-3,5,5),wu=(16,),tr=(.4,),j=(1.1,),jg=(1.1,))),
 (50,{**LAID,'hp':(0,-.004,-.200),'hr':(9,5,5),'n':(4,3,4),'h':(-4,3,5),'ng':(5,-2,-3),'hg':(-4,-4,-10),'wu':(9,),'ws':(10,),'RL':(.03,-.02,0),'RR':(.03,-.02,0),'RLr':(0,5),'RRr':(0,5),'j':(.9,),'jg':(.9,)}),
 (57,{**LAID,'hp':(-.004,.010,-.243),'h':(8,6,3),'hg':(17,-8,-10),'wu':(-3,)}),(62,{**LAID,'hp':(-.004,.010,-.232),'h':(8,6,6),'hg':(12,-8,-10)}),(68,LAID),(98,{**LAID,'wu':(6,),'j':(.35,),'jg':(.4,)})])
def DST(t):P=DST_l(t);P['rz'][0]=-.92*(lambda u:u*u*(2-u))(max(0,(t-58)/40));return P
DST_l=liso(DST_,98,1.2)
# invocacao: sobe de dentro da carta encolhida, asas recolhidas para a frente; assenta e abre tudo em um rugido das duas cabecas
LOW=D2(hp=(0,.050,-.120),hr=(5,4,4),sp=(3,0,0),ch=(4,-1,0),n=(8,0,3),h=(12,0,2),ng=(9,0,-5),hg=(12,0,-8),j=(.05,),jg=(.05,),wu=(8,),ws=(-34,),wp=(2,),wb=(-7,),wc=(3,),cF=(8,),tl=(-2,-6),tc=(-2,2))
SMN_=curve([(0,LOW),(26,LOW),(40,{**LOW,'n':(5,0,3),'h':(3,0,2),'ng':(6,0,-5),'hg':(3,0,-8),'hp':(0,.050,-.112),'ws':(-31,)}),(47,{**LOW,'n':(6,0,3),'h':(0,0,2),'ng':(7,0,-5),'hg':(0,0,-8),'hp':(0,.066,-.138),'ws':(-34,),'j':(.15,),'jg':(.15,)}),
 (58,D2(hp=(0,.012,-.050),hr=(-6,4,5),sp=(-3,0,0),ch=(-5,-1,0),n=(-5,0,1),h=(-9,0,2),ng=(-6,0,-7),hg=(-9,0,-8),j=(1.25,),jg=(1.2,),wu=(24,),ws=(15,),wp=(3,),wb=(2,),wc=(-4,),cF=(-4,),tl=(-5,3),tc=(0,0),tr=(.45,))),
 (65,D2(wu=(10,),ws=(12,),wp=(6,),wc=(0,),h=(-9,2,7),hg=(-8,-2,-12))),(72,D2(hp=(0,.014,-.056),wu=(21,),ws=(13,),wp=(2,),wc=(-3,),h=(-9,-2,-2),hg=(-8,2,-5),j=(1.2,),jg=(1.15,),tr=(.35,),tl=(-3,-1))),
 (82,D2(hp=(0,.006,-.076),hr=(4,5,5),sp=(1,0,0),ch=(2,-2,0),n=(3,0,2),h=(2,0,2),ng=(3,0,-6),hg=(2,0,-10),j=(.5,),jg=(.5,),wu=(2,),ws=(6,),wp=(1,),wb=(0,),wc=(0,),cF=(0,),tr=(0,),tl=(0,0))),(94,'idle')])
SMN_l=liso(SMN_,94,2.)
def SMN(t):P=SMN_l(t);u=min(1,t/42);P['rz'][0]=-1.08*(1-(.55*u+.45*sm(u))**1.0) if t<42 else 0;return P
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,102,False),'Damage':(DMG,35,False),'Defense':(DEF,30,False),'Destroy':(DST,98,False),'Summon':(SMN,94,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
