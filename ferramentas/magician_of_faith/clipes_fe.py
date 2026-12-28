from math import sin,cos
sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def pe(P,t,s,t0,t1,h,g=0.):
    if t0<t<t1:k=sin(pi*(t-t0)/(t1-t0))**.7;P['f'+s][2]+=h*k;P[f'f{s}r'][0]+=g*k
def osc(base,N,br=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);S=lambda p,k=1:sin(k*a-p)+sin(p);u=1-cos(2*a)
        P['hp']+=A([.006*s,0,-.0030*u])*br;P['hr'][1]+=1.0*br*s;P['sp'][0]+=-.8*br*S(.3,2);P['ch'][0]+=-1.3*br*S(.5,2);P['ch'][1]+=-.9*br*s;P['shr']+=1.5*br*S(.6,2);P['hd'][0]+=1.1*br*S(.9,2);P['hd'][1]+=.8*br*S(.5);P['hd'][2]+=3.*br*S(.8)
        P['wR']+=A([-.004*S(.7),-.005*S(.9,2),.004*S(.8,2)])*br;P['gR'][0]+=4*br*S(1.2,2);P['wL']+=A([.0,-.002,.0030])*S(.7,2)*br;return P
    return f
def macio(fn,N,sg,fora=('fL','fLr','fR','fRr','rz','tp')):
    """filtro gaussiano no tempo (sg em quadros): tira paradas e trancos entre poses sem mudar a primeira nem a ultima"""
    m=4;n=N*m;w=int(3*sg*m);K=np.exp(-.5*(np.arange(-w,w+1)/(sg*m))**2);K/=K.sum();L=[fn(i/m) for i in range(n+1)];F={}
    for k in L[0]:
        y=np.stack([np.atleast_1d(A(p[k],float)) for p in L])
        if k not in fora:e=np.r_[2*y[:1]-y[w:0:-1],y,2*y[-1:]-y[-2:-w-2:-1]];y=np.stack([np.convolve(e[:,j],K,'valid') for j in range(y.shape[1])],1)
        F[k]=y
    def g(t):u=min(max(t,0),N)*m;i=min(int(u),n-1);u-=i;return {k:v[i]*(1-u)+v[i+1]*u for k,v in F.items()}
    return g
_i=osc(BASE,120)
def IDLE(t):   # respira, passa o peso e olha para a lua do cajado
    P=_i(t);g=sm((t-34)/16)*(1-sm((t-76)/18));P['hd']+=A([-6.,2,20.])*g;P['ch'][2]+=3*g;return P
UP=lambda x=0,y=0:tuple(nz([x,y,1.]))
B0=dict(BASE)
GUARD={**BASE,**D2(hp=(.0,.022,-.050),hr=(6,0,-8),sp=(5,0,3),ch=(5,0,5),hd=(8,0,0),fL=(.010,-.045,0),fLr=(0,4),fR=(-.012,.060,0),fRr=(0,-14),wL=(.135,-.170,.650),ld=UP(-.20,-.08),lr=(0,),tp=(0,),eL=(.8,.4,-.7),
 wR=(-.070,-.205,.680),eR=(-.55,.25,-1.),tR=(-55,),gR=(-14,0,0),shr=(2,2))}
DEFI=osc(GUARD,60,.75)
# um gesto so: recua de leve, o cajado e a mao direita sobem juntos em arco ate a frente do peito, o corpo assenta depois deles
_f=curve([(0,'idle'),(5,D2(hp=(0,-.006,-.004),hr=(-1,0,3),sp=(-1,0,1),ch=(-2,0,2),hd=(-1,0,1),wL=tuple(A(B0['wL'])+[.018,-.016,.020]),ld=UP(.06,-.02),tp=(0,),wR=(-.145,-.040,.520),shr=(1,1))),
 (12,D2(hp=(0,.012,-.034),hr=(4,0,-4),sp=(3,0,2),ch=(3,0,3),hd=(4,0,0),wL=(.175,-.140,.640),ld=UP(-.06,-.05),eL=(.8,.5,-.6),wR=(-.135,-.150,.615),eR=(-.6,.4,-.8),tR=(-35,),gR=(-8,0,0),shr=(3,3))),
 (19,{**GUARD,**D2(hp=(0,.027,-.058),hr=(8,0,-9),sp=(6,0,3),wL=(.132,-.176,.660),wR=(-.068,-.210,.692))}),(30,GUARD)])
