# ataque (criacao nossa, tirada do efeito dele no anime, copiar carta): a palma do olho acende, uma carta de luz sai do rival e entra no espelho; o espelho gira, carrega e devolve a copia num feixe rosa com raios pretos, que estoura de leve no alvo em cacos de vidro
esc=escudo(SH,SHY)
C0,C1=(.08,.62,.95),(.85,1.,1.);L0,L1=(.90,.10,.55),(1.,.86,.93);K0,K1=(.010,.002,.014),(.055,.010,.060);O0,O1=(.95,.30,.12),(1.,.82,.42)
an_=np.arctan2(yy,xx);ESP=np.clip(.5+.5*np.cos(3*an_-rr*13.),0,1)**2.2*np.exp(-(rr/.62)**2)*np.clip((1-rr)/.18,0,1)+np.exp(-(rr/.20)**2)
def carta(nm,c0,c1,h=128,w=88):   # carta de luz: moldura, janela e uma espiral no meio
    Y,X=np.mgrid[0:h,0:w];x_=(X/(w-1)*2-1)*.69;y_=Y/(h-1)*2-1;q=lambda a,b,r:np.hypot(np.maximum(abs(x_)-a+r,0),np.maximum(abs(y_)-b+r,0))+np.minimum(np.maximum(abs(x_)-a,abs(y_)-b)+r,0)-r
    d=q(.62,.93,.07);j=np.hypot(np.maximum(abs(x_)-.42,0),np.maximum(abs(y_-.16)-.42,0))+np.minimum(np.maximum(abs(x_)-.42,abs(y_-.16)-.42),0);r_=np.hypot(x_,y_-.16);a_=np.arctan2(y_-.16,x_)
    a=np.exp(-(d/.030)**2)+.30*np.exp(-np.maximum(d,0)/.05)*(d>0)+.34*(d<0)+.75*np.exp(-(j/.022)**2)+(j<0)*np.clip(.5+.5*np.cos(2*a_-r_*17),0,1)**2*.7+.5*np.exp(-((y_+.60)/.10)**2)*(abs(x_)<.42);return tex(nm,a,c0,c1)
def aro(n=17):   # copia da moldura do espelho: aro oval com linguas de fogo
    r_=rr;fogo=.10*np.maximum(np.sin(an_*n/2+1.1*np.sin(an_*3)),0)**1.5;p=np.exp(-((r_-.66)/.055)**2)+np.clip((.74+fogo*1.6-r_)/.05,0,1)*(r_>.66)*.75+.18*np.exp(-((r_-.55)/.13)**2);a=np.clip(p,0,1)*np.clip((1-rr)/.08,0,1)
    t=np.clip((r_-.60)/.26,0,1)[...,None];q=np.ones((128,128,4));q[...,:3]=A([.50,.06,.62])*(1-t)+A([1.,.62,.45])*t;q[...,:3]+=(1-q[...,:3])*(np.exp(-((r_-.67)/.03)**2)*.7)[...,None];q[...,3]=a;return img('fx_aro',q)
