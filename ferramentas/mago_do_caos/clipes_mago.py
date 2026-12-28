from math import sin,cos
def pe(P,t,s,t0,t1,h,g=0.):  # levanta o pe enquanto ele anda
    if t0<t<t1:k=sin(pi*(t-t0)/(t1-t0));P['f'+s][2]+=h*k;P[f'f{s}r'][0]+=g*k
def osc(base,N,br=1.):  # respira; o cajado plantado (pw=1) nao se mexe
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);S=lambda p:sin(a-p)+sin(p)
        P['hp']+=A([.003*s,0,-.0045*(1-cos(a))])*br;P['ch'][0]+=-1.8*br*s;P['sp'][0]+=-.8*br*s;P['shr']+=2.*br*s;P['hd'][0]+=1.2*br*S(.7);P['hd'][2]+=2.2*br*S(.4)
        P['wL']+=A([.004,-.004,.006])*br*S(.7);P['gR']+=A([0,-.003,.005])*br*S(.8);P['vt']+=.05*br*S(.3);return P
    return f
IDLE=osc(BASE,120)
FL,FR=BASE['fL'],BASE['fR']
# GUARDA: agachado, cajado atravessado na frente do peito com as duas maos
GUARD={**BASE,**D2(hp=(.005,.035,-.065),hr=(6,0,10),sp=(5,0,-2),ch=(4,0,-4),hd=(6,0,2),fL=(.02,-.075,0),fLr=(0,8),fR=(-.02,.085,0),fRr=(0,-14),gR=(-.115,-.185,.600),pw=(0,),ld=(.60,-.06,.80),eR=(-1.,.1,-.7),aL=(1,),dL=(.215,),eL=(1.,.1,-.7),wL=(.07,-.17,.74),shr=(3,3),vt=(.18,))}
DEFI=osc(GUARD,60,.5)
_f=curve([(0,'idle'),(6,D2(hp=(0,.012,.002),hr=(-2,0,-4),sp=(-3,0,0),ch=(-3,0,-2),hd=(2,0,0),pw=(.3,),gR=(-.20,-.15,.62),wL=(.22,-.06,.56),shr=(5,5))),(11,D2(pw=(0,),gR=(-.16,-.19,.63),ld=(.32,-.12,.93),fL=(.02,-.075,0),fLr=(0,8),aL=(.35,),wL=(.15,-.16,.68),eL=(1,.3,-.5),eR=(-1,.3,-.5))),(16,{**GUARD,'hp':(.005,.045,-.077),'hr':(8,0,10)}),(22,GUARD),(30,GUARD)])
def DEF(t):
    P=_f(t);pe(P,t,'L',5.8,11.2,.03);pe(P,t,'R',10.8,16.2,.03);return P
