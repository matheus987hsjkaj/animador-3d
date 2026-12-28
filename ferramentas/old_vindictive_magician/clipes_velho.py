from math import sin,cos
sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
W0=A(H['Hand.L'],float);wl=lambda x=0,y=0,z=0:tuple(W0+[x,y,z])   # punho esquerdo a partir do repouso (+x fora, -y frente)
def osc(base,N,br=1.):
    def f(t):
        a=2*pi*t/N;P={k:np.atleast_1d(A(v,float)).copy() for k,v in base.items()};s=sin(a);S=lambda p,k=1:sin(k*a-p)+sin(p);u=1-cos(2*a)
        P['hp']+=A([.007*s,.003*S(.5),-.0040*u])*br;P['hr'][1]+=1.1*br*s;P['sp'][0]+=1.0*br*S(.3,2);P['ch'][0]+=1.5*br*S(.5,2);P['ch'][1]+=-.8*br*s;P['ch'][2]+=1.5*br*S(.4);P['shr']+=1.6*br*S(.7,2);P['hd'][0]+=1.6*br*S(.9,2);P['hd'][2]+=3.*br*S(.8);P['jw'][0]+=1.5*br*(1-cos(2*a-.6)-(1-cos(.6)))
        P['wL']+=A([.004*S(.7),-.006*S(.9,2),.007*S(.8,2)])*br;P['gL'][0]+=3*br*S(1.2,2);P['gL'][1]+=3*br*S(.4)
        for i in range(5):P['fg'][i]+=7*br*S(.6+.55*i,2)   # dedos ondulam um depois do outro
        return P
    return f
def macio(fn,N,sg,fora=('rz','sb','fr','tr')):
    """filtro gaussiano no tempo (sg em quadros): tira paradas e trancos entre poses sem mudar a primeira nem a ultima"""
    m=4;n=N*m;w=int(3*sg*m);K=np.exp(-.5*(np.arange(-w,w+1)/(sg*m))**2);K/=K.sum();L=[fn(i/m) for i in range(n+1)];F={}
    for k in L[0]:
        y=np.stack([np.atleast_1d(A(p[k],float)) for p in L])
        if k not in fora:e=np.r_[2*y[:1]-y[w:0:-1],y,2*y[-1:]-y[-2:-w-2:-1]];y=np.stack([np.convolve(e[:,j],K,'valid') for j in range(y.shape[1])],1)
        F[k]=y
    def g(t):u=min(max(t,0),N)*m;i=min(int(u),n-1);u-=i;return {k:v[i]*(1-u)+v[i+1]*u for k,v in F.items()}
    return g
def arrasta(fn,N,d=3.):   # o pano do manto segue o quadril com atraso
    def g(t):P=fn(t);k=sm(t/4)*sm((N-t)/4);P['lag']=A((A(P['hp'])-A(fn(max(0,t-d))['hp']))*k)*[1,1,.4];return P
    return g
_i=osc(BASE,120)
def IDLE(t):   # respira apoiado no cajado, dedos se mexem, espia de lado
    P=_i(t);g=sm((t-40)/9)*(1-sm((t-80)/12));P['hd']+=A([3.,5,-13.])*g;P['ch'][2]+=-2.5*g;P['jw'][0]+=3*g;return P
# --- defesa: recua, traz o cajado para a frente e a mao aberta sustenta o escudo por tras
GUARD={**BASE,**D2(hp=(.0,.045,-.050),hr=(5,0,-5),sp=(4,0,-2),ch=(2,0,-2),hd=(3,0,-2),jw=(4,),sb=(.012,-.004,.0),sd=(-3,-1),sg=(-.005,),wL=wl(-.026,.070,.035),eL=(.9,.5,-.8),gL=(-34,0,8),fg=(-8,-8,-8,-8,-6),shr=(4,3),fr=(0,.012),tr=(0,.030))}
DEFI=osc(GUARD,60,.55)
_f=curve([(0,'idle'),(6,D2(hp=(0,-.004,-.012),hr=(2,0,2),ch=(2,0,2),sb=(.012,.004,.022),sd=(2,1),wL=wl(-.012,.030,-.030),gL=(6,0,0),fg=(20,20,20,20,12))),
 (13,D2(hp=(0,.030,-.040),hr=(4,0,-3),sp=(3,0,-1),ch=(1,0,-1),hd=(2,0,-1),sb=(.045,.024,.034),sd=(-1,0),wL=wl(-.022,.060,.000),gL=(-16,0,4),fg=(4,4,4,4,2),shr=(3,3))),
 (19,{**GUARD,**D2(hp=(0,.054,-.058),hr=(6,0,-6),wL=wl(-.026,.062,.042),gL=(-38,0,8),fg=(-12,-12,-12,-12,-9))}),(30,GUARD)])