u_=np.linspace(-1,1,64)[None];FX_=np.clip(np.exp(-(u_/.20)**2)+.5*np.exp(-(u_/.50)**2),0,1)*np.clip((1-abs(u_))/.22,0,1)*np.ones((8,1));FT_=np.clip(np.exp(-(u_/.16)**2)+.45*np.exp(-(u_/.42)**2),0,1)*np.clip((1-abs(u_))/.25,0,1)*np.ones((8,1))
IC,IR_=carta('fx_carta',C0,C1),carta('fx_copia',L0,L1);IA=aro();IG=tex('fx_brilho',BRILHO,L0,L1);IV=tex('fx_vidro',np.clip(ESP,0,1),L0,L1);IVC=tex('fx_vidroc',np.clip(ESP,0,1),C0,C1);IO=tex('fx_onda',ONDA,L0,L1);IS=tex('fx_clarao',CLARAO,L0,(1.,.95,.98));IB=tex('fx_feixe',FX_,L0,L1);IF=tex('fx_fita',FT_,C0,C1);IE=tex('fx_olho',BRILHO,(.95,.05,.05),(1.,.75,.6))
def fumaca():   # nuvem macia: bolotas sobrepostas, roxo escuro com borda rosada
    r_=np.random.default_rng(5);a=np.zeros_like(xx);l=np.zeros_like(xx)
    for i in range(16):
        t=r_.uniform(0,6.28);d=r_.uniform(0,.52);c=r_.uniform(.20,.36);q=np.hypot(xx-d*cos(t),yy-d*sin(t))/c;k=np.clip(1-q,0,1)**.8;a=1-(1-a)*(1-.75*k);l=np.maximum(l,np.clip(1-np.hypot(xx-d*cos(t)+.06,yy-d*sin(t)-.10)/c,0,1))
    p=np.ones((128,128,4));p[...,:3]=A([.050,.008,.075])+(A([.42,.10,.40])-A([.050,.008,.075]))*(l**1.3)[...,None];p[...,3]=np.clip(a*1.15,0,.92)*np.clip((1-rr)/.2,0,1);return img('fx_fumo',p)
IU=fumaca()
MC,MCO,MA_,MG,MV,MVC,MO,MS,MB,MF,ME_,MU=mat('fx_carta',IC,st=1.7),mat('fx_copia',IR_,st=1.8),mat('fx_aro',IA,st=1.5),mat('fx_brilho',IG,st=1.5),mat('fx_vidro',IV,st=2.),mat('fx_vidroc',IVC,st=1.8),mat('fx_onda',IO,st=1.4),mat('fx_clarao',IS,st=1.8),mat('fx_feixe',IB,st=1.9),mat('fx_fita',IF,st=1.7),mat('fx_olho',IE,st=1.8),mat('fx_fumo',IU,st=1.)
MN=mat('fx_miolo',None,(1.,.80,.92),2.4);MK=mat('fx_caco',None,(.016,.003,.020),1.);MD=mat('fx_vidrinho',None,(.72,.90,1.),1.8)
rng=np.random.default_rng(11);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
ALVO=A([0,-2.30,.45]);CHN=ALVO*[1,1,0];VOO=6;NF=9;NAR=4;NK=6;NU=6;NG=22;NV_=nz(A([0,-1.,0]))
def vidro(Q,X,d=.010):return X['Mirror']+Q['Mirror'].apply(VID+A([0,-d,0])-H['Mirror'])
def no(f):q=quadro_('Attack',f);return q
def quadro_(nm,f):Q,X,S=solve(CL[nm][0](f),f,CL[nm][1]);return Q,X
_q=quadro_('Attack',FIRE);SAI=vidro(*_q,.02);print('sai do vidro em',SAI.round(3))
_q=quadro_('Attack',21);ENT=vidro(*_q,.02);CIA=A([.02,-1.55,.62])   # onde a carta copiada aparece
CAM=lambda k:CIA+(ENT-CIA)*k+A([0,0,.10*sin(pi*k)])
def tira(pts,w):
    P=A(pts);c=P.mean(0);v=[];f=[];uv=[]
    for modo in(0,1):
        k=len(v)
        for i,p in enumerate(P):
            t=nz(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);n_=cruz3(t,[0,1.,0]);n_=nz(n_) if np.linalg.norm(n_)>.2 else A([1.,0,0]);n_=n_ if modo==0 else nz(cruz3(t,n_));v+=[p-c-n_*w,p-c+n_*w];uv+=[(0,.5),(1,.5)]
        f+=[(k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(len(P)-1)]
    return c,(v,f,uv)
def helice(k,j):a=k*2*pi*1.4+pi*j;r=.09*(1-k)+.02;return CAM(k)+A([cos(a)*r,0,sin(a)*r])
for j in(0,1):
    for i in range(NF):c,g_=tira([helice((i+q)/NF*.98,j) for q in(-.03,.25,.5,.75,1.03)],.030);add(f'fx_fita{j}{i}',g_,MF,c)
def feixe(w,n=3):   # tres laminas cruzadas, 1 de comprimento, saindo para -y
    v=[];f=[];uv=[]
    for i in range(n):
        a=pi*i/n;d=A([cos(a),0,sin(a)])*w;k=len(v);v+=[-d,d,d+A([0,-1.,0]),-d+A([0,-1.,0])];f.append((k,k+1,k+2,k+3));uv+=[(0,.2),(1,.2),(1,.8),(0,.8)]
    return v,f,uv
def miolo(r,n=8):
    v=[[r*cos(2*pi*i/n),-y,r*sin(2*pi*i/n)] for y in(0,1.) for i in range(n)];return v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],None