# ATAQUE: Chaos Scepter Blast (Death Ultima). Ergue o cajado, a esfera de relampagos cresce na ponta, mira com a mao esquerda e arremessa
FIRE=47;HITF=56
# Pedido do usuario: ele flutua e faz a magia no ar, braco esticado para o lado e cajado apontado para o alvo (pose do Mago Negro no anime).
# agacha, sobe, carrega ja na pose, recua, dispara, fica pairando e pousa. `dz` gira o cajado dentro do punho para o pulso nao quebrar.
ALT=.26;mira=lambda g,z=ALT:tuple(nz(A([0,-2.3,.42])-A(g)-A([0,0,z])))
AR=dict(fL=(.105,.13,.035),fLr=(55,8),fR=(-.045,-.055,.075),fRr=(38,0))
G1=(-.360,-.305,.660);G2=(-.350,-.245,.650);G3=(-.338,-.345,.655);G4=(-.342,-.310,.660)
VOA=D2(hp=(0,0,0),hr=(9,0,26),sp=(2,0,8),ch=(1,0,10),hd=(8,0,6),**AR,gW=G1,ld=mira(G1),eR=(-.5,.2,-1),dz=(.5,),wL=(.275,.030,.520),eL=(.5,.9,0),shr=(4,2),vt=(.75,))
ATK_=curve([(0,'idle'),
 (9,D2(hp=(0,.012,-.075),hr=(8,0,4),sp=(6,0,0),ch=(5,0,0),hd=(14,0,0),gW=(-.195,-.185,.560),ld=(-.03,-.10,.99),wL=(.20,-.03,.49),vt=(.22,))),
 (11,D2(hp=(0,.010,-.066))),
 (15,D2(hp=(0,0,.004),hr=(4,0,12),sp=(1,0,3),ch=(0,0,4),hd=(6,0,2),fLr=(34,2),fRr=(30,-3),fL=(.01,.01,0),fR=(-.004,.022,0),gW=(-.250,-.215,.620),ld=(-.05,-.42,.90),dz=(.15,),wL=(.215,-.02,.500),vt=(.4,))),
 (20,D2(hr=(4,0,20),sp=(0,0,6),ch=(-1,0,8),hd=(4,0,4),fL=(.035,.09,.03),fLr=(50,0),fR=(-.018,-.02,.045),fRr=(38,0),gW=(-.300,-.245,.650),ld=(-.02,-.86,.35),dz=(.5,),wL=(.252,-.01,.515),vt=(.65,))),
 (27,VOA),(34,VOA),
 (42,D2(hr=(2,0,34),sp=(-2,0,9),ch=(-3,0,12),hd=(4,0,8),gW=G2,ld=mira(G2),fL=(.10,.10,.045),fR=(-.045,-.07,.10),wL=(.255,-.03,.560),vt=(.9,))),
 (FIRE,D2(hr=(17,0,26),sp=(5,0,8),ch=(4,0,8),hd=(8,0,6),gW=G3,ld=mira(G3),fL=(.105,.175,.045),fLr=(60,8),fR=(-.045,-.025,.075),wL=(.280,.055,.525),vt=(1.,))),
 (FIRE+4,D2(hr=(13,0,29),sp=(3,0,8),gW=G4,ld=mira(G4),vt=(1.05,))),
 (FIRE+12,D2(hr=(12,0,27),sp=(3,0,8),ch=(2,0,9),gW=G4,ld=mira(G4),fL=(.105,.145,.035),fLr=(56,8),vt=(.8,))),
 (FIRE+26,{**VOA,'vt':(.55,)}),
 (FIRE+36,D2(hr=(5,0,14),sp=(0,0,4),ch=(-1,0,4),hd=(12,0,2),fL=(.02,.05,.02),fLr=(42,2),fR=(-.012,.0,.03),fRr=(34,-3),gW=(-.262,-.235,.635),ld=(-.04,-.42,.90),dz=(.45,),wL=(.225,-.01,.515),vt=(.6,))),
 (FIRE+43,D2(hp=(0,.0,.0),hr=(3,0,7),sp=(1,0,0),ch=(0,0,-1),hd=(12,0,0),fL=FL,fLr=(30,4),fR=FR,fRr=(28,-6),gW=(-.205,-.165,.630),ld=(-.03,-.16,.985),dz=(0,),wL=(.195,-.02,.495),vt=(.35,))),
 (FIRE+49,D2(hp=(0,.008,-.058),hr=(7,0,5),sp=(4,0,-1),ch=(3,0,-2),hd=(10,0,0),fLr=(0,4),fRr=(0,-6),gW=planta(-.186,-.105,LD0),ld=LD0,eR=BASE['eR'],wL=(.18,-.045,.480),eL=BASE['eL'],shr=(0,0),vt=(.1,))),
 (110,'idle')])
def voo(t):  # altura: sobe, paira e pousa
    s=lambda a,b:(lambda u:u*u*u*(u*(6*u-15)+10))(np.clip((t-a)/(b-a),0,1))
    return ALT*s(11,29)*(1-s(68,92))+(.012*sin((t-29)*2*pi/36) if 29<t<68 else 0)*min(1,max(0,min(t-29,68-t))/6)
def ATK(t):
    P=ATK_(t);z=voo(t)   # sobe quadril, pes e cajado; o Root fica parado, porque o alvo.js conta com isso
    k=np.clip((z-.02)/.15,0,1);k=k*k*(3-2*k)   # perto do chao o pe fica no lugar, sem deslizar
    for s,q in(('L',FL),('R',FR)):P['f'+s]=A(q)*(1-k)+P['f'+s]*k;P[f'f{s}r'][1]=BASE[f'f{s}r'][1]*(1-k)+P[f'f{s}r'][1]*k
    for s in'LR':P['f'+s][2]=max(P['f'+s][2],0);P[f'f{s}r'][0]=max(P[f'f{s}r'][0],0)*(.6+.4*min(1,z/.05))
    if 24<t<FIRE-3:k=min(1,(t-24)/10);P['ld']+=A([sin(t*2.7),0,sin(t*3.4)])*.006*k   # treme com a carga
    if FIRE+1<t<FIRE+20:k=(1-(t-FIRE)/20);P['gW']+=A([sin(t*2.9),0,sin(t*3.7)])*.0035*k
    P['gW'][2]=max(P['gW'][2],planta(0,0,P['ld'])[2]-z)   # a base do cajado nunca entra no chao
    for k in('hp','fL','fR','gW'):P[k][2]+=z
    return P