_g=macio(_f,30,1.5)
def DEF_(t):
    P=_g(t);k=sm((t-3)/12);P['sb']=A(GUARD['sb'],float)*k+A([0,0,.030*sin(pi*min(1,max(0,(t-2)/13)))**.8 if 2<t<15 else 0]);P['fr']=A(GUARD['fr'],float)*sm((t-6)/9);P['tr']=A(GUARD['tr'],float)*sm((t-3)/8);return P
DEF=arrasta(DEF_,30)
# --- ATAQUE (pose da carta): finca o cajado, a maldicao sobe em volta dele e se junta na mao; a garra avanca aberta e lanca; ele fecha a mao e a maldicao esmaga o alvo
FIRE,CHEGA,ESM=39,49,62
CARTA=D2(hp=(.012,-.075,-.045),hr=(9,0,-13),sp=(7,0,-8),ch=(4,0,-9),hd=(4,-3,-14),jw=(11,),wL=wl(-.030,-.098,.120),eL=(.9,.2,-.7),gL=(-38,0,0),fg=(-16,-14,-14,-16,-16),shr=(10,2),sd=(0,-4),vt=(.10,.05))
_a=curve([(0,'idle'),
 (7,D2(hp=(-.006,.012,-.008),hr=(-2,0,5),sp=(-1,0,3),ch=(-1,0,4),hd=(-3,0,-4),sd=(-2,1),wL=wl(-.010,.030,-.010),gL=(6,0,-6),fg=(8,8,8,8,5))),
 (13,D2(hp=(-.010,.014,-.040),hr=(4,0,8),sp=(3,0,5),ch=(3,0,6),hd=(6,0,-2),jw=(3,),sd=(0,0),wL=wl(.004,.062,-.040),gL=(12,0,-18),fg=(18,18,18,18,10),shr=(2,0))),
 (22,D2(hp=(-.012,.030,-.034),hr=(0,0,12),sp=(-1,0,8),ch=(-3,0,10),hd=(1,3,0),jw=(5,),wL=wl(.004,.072,-.016),eL=(1.,.6,-.6),gL=(16,0,-34),fg=(26,28,30,30,16),shr=(3,1),vt=(.03,.05))),
 (32,D2(hp=(-.012,.044,-.046),hr=(-4,0,15),sp=(-3,0,10),ch=(-5,0,12),hd=(2,4,1),jw=(7,),wL=wl(.006,.084,.006),gL=(12,0,-34),fg=(34,36,38,38,20),shr=(6,2),vt=(.02,.09))),
 (35,D2(hp=(-.004,.022,-.050),hr=(1,0,8),sp=(1,0,5),ch=(0,0,6),hd=(3,2,-4),wL=wl(.006,.050,.050),gL=(0,0,-16),fg=(24,24,24,24,14))),
 (FIRE,CARTA),(FIRE+4,D2(hp=(.014,-.086,-.052),hr=(11,0,-14),sp=(8,0,-9),wL=wl(-.030,-.104,.126),jw=(13,),vt=(.06,.02),fg=(-20,-18,-18,-20,-20))),
 (52,D2(hp=(.013,-.078,-.046),hr=(9,0,-13),sp=(7,0,-8),wL=wl(-.030,-.096,.120),jw=(9,),gL=(-30,0,0),fg=(-6,-4,-4,-6,-8),vt=(.02,.01))),
 (57,D2(hp=(.012,-.070,-.042),wL=wl(-.030,-.086,.114),gL=(-26,0,0),fg=(-2,2,4,4,-2))),
 (ESM,D2(hp=(.010,-.058,-.050),hr=(8,0,-10),sp=(6,0,-6),ch=(5,0,-6),hd=(7,-2,-11),jw=(12,),wL=wl(-.028,-.068,.108),gL=(6,0,0),fg=(86,90,92,92,62),shr=(8,2),vt=(0,0))),
 (68,D2(hp=(.010,-.054,-.044),wL=wl(-.028,-.062,.104),jw=(8,))),
 (80,D2(hp=(.004,-.020,-.022),hr=(3,0,-4),sp=(3,0,-3),ch=(2,0,-2),hd=(4,0,-6),jw=(3,),wL=wl(-.012,-.018,.040),eL=BASE['eL'],gL=(4,0,0),fg=(34,38,42,44,26),sd=(0,-1),shr=(3,0))),
 (92,D2(hp=(0,.002,-.006),hr=(0,0,0),sp=(0,0,0),ch=(1,0,0),hd=(1,0,-1),jw=(0,),wL=wl(0,.002,-.006),fg=(4,5,6,7,4),gL=(0,0,0),shr=(0,0),sd=(0,0))),(104,'idle')])