_f=curve([(0,'idle')]+[(3,D2(fL=B0['fL'],fR=B0['fR']))]) if 0 else _f
_g=macio(_f,30,1.5)
def DEF(t):
    P=_g(t);k1,k2=sm((t-4)/6),sm((t-9)/8);P['fL']=A(GUARD['fL'],float)*k1;P['fLr']=A(GUARD['fLr'],float)*k1;P['fR']=A(GUARD['fR'],float)*k2;P['fRr']=A(GUARD['fRr'],float)*k2;P['tp']=A([1-sm(t/5)])
    pe(P,t,'L',4,10,.018,-6);pe(P,t,'R',9,17,.022,8);return P
# ATAQUE: ergue a lua do cajado, a energia da lua se junta nela, passo a frente e golpe de cima para baixo que lanca a lua crescente
FIRE=39
RB=D2(fL=(.008,-.105,0),fLr=(0,4))
RBO=(16,4)
THR=D2(eL=(1.,.2,-.2),wR=(-.208,.066,.555),rb=RBO,eR=(-.35,1.,-.1),tR=(0,),gR=(0,0,0))
_a=curve([(0,'idle'),
 (6,D2(hp=(0,.004,-.026),hr=(3,0,3),sp=(2,0,2),ch=(2,0,2),hd=(6,0,6),wL=(.182,-.092,.630),ld=UP(.02,-.09),wR=(-.128,-.055,.505))),
 (16,D2(hp=(-.004,.022,-.024),hr=(-2,0,6),sp=(-2,0,4),ch=(-3,0,5),hd=(-9,-2,13),wL=(.180,-.170,.690),ld=UP(-.03,.02),eL=(.5,.35,-1.),wR=(-.150,-.140,.600),eR=(-.5,.6,-.8),tR=(-20,),shr=(3,1))),
 (25,D2(hp=(-.006,.040,-.036),hr=(-5,0,9),sp=(-4,0,6),ch=(-5,-1,7),hd=(-4,0,3),fRr=(0,-10),wL=(.165,-.180,.755),ld=UP(-.05,.20),eL=(.45,.25,-1.),wR=(-.130,-.220,.700),eR=(-.4,.3,-1.),tR=(-45,),gR=(-24,0,0),shr=(7,2))),
 (32,D2(hp=(-.006,.052,-.044),hr=(-7,0,10),sp=(-6,0,7),ch=(-7,-1,8),hd=(0,0,0),wL=(.170,-.150,.775),ld=UP(-.05,.42),shr=(9,3))),
 (36,D2(hp=(0,-.010,-.040),hr=(4,0,1),sp=(3,0,0),ch=(3,0,0),hd=(4,0,0),wL=(.192,-.155,.690),ld=tuple(nz([-.05,-.62,.78])),eL=(.8,.2,-.6),wR=(-.175,-.090,.600),gR=(-8,0,0),tR=(-15,),shr=(6,2))),
 (FIRE,D2(hp=(.004,-.054,-.054),hr=(10,0,-7),sp=(8,0,-5),ch=(7,0,-6),hd=(6,0,0),fRr=(14,-12),wL=(.202,-.135,.585),ld=tuple(nz([-.04,-.985,-.02])),**THR,shr=(2,2))),
 (FIRE+4,D2(hp=(.004,-.063,-.060),hr=(12,0,-8),ld=tuple(nz([-.04,-.98,-.09])),wL=(.202,-.135,.572))),
 (FIRE+11,D2(hp=(.004,-.056,-.054),hr=(10,0,-7),ld=tuple(nz([-.04,-.985,.02])),wL=(.202,-.132,.582))),
 (FIRE+19,D2(hp=(.003,-.048,-.046),hr=(8,0,-5),sp=(6,0,-3),ch=(5,0,-4),hd=(4,0,0),fRr=(10,-10),ld=tuple(nz([-.05,-.95,.18])),wL=(.202,-.128,.590),wR=(-.188,.060,.550))),
 (FIRE+30,D2(hp=(.0,-.018,-.028),hr=(3,0,-2),sp=(3,0,-1),ch=(2,0,-2),hd=(2,0,2),fRr=(0,-4),wL=(.206,-.110,.618),ld=tuple(nz([-.12,-.42,.90])),eL=(.8,.5,-.3),wR=(-.150,-.010,.510),rb=(0,0),eR=B0['eR'],shr=(2,1))),
 (FIRE+42,D2(hp=(0,.0,-.016),hr=(0,0,0),sp=(1,0,0),ch=(1,0,0),hd=(3,0,3),wL=(.190,-.066,.602),ld=tuple(nz(D0+[-.05,-.03,0])),eL=B0['eL'],wR=B0['wR'],fRr=(0,0),shr=(0,0))),(96,'idle')])