HIT=D2(hp=(.01,.075,-.03),hr=(-9,2,10),sp=(-9,2,6),ch=(-11,2,8),hd=(-24,6,14),pw=(0,),gR=(-.255,-.13,.60),ld=(-.30,.05,.95),wL=(.235,-.085,.530),eL=(.7,.8,0),shr=(6,6),vt=(.35,))
_d=curve([(0,'idle'),(3,HIT),(8,D2(hp=(.012,.095,-.05),hr=(-7,2,9),sp=(-6,1,5),ch=(-6,1,6),hd=(-8,-4,12),fR=(-.01,.135,0),fRr=(0,-12),gR=(-.25,-.14,.61),ld=(-.26,-.05,.96),wL=(.215,-.08,.515),vt=(.5,))),
 (16,D2(hp=(.004,.065,-.052),hr=(7,0,4),sp=(5,0,0),ch=(5,0,0),hd=(16,0,2),gR=(-.215,-.17,.675),ld=(-.08,-.12,.99),wL=(.19,-.09,.53),shr=(2,2),vt=(.2,))),
 (26,D2(hp=(0,.012,-.018),hr=(2,0,4),sp=(0,0,0),ch=(0,0,-2),hd=(8,0,0),fR=FR,fRr=(0,-6),pw=(.85,),wL=(.172,-.035,.485),ld=LD0,eL=BASE['eL'],shr=(0,0),vt=(.12,))),(34,'idle')])
def DMG(t):
    P=_d(t);pe(P,t,'R',3,8,.03);pe(P,t,'R',16,26,.026)
    if 26<t<34:P['pw'][0]=min(1,.85+.15*(t-26)/4)
    return P
# DESTROY: golpe, crava o cajado para nao cair, ultimo grito para o ceu, cai de joelho agarrado nele e afunda
PX,PY=-.185,-.325;LDK=(.02,.22,.975)
KN=D2(hp=(.0,.055,-.262),hr=(8,0,4),sp=(10,0,-2),ch=(9,0,-2),hd=(30,3,3),fL=(.01,-.075,0),fLr=(0,8),fR=(-.012,.205,.012),fRr=(66,-6),pw=(1,),gW=planta(PX,PY,LDK),ld=LDK,eR=(-.7,.1,-1),wL=(.215,-.045,.505),eL=(.8,.6,0),shr=(-2,8),vt=(.1,))
_x=curve([(0,'idle'),(3,HIT),(11,D2(hp=(.02,.085,-.055),hr=(-4,-3,8),sp=(-2,-3,4),ch=(-2,-2,5),hd=(4,-8,8),fR=(-.012,.13,0),fRr=(0,-12),gR=(-.24,-.17,.665),ld=(-.20,-.12,.97),wL=(.215,-.09,.515))),
 (20,D2(hp=(-.008,.045,-.085),hr=(9,3,2),sp=(7,2,0),ch=(7,2,0),hd=(20,5,2),pw=(1,),gW=planta(PX,PY,LDK),ld=LDK,wL=(.16,-.13,.56),shr=(0,4),vt=(.15,))),
 (27,D2(hp=(-.008,.043,-.088))),
 (36,D2(hp=(0,.04,-.045),hr=(-3,0,3),sp=(-8,0,0),ch=(-10,0,0),hd=(-32,0,0),wL=(.225,-.02,.515),eL=(.6,.8,0),shr=(8,6),vt=(.8,))),
 (42,D2(hp=(0,.038,-.048),hd=(-34,2,-2),vt=(.95,))),
 (56,KN),(60,{**KN,'hp':(0,.055,-.252),'hd':(24,3,3)}),(66,{**KN,'hd':(34,3,3)}),(72,{**KN,'rz':(-.01,)}),(92,{**KN,'rz':(-.45,),'hd':(38,3,3),'vt':(.35,)}),(108,{**KN,'rz':(-1.0,),'hd':(40,3,3),'vt':(.5,)}),(122,{**KN,'rz':(-1.42,),'hd':(40,3,3),'vt':(.5,)})])