def arco(i):   # raio preto em zigue-zague ao lado do feixe
    r_=np.random.default_rng(60+i);p=[A([r_.uniform(-.012,.012)+(-1)**k*.022,-.075*k,.06+.045*sin(pi*k/5)+r_.uniform(-.01,.01)]) for k in range(6)];v=[];f_=[]
    for m_ in(0,1):
        k=len(v)
        for j,q in enumerate(p):w=.0095*(1-abs(j-2)/3.6);d=A([w,0,0]) if m_ else A([0,0,w]);v+=[q-d,q+d]
        f_+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(5)]
    return v,f_,None
QC=lambda w,h:([[-w,0,-h],[w,0,-h],[w,0,h],[-w,0,h]],[(0,1,2,3)],UVQ)
add('fx_carta',QC(.145,.21),MC,CIA);add('fx_copia0',QC(.16,.232),MCO,SAI);add('fx_copia1',QC(.16,.232),MCO,ALVO)
add('fx_vidro_',QC(.088,.108),MV,SAI);add('fx_vidroc',QC(.088,.108),MVC,ENT);add('fx_olho',quads(.10,P3),ME_,H['Hand.L'])
add('fx_brilho0',quads(.26,P3),MG,SAI);add('fx_brilho1',quads(.42,P3),MG,ALVO);add('fx_clarao0',quads(.30,P3),MS,SAI);add('fx_clarao1',quads(.40,P3),MS,ALVO)
add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CHN);add('fx_onda2',quads(.5,[(X_,Z_)]),MO,ALVO);add('fx_feixe0',feixe(.120),MB,SAI);add('fx_miolo0',miolo(.019),MN,SAI)
for i in range(NAR):add(f'fx_aro{i}',QC(.20,.25),MA_,SAI)
for i in range(NU):add(f'fx_fumo{i}',quads(.21,[(X_,Z_),(Y_,Z_)]),MU,ALVO)
for i in range(NK):add(f'fx_caco_raio{i}',arco(i),MK,SAI)
FN=[('fx_estilha%02d' if i%3 else 'fx_caco%02d')%i for i in range(NG)]
for i in range(NG):   # cacos finos de espelho, triangulos tortos
    r_=np.random.default_rng(80+i);t=r_.uniform(.8,1.25,3);v=[[.016*t[0],0,-.012],[-.015*t[1],0,-.008],[.003,0,.026*t[2]],[0,.004,0],[0,-.004,0]];add(FN[i],(v,[(0,2,3),(2,1,3),(1,0,3),(2,0,4),(1,2,4),(0,1,4)],None),MD if i%3 else MK)