_a2=macio(_a,96,1.1)
def ATK(t):
    P=_a2(t);k=sm((t-32)/(FIRE-32))*(1-sm((t-FIRE-29)/8));P['fL']=A(RB['fL'],float)*k;P['fLr']=A(RB['fLr'],float)*k;P['tp']=A([1-sm(t/7)+sm((t-82)/10)])
    pe(P,t,'L',32,FIRE,.030,-10);pe(P,t,'L',FIRE+29,FIRE+37,.020,-6)
    if 16<=t<=33:k=min(1,(t-16)/6,(33-t)/3);P['ld']+=A([sin(t*2.7),sin(t*3.3),0])*.010*k;P['ch']+=A([.4*sin(t*2.6),0,.4*sin(t*3.1)])*k
    return P
HIT=D2(tp=(0,),hp=(-.004,.052,-.022),hr=(-10,3,-6),sp=(-8,2,-6),ch=(-10,2,-8),hd=(-24,8,-16),wL=(.215,-.075,.660),ld=UP(.20,.12),wR=(-.195,-.090,.620),eR=(-.8,.4,-.4),tR=(-30,),gR=(-24,0,0),shr=(9,10))
_d=curve([(0,'idle'),(3,HIT),(8,D2(hp=(-.004,.078,-.034),hr=(-9,2,-5),sp=(-6,2,-5),ch=(-7,2,-6),hd=(-12,2,-14),fR=(-.006,.085,0),fRr=(0,-10),wL=(.210,-.080,.640),ld=UP(.12,.05),wR=(-.185,-.080,.590),shr=(7,8))),
 (16,D2(hp=(0,.045,-.044),hr=(6,-1,0),sp=(5,0,0),ch=(6,0,0),hd=(13,0,0),wL=(.212,-.105,.605),ld=UP(-.10,-.16),wR=(-.120,-.100,.540),gR=(0,0,0),tR=(-10,),shr=(1,2))),
 (24,D2(fR=(0,0,0),fRr=(0,0))),(27,D2(hp=(0,.004,-.016),hr=(1,0,0),sp=(1,0,0),ch=(0,0,0),hd=(3,0,0),wL=tuple(A(B0['wL'])+[.016,-.010,.016]),ld=UP(-.01,-.09),wR=B0['wR'],eR=B0['eR'],tR=(0,),shr=(0,0))),(31,D2(tp=(1,),wL=B0['wL'],ld=B0['ld'])),(36,'idle')])
def DMG(t):
    P=_d(t);pe(P,t,'R',3,8,.022,8);pe(P,t,'R',16,24,.018,6);return P