def DST(t):
    P=_x(t);pe(P,t,'R',3,11,.03);pe(P,t,'R',42,56,.028);pe(P,t,'L',42,56,.022)
    if 30<t<48:P['gW']=P['gW']+0
    return P
# SUMMON: sobe da carta de cabeca baixa com o cajado junto ao peito, gira o cajado, crava no chao e abre o braco
RISE=D2(hp=(0,.0,-.02),hr=(3,0,0),sp=(4,0,0),ch=(4,0,0),hd=(26,0,0),fL=FL,fR=FR,pw=(0,),gR=(-.095,-.205,.680),ld=(-.02,-.04,1),eR=(-1,.1,-.6),aL=(1,),dL=(-.10,),wL=(.05,-.16,.60),eL=(1,.0,-.25),shr=(0,0),vt=(.55,))
SLAM=98;LDS=(-.05,-.06,.995)
SM_=curve([(0,{**RISE,'rz':(-1.45,)}),(14,{**RISE,'rz':(-1.36,)}),(40,{**RISE,'rz':(-.66,)}),(62,{**RISE,'rz':(-.09,)}),(71,{**RISE,'rz':(0,)}),(76,{**RISE,'rz':(0,),'hp':(0,.01,-.055),'hr':(6,0,0),'hd':(24,0,0),'vt':(.3,)}),
 (82,D2(hp=(0,.02,-.02),hr=(0,0,8),sp=(0,0,3),ch=(0,0,4),hd=(8,0,0),aL=(0,),wL=(.175,-.08,.505),gR=(-.15,-.27,.735),ld=(-.02,-.04,1),eR=(-1,.2,-.6),eL=(.7,.7,0),vt=(.35,))),
 (91,D2(hp=(0,.012,.0),hr=(-1,0,5),sp=(-2,0,1),ch=(-2,0,1),hd=(0,0,0),gR=(-.20,-.250,.735),ld=LDS,wL=(.195,-.07,.500),eL=(.6,.8,0),shr=(2,8),vt=(.45,))),
 (SLAM-3,D2(gR=(-.205,-.24,.730),pw=(.1,),gW=planta(-.205,-.165,LDS))),
 (SLAM,D2(hp=(0,-.012,-.034),hr=(6,0,2),sp=(4,0,0),ch=(3,0,0),hd=(10,0,0),pw=(1,),wL=(.205,-.075,.500),eL=(.6,.8,0),shr=(0,0),vt=(.7,))),
 (SLAM+6,D2(hp=(0,-.004,-.008),hr=(1,0,3),sp=(-1,0,0),ch=(-2,0,-1),hd=(0,0,0),wL=(.212,-.040,.500),shr=(3,1),vt=(.9,))),
 (SLAM+22,D2(hp=(0,-.003,-.009),wL=(.210,-.038,.500),hd=(1,0,0),vt=(.55,))),
 (SLAM+38,D2(hp=(0,0,-.008),hr=(0,0,4),sp=(-1,0,0),ch=(-1,0,-2),hd=(4,0,0),wL=(.180,-.032,.485),eL=(.7,.7,0),hL=(0,0,0),shr=(1,0),vt=(.2,),gW=planta(-.205,-.165,LDS),ld=LDS)),
 (150,'idle')])
def SMN(t):
    P=SM_(t)
    if 79<t<92:u=(t-79)/13;P['gi']=360*(u*u*(3-2*u))
    if t>SLAM+22:   # a base do cajado escorrega de leve ate o lugar do Idle, levantada
        u=np.clip((t-SLAM-24)/16,0,1);u=u*u*(3-2*u);l=nz(A(LDS)*(1-u)+A(LD0)*u);P['ld']=l;P['gW']=A(planta(-.205+(.205-.186)*u,-.165+(.165-.105)*u,l,.003+.03*sin(pi*u)))
    elif t>=SLAM-3:P['gW']=A(planta(-.205,-.165,P['ld']))
    return P
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,110,False),'Damage':(DMG,34,False),'Defense':(DEF,30,False),'Destroy':(DST,122,False),'Summon':(SMN,150,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