H0=monta_fx((('FX_Fita','fx_fita',MF),('FX_Carta','fx_carta',MC),('FX_Copia','fx_copia',MCO),('FX_Vidro','fx_vidro_',MV),('FX_VidroC','fx_vidroc',MVC),('FX_Olho','fx_olho',ME_),('FX_Brilho','fx_brilho',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Feixe','fx_feixe',MB),('FX_Miolo','fx_miolo',MN),('FX_Aro','fx_aro',MA_),('FX_Fumo','fx_fumo',MU),('FX_Caco','fx_caco',MK),('FX_Estilha','fx_estilha',MD)),esc,SHY)
for q in('FX_Miolo',):bpy.data.objects[q].data.polygons.foreach_set('use_smooth',[True]*len(bpy.data.objects[q].data.polygons))
dirs=rng.normal(size=(NG,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.2;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,NG);FF=rng.uniform(0,6.28,NG);dz=rng.normal(size=(NG,3));dz/=np.linalg.norm(dz,axis=1)[:,None]
gira=lambda f,i:R.from_rotvec([f*.30+FF[i],0,0])*R.from_rotvec([0,0,f*.22+FF[i]*2])
OLHO=A([.174,-.232,.474])
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        t=f-FIRE;V_=vidro(Q,X,.012);Qm=Q['Mirror']
        e=jan(f,5,9,24,30)
        if e>0:r['fx_olho']=(X['Hand.L']+Q['Hand.L'].apply(OLHO-H['Hand.L']),I,t3(e*(1+.12*sin(f*1.7))))
        # copia: a carta de luz abre diante do rival, vem girando com duas fitas atras e some dentro do vidro
        k=sm((f-13)/9.);e=sm((f-8)/4.)*(1-.80*sm((f-16)/6.))
        if 8<f<=22:p=CAM(k);p=p+(V_-p)*sm((f-19)/3.);r['fx_carta']=(p,R.from_rotvec([0,0,2*pi*k])*R.from_rotvec([0,.25*sin(f*.5),0]),t3(e*(1 if f<22 else .5)))
        for j in(0,1):
            for i in range(NF):
                q=(f-13)-(i+.4)/NF*9
                if 0<q<6:e_=max(min(q*1.2,1)*(1-q/6)**.5,.0001);r[f'fx_fita{j}{i}']=(H0[f'fx_fita{j}{i}'],I,(e_,max(min(q*1.4,1) if q<5 else .0001,.0001),e_))
        # o vidro gira: azul enquanto copia, rosa quando carrega
        e=jan(f,15,20,25,30)
        if e>0:r['fx_vidroc']=(V_,Qm*R.from_rotvec([0,f*.30,0]) if False else Qm,(e,1,e*(1+.05*sin(f*2))))
        e=sm((f-24)/6.)*(1-sm((f-FIRE-18)/6.))
        if e>0:r['fx_vidro_']=(vidro(Q,X,.015),Qm,(e*(1+.06*sin(f*2.1)),1,e*(1+.06*sin(f*1.9+1))))
        e=sm((f-25)/9.)*(1-sm((f-FIRE-16)/7.))
        if e>0:r['fx_brilho0']=(vidro(Q,X,.03),I,t3(.75*e*(1+.10*sin(f*2.3))))
        for i in range(NG):   # cacos de luz sao puxados para o vidro na carga
            w=(f-23-(i%6)*.9)/8.
            if 0<w<1 and i%2:c=vidro(Q,X,.03);p=c+(dirs[i]*.34)*(1-w)**1.4;r[FN[i]]=(p,gira(f,i),t3(.8*min(1,w*4)*(1-w)**.4))
        # devolve: feixe rosa, aros iguais a moldura do espelho e a copia da carta na frente
        if 0<=t<=22:
            d=ALVO-V_;L=float(np.linalg.norm(d));qd=swing([0,-1.,0],d);ini=sm((t-15)/7.);fim=min((t+1)/VOO,1);a=V_+d*ini;e=min(1,.55+t*.25)*(1-.35*sm((t-14)/8.))*(1+.09*sin(t*2.7))
            if fim-ini>.02:r['fx_feixe0']=(a,qd,(e,L*(fim-ini),e));r['fx_miolo0']=(a,qd,(e*.95,L*(fim-ini)*.985,e*.95))
            for i in range(NAR):
                w=(t-1.2-i*3.6)/7.
                if 0<w<1:s_=(.45+.75*w)*min(1,w*6)*min(1,(1-w)*5);r[f'fx_aro{i}']=(V_+d*w,qd*R.from_rotvec([0,.6*i+w*1.2,0]),(s_,1,s_))
            for i in range(NK):
                g=(f+i)//2;w=(f*3+i*5)%4
                if w<2 and t<17:r[f'fx_caco_raio{i}']=(V_+d*(.05+((g*7+i*11)%17)/17.*.78)*min(1,fim),qd*R.from_rotvec([0,(g*2.4+i*1.05)%6.28,0]),t3((.9,1.15)[w]))
        if 0<=t<=VOO:p=SAI+(ALVO-SAI)*min((t+.6)/VOO,1);r['fx_copia0']=(p,R.from_rotvec([0,0,-t*.5]),t3(min(1,.45+t*.2)))
        if VOO<=t<VOO+11:u=(t-VOO)/11.;s_=(1.+.55*(1-(1-u)**2))*(1-u**2.5);r['fx_copia1']=(ALVO+A([0,.03,0]),R.from_rotvec([0,.12*u,0]),(s_,1,s_))
        if 0<=t<=5:r['fx_clarao0']=(vidro(Q,X,.04),R.from_rotvec([0,.18*t,0]),t3([1.,1.15,.85,.5,.25,.1][t]))
        q=t-VOO
        if 0<=q<=7:r['fx_clarao1']=(ALVO,R.from_rotvec([0,.16*q,0]),t3([1.1,1.4,1.15,.8,.5,.28,.12,.04][q]))
        if 0<=q<=20:r['fx_brilho1']=(ALVO,I,t3((.8+.4*sm(q/3.))*(1-sm((q-10)/10.))*(1+.07*sin(q*2.2))))
        for nm,p,t0,g,d_,pl in(('fx_onda1',CHN+A([0,0,.012]),1,1.25,13,1),('fx_onda2',ALVO,0,.95,10,0)):
            u=(q-t0)/d_
            if 0<=u<1:s_=g*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(p,I,(s_,s_,1) if pl else (s_,1,s_))
        for i in range(NU):
            w=(q-2-(i%3)*1.6)/19.
            if 0<w<1:a=i*2*pi/NU+.3;k=1-(1-w)**2.4;r[f'fx_fumo{i}']=(ALVO+A([cos(a)*.25*k,sin(a)*.20*k,(-.12+.12*(i%3))*k+.22*w]),R.from_rotvec([0,0,a*.4])*R.from_rotvec([0,a+w*.7,0]),t3((1.2-.18*(i%3))*min(1,w*7)*(.55+.55*k)*min(1,(1-w)/.55)))
        if q>=0:
            for i in range(NG):
                w=(q-.3-(i%3)*2.)/(14.+5*(i%4)/3);z=(q-(i%3)*2.)/FPS
                if 0<w<1:v=dz[i]*[1,1,.7]*spd[i]*1.15+A([0,0,.80]);p=ALVO+v*z*(1-z*.5)+A([0,0,-1.6])*z*z;p[2]=max(p[2],.012);r[FN[i]]=(p,gira(f*1.5,i),t3(1.55*min(1,(1-w)*2.2)))
    if clip in('Damage','Destroy'):   # lascas de luz do espelho no golpe
        c=A([-.02,-.20,.56])
        for i in range(12):
            q=(f-1)/FPS;life=.22+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.85;r[FN[i]]=(c+w*q*(1-q*.6)+A([0,0,-1.1])*q*q,gira(f*1.6,i),t3(.95*(1-q/life)))
    return r
FXC={}
def fx(clip,f,Q,X):
    """efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario"""
    if clip not in FXC:
        N=CL[clip][1];L=[]
        for g in range(N+1):q=quadro_(clip,g);L.append(fx_cru(clip,g,*q))
        for b in L[0]:
            if b=='fx_shield':continue
            vis=[g for g in range(N+1) if max(L[g][b][2])>.0002]
            for g in range(N+1):
                if vis and max(L[g][b][2])<=.0002:v=L[min(vis,key=lambda k:abs(k-g))][b];L[g][b]=(v[0],v[1],L[g][b][2])
        FXC[clip]=L
    return FXC[clip][f]