_a2=macio(_a,104,1.0)
def ATK_(t):
    P=_a2(t);P['sb']=A([0,0,.052*(sin(pi*(t-3)/10)**.8 if 3<t<13 else 0)]);k=sm((t-34)/6)*(1-sm((t-72)/12));P['fr']=A([.006,-.062])*k;P['tr']=A([0,-.012])*k
    if 14<=t<=37:k=min(1,(t-14)/8,(37-t)/3);P['wL']+=A([sin(t*2.9),sin(t*3.7),sin(t*2.3)])*.0022*k;P['ch']+=A([.35*sin(t*2.6),0,.35*sin(t*3.1)])*k
    if ESM-9<=t<=ESM+6:k=min(1,(t-ESM+9)/6,(ESM+6-t)/4);P['wL']+=A([sin(t*2.9),0,sin(t*2.3)])*.0022*k
    return P
ATK=arrasta(ATK_,104)
# --- dano: o golpe joga o tronco para tras, o cajado segura
HIT=D2(hp=(-.004,.062,-.022),hr=(-9,3,5),sp=(-8,2,4),ch=(-7,3,5),hd=(-16,8,10),jw=(14,),sd=(-5,2),wL=wl(.030,.050,.070),eL=(1.,.2,-.5),gL=(-22,0,0),fg=(-12,-14,-12,-14,-10),shr=(12,9),vt=(-.05,.04))
_d=curve([(0,'idle'),(3,HIT),(8,D2(hp=(-.004,.080,-.040),hr=(-7,2,4),sp=(-5,1,3),ch=(-5,2,4),hd=(-6,4,6),jw=(8,),wL=wl(.026,.056,.040),fg=(10,8,6,4,4),gL=(-6,0,0),shr=(8,7))),
 (16,D2(hp=(0,.044,-.052),hr=(7,-1,0),sp=(6,0,0),ch=(6,0,0),hd=(12,-2,-2),jw=(3,),sd=(1,0),wL=wl(-.010,.050,-.040),eL=BASE['eL'],gL=(8,0,0),fg=(26,28,30,30,18),shr=(1,1),vt=(0,0))),
 (27,D2(hp=(0,.008,-.014),hr=(1,0,0),sp=(1,0,0),ch=(1,0,0),hd=(3,0,0),jw=(1,),sd=(0,0),wL=wl(0,.008,-.008),gL=(0,0,0),fg=(5,6,7,7,4),shr=(0,0))),(36,'idle')])