# DESTROY: golpe, passo em falso, se apoia no cajado, os joelhos cedem, curva-se sobre a carta e afunda
KN=D2(hp=(0,.030,-.175),hr=(8,0,4),sp=(7,0,2),ch=(8,0,2),hd=(26,4,8),fL=(.0,.090,0),fLr=(40,4),fR=(-.0,.110,0),fRr=(45,-4),wL=(.215,-.130,.690),ld=UP(-.22,-.42),tp=(0,),eL=(.9,.3,-.5),wR=(-.160,-.120,.600),eR=(-.8,.5,-.3),tR=(-20,),gR=(0,0,0),shr=(6,-2))
DWN=D2(hp=(0,.045,-.205),hr=(26,0,5),sp=(22,0,3),ch=(20,2,3),hd=(66,8,14),fL=(.0,.10,0),fR=(0,.12,0),wL=(.240,-.165,.715),ld=tuple(nz([-.22,-.90,.24])),eL=(1.,.2,.1),wR=(-.175,-.185,.720),eR=(-.9,.3,.1),tR=(-20,),gR=(10,0,0),shr=(0,-4))
_x=curve([(0,'idle'),(3,HIT),(10,D2(hp=(.004,.070,-.036),hr=(-5,-4,-4),sp=(-3,-2,-4),ch=(-3,-3,-4),hd=(0,-8,-6),fR=(-.008,.095,0),fRr=(0,-10),wL=(.212,-.085,.630),ld=UP(.02,-.03),wR=(-.185,-.070,.580))),
 (19,D2(hp=(.012,.050,-.062),hr=(8,3,3),sp=(6,2,2),ch=(7,2,3),hd=(20,4,6),wL=(.208,-.120,.640),ld=UP(-.13,-.22),wR=(-.105,-.130,.600),gR=(0,0,0),shr=(6,2))),
 (26,D2(hp=(.010,.050,-.080),hr=(9,3,4),hd=(14,2,8),fL=(0,0,0),fLr=(4,0),fR=(-.004,.095,0),fRr=(10,-8),ld=UP(-.16,-.28),wL=(.208,-.125,.655))),
 (36,KN),(40,{**KN,'hp':(0,.030,-.163),'hd':(20,3,7)}),(46,{**KN,'hp':(0,.032,-.180),'hr':(11,0,4),'hd':(32,4,9)}),(56,DWN),(59,{**DWN,'hp':(0,.045,-.198),'hd':(62,8,14)}),(63,DWN),(96,DWN)])
def DST(t):
    P=_x(t);pe(P,t,'R',3,10,.022,8);pe(P,t,'L',26,36,.016);P['rz'][0]=-.92*sm((t-57)/80)/sm(39/80) if t>57 else 0;return P
# SUMMON: sobe da carta recolhida e girando de leve, abre os olhos para a frente, apresenta o cajado, abre a mao direita e apoia o cajado na carta
LOW=D2(tp=(0,),hp=(0,.010,-.034),hr=(5,0,-9),sp=(6,0,-7),ch=(8,0,-9),hd=(28,0,-16),wL=(.150,-.180,.640),ld=UP(-.04,-.06),eL=(.6,.4,-.9),wR=(-.070,-.190,.650),eR=(-.55,.3,-1.),tR=(-50,),gR=(-10,0,0),shr=(0,0))
_s=curve([(0,LOW),(16,{**LOW,'hd':(26,0,-14)}),(30,{**LOW,**D2(hp=(0,.006,-.026),hr=(4,0,-4),sp=(4,0,-3),ch=(5,0,-4),hd=(20,0,-7),wL=(.160,-.180,.650))}),
 (43,D2(hp=(0,.004,-.030),hr=(3,0,1),sp=(2,0,1),ch=(2,0,2),hd=(8,0,0),wL=(.180,-.180,.665),ld=UP(-.02,-.04),wR=(-.105,-.180,.635),tR=(-40,))),
 (56,D2(hp=(0,-.002,-.010),hr=(-2,0,4),sp=(-3,0,3),ch=(-5,0,4),hd=(-6,0,3),wL=(.205,-.165,.700),ld=UP(.0,-.02),eL=(.6,.35,-.9),wR=(-.200,-.110,.600),eR=(-.45,.8,-.6),tR=(-55,),gR=(-10,0,0),shr=(4,3))),
 (66,D2(hp=(0,-.002,-.012),hr=(-2,0,3),hd=(-4,0,2),wL=(.204,-.160,.694),wR=(-.202,-.100,.592))),
 (79,D2(hp=(0,0,-.020),hr=(2,0,0),sp=(2,0,0),ch=(2,0,0),hd=(5,0,0),wL=tuple(A(B0['wL'])+[.008,-.014,.022]),ld=UP(-.01,-.09),eL=B0['eL'],wR=(-.150,-.050,.520),eR=B0['eR'],tR=(-10,),gR=(0,0,0),shr=(0,0))),(92,'idle')])
_s2=macio(_s,92,2.2)
def SMN(t):
    P=_s2(t);u=min(1,max(0,(t-1)/42));P['rz'][0]=-1.06*(1-(1-(1-u)**2.2)*sm(u*2.2)) if t<43 else 0;P['tp']=A([sm((t-78)/8)]);return P
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,96,False),'Damage':(DMG,36,False),'Defense':(DEF,30,False),'Destroy':(DST,96,False),'Summon':(SMN,92,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