_d2=macio(_d,36,.7)
def DMG_(t):P=_d2(t);k=sm((t-2)/5)*(1-sm((t-16)/9));P['tr']=A([0,.045])*k;P['fr']=A([0,.020])*k;return P
DMG=arrasta(DMG_,36)
# --- destruicao: golpe, se agarra ao cajado, as pernas cedem, tomba sobre a carta com a mao ainda procurando o alvo e afunda
KN=D2(hp=(.0,.020,-.150),hr=(8,0,-3),sp=(7,0,-2),ch=(6,0,-2),hd=(18,4,-4),jw=(5,),sd=(4,2),sg=(-.015,),wL=wl(.0,.030,.0),eL=(1.,.2,-.4),gL=(-8,0,0),fg=(10,8,8,8,6),shr=(4,6))
DWN=D2(hp=(.004,.0,-.215),hr=(17,2,-5),sp=(15,2,-4),ch=(12,2,-5),hd=(50,6,-8),jw=(2,),sd=(10,3),sg=(-.020,),wL=wl(.020,-.050,.215),gL=(-14,0,0),fg=(20,24,28,30,16),shr=(6,8))
_x=curve([(0,'idle'),(3,HIT),(10,D2(hp=(-.012,.070,-.040),hr=(-4,-4,4),sp=(-3,-3,3),ch=(-2,-3,4),hd=(0,-6,4),jw=(9,),sd=(-3,1),wL=wl(.030,.040,.050),gL=(-10,0,0),fg=(6,4,2,0,2),shr=(7,8))),
 (20,D2(hp=(-.010,.046,-.074),hr=(6,2,-1),sp=(5,2,0),ch=(4,2,0),hd=(14,4,0),jw=(5,),sd=(2,1),wL=wl(.010,.036,.0),fg=(22,24,26,26,16),gL=(4,0,0),shr=(3,6),vt=(0,0))),
 (27,D2(hp=(-.006,.042,-.092),hd=(9,2,-2),hr=(6,1,-1))),(37,KN),(42,{**KN,'hp':(0,.020,-.138),'hd':(8,2,-3),'jw':(9,),'wL':wl(-.010,-.040,.050),'gL':(-26,0,0),'fg':(-10,-10,-10,-10,-8)}),
 (49,{**KN,'hp':(0,.012,-.150),'hd':(12,3,-4),'wL':wl(-.010,-.050,.050),'gL':(-20,0,0),'fg':(4,4,6,8,4)}),(60,DWN),(64,{**DWN,'hp':(.004,.0,-.206),'hd':(46,6,-8)}),(68,DWN),(98,DWN)])
_x2=macio(_x,98,.9)
def DST_(t):
    P=_x2(t);k=sm((t-2)/6);P['tr']=A([0,.045])*k;P['fr']=A([0,.030])*k;P['rz'][0]=-1.0*sm((t-60)/76)/sm(38/76) if t>60 else 0;return P
DST=arrasta(DST_,98)
# --- invocacao: sobe da carta curvado e de cabeca baixa, ergue a cabeca, abre a garra para a frente e assenta
LOW=D2(hp=(0,.010,-.055),hr=(6,0,0),sp=(6,0,2),ch=(6,0,3),hd=(34,0,4),jw=(0,),wL=wl(-.030,.070,-.050),eL=(.9,.5,-.7),gL=(16,0,-10),fg=(56,60,62,62,40),shr=(0,2))
_s=curve([(0,LOW),(18,LOW),(34,{**LOW,'hp':(0,.010,-.048),'hd':(28,0,2)}),(46,{**LOW,**D2(hp=(0,.010,-.036),hr=(4,0,-1),sp=(4,0,0),ch=(4,0,1),hd=(16,0,0),wL=wl(-.024,.056,-.030),fg=(46,50,54,56,34))}),
 (60,D2(hp=(.004,-.010,-.012),hr=(0,0,-4),sp=(0,0,-3),ch=(-2,0,-4),hd=(-3,-2,-6),jw=(9,),wL=wl(-.012,-.034,.052),eL=(.8,.4,-.8),gL=(-22,0,0),fg=(-8,-6,-4,-2,-8),shr=(6,2),vt=(.02,.03))),
 (70,D2(hp=(.004,-.012,-.016),hr=(1,0,-4),hd=(0,-3,-6),jw=(7,),wL=wl(-.012,-.034,.046),gL=(-18,0,0),fg=(6,2,-2,-4,-4),vt=(0,0))),
 (82,D2(hp=(0,0,-.012),hr=(1,0,0),sp=(1,0,0),ch=(1,0,0),hd=(2,0,-1),jw=(2,),wL=wl(0,.002,.0),gL=(0,0,0),fg=(6,7,8,8,5),shr=(0,0),eL=BASE['eL'])),(94,'idle')])
_s2=macio(_s,94,2.2)
def SMN_(t):P=_s2(t);u=min(1,max(0,(t-1)/44));P['rz'][0]=-1.04*(1-(1-(1-u)**2.2)*sm(u*2.2)) if t<45 else 0;return P
SMN=arrasta(SMN_,94)
CL={'Idle':(IDLE,120,True),'Defense_Idle':(DEFI,60,True),'Attack':(ATK,104,False),'Damage':(DMG,36,False),'Defense':(DEF,30,False),'Destroy':(DST,98,False),'Summon':(SMN,94,False)}
ORDER=list(CL);i0=('Idle',0);BND={'Idle':(None,None),'Defense_Idle':(None,None),'Attack':(i0,i0),'Damage':(i0,i0),'Defense':(i0,('Defense_Idle',0)),'Destroy':(i0,None),'Summon':(None,i0)}
