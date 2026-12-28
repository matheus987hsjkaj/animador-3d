# ataque (criacao nossa): a ponta do cajado risca uma voluta de luz no ar; ela se junta, sai girando com duas fitas em helice e abre no alvo como uma flor de seis petalas
esc=escudo(SH,SHY)
O0,O1=(1.,.60,.12),(1.,.97,.80);L0,L1=(1.,.20,.52),(1.,.86,.94);T0,T1=(.10,.62,.82),(.80,1.,1.)   # dourado, rosa e azul, as cores que ja estao no modelo
aa=np.arctan2(yy,xx);_v=(rr*2.6-aa/(2*pi))%1;ESP=np.clip(np.exp(-((_v-.5)/.17)**2)*np.clip(rr/.10,0,1)*np.clip((1-rr)/.18,0,1)+.8*np.exp(-(rr/.13)**2),0,1)
u_=np.linspace(-1,1,64)[None];v_=np.linspace(0,1,128)[:,None]
FAIXA=np.clip(np.exp(-(u_/.16)**2)+.45*np.exp(-(u_/.42)**2),0,1)*np.clip((1-abs(u_))/.25,0,1)*np.ones((8,1))
larg=np.sin(pi*np.clip(v_,0,1)**.75)**.8*.86+1e-3;pt=np.clip((larg-abs(u_))/.16,0,1);PET=pt*(.35+.65*np.clip(1-v_*.75,0,1))+pt*.35*np.exp(-(u_/.07)**2)+.55*np.exp(-((abs(u_)-larg+.10)/.05)**2)*pt;PET*=np.clip(v_/.05,0,1)
IG=tex('fx_brilho',BRILHO,O0,O1);IV=tex('fx_halo',BRILHO,L0,L1);IE=tex('fx_voluta',ESP,L0,L1);IF=tex('fx_faixa',FAIXA,L0,L1);IH=tex('fx_faixao',FAIXA,O0,O1);IO=tex('fx_onda',ONDA,O0,O1);IW=tex('fx_ondaz',ONDA,T0,T1);IP=tex('fx_petala',np.clip(PET,0,1),L0,L1);IS=tex('fx_clarao',CLARAO,O0,O1)
MG,MV,ME,MF,MH,MO,MW,MP,MS=mat('fx_brilho',IG,st=1.5),mat('fx_halo',IV,st=1.3),mat('fx_voluta',IE,st=1.9),mat('fx_faixa',IF,st=1.9),mat('fx_faixao',IH,st=1.8),mat('fx_onda',IO,st=1.3),mat('fx_ondaz',IW,st=1.3),mat('fx_petala',IP,st=1.5),mat('fx_clarao',IS,st=1.8)
MA=mat('fx_floco',None,(1.,.34,.62),2.1);MD=mat('fx_floco2',None,(1.,.78,.30),2.2);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(8);ALVO=A([0,-2.30,.42]);CHN=ALVO*[1,1,0];VOO=10.;NT=R1A-R0A;NH=9;NG=20;NP_=6
def ponta(f):q=solve(CL['Attack'][0](f),f,84);return q[1]['Staff']+q[0]['Staff'].apply(CAB-H['Staff'])+A([0,-.012,0])
RIS=[ponta(f) for f in range(R0A,R1A+1)];CV=np.mean(RIS[-12:],0);SAI=ponta(FIRE)+A([0,-.07,0]);print('voluta',CV.round(3),'raio',round(float(np.ptp(A(RIS)[:,0])/2),3),'sai de',SAI.round(3))
CAM=lambda k:SAI+(ALVO-SAI)*k+A([0,0,.07*sin(pi*k)])
def tira(pts,w):   # fita de um trecho, com duas laminas cruzadas; devolve centro e malha
    P=A(pts);c=P.mean(0);v=[];f=[];uv=[]
    for modo in(0,1):
        k=len(v)
        for i,p in enumerate(P):
            t=nz(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);n_=cruz3(t,[0,1.,0]);n_=nz(n_) if np.linalg.norm(n_)>.2 else A([1.,0,0]);n_=n_ if modo==0 else nz(cruz3(t,n_));v+=[p-c-n_*w,p-c+n_*w];uv+=[(0,.5),(1,.5)]
        f+=[(k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(len(P)-1)]
    return c,(v,f,uv)
spl=PC(np.arange(len(RIS)),A(RIS))
for i in range(NT):c,g_=tira([spl(np.clip(i+q,0,NT)) for q in(-.05,.35,.7,1.05)],.026);add(f'fx_risco{i:02d}',g_,MF,c)
def helice(k,j):a=k*2*pi*1.6+pi*j;r=.05+.09*k;return CAM(k)+A([cos(a)*r,0,sin(a)*r])
for j,(nm_,m_) in enumerate((('fx_fitar',MF),('fx_fitao',MH))):
    for i in range(NH):c,g_=tira([helice((i+q)/NH*.97,j) for q in(-.03,.25,.5,.75,1.03)],.044);add(f'{nm_}{i}',g_,m_,c)
def disco(r):   # voluta com um pouco de fundo: duas laminas inclinadas, para nao sumir de lado
    V_=[];F_=[];U_=[]
    for g in(0,62,-62):
        v,f,uv=quads(r*(1 if g==0 else .72),[(X_,Z_)]);k=len(V_);q=R.from_rotvec([0,0,np.radians(g)]);V_+=[q.apply(p) for p in v];F_+=[tuple(j+k for j in x) for x in f];U_+=uv
    return V_,F_,U_
add('fx_voluta0',disco(.24),ME,SAI);add('fx_voluta1',quads(.5,[(X_,Y_)]),ME,CHN);add('fx_voluta2',disco(.34),ME,ALVO)
add('fx_carga',quads(.13,P3),MG);add('fx_brilho0',quads(.20,P3),MG,SAI);add('fx_brilho1',quads(.34,P3),MG,ALVO);add('fx_halo0',quads(.30,P3),MV,SAI);add('fx_halo1',quads(.46,P3),MV,ALVO)
add('fx_clarao0',quads(.32,P3),MS,SAI);add('fx_clarao1',quads(.46,P3),MS,ALVO)
add('fx_onda0',quads(.5,[(X_,Z_)]),MO,SAI);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CHN);add('fx_ondaz0',quads(.5,[(X_,Y_)]),MW,CHN)
def petala(h=.56,w=.15,n=7):   # petala que nasce no chao e se curva para fora (+x)
    v=[];f=[];uv=[]
    for i in range(n+1):
        k=i/n;p=A([.20*k**2.2,0,h*(k-.18*k**3)]);v+=[p-A([0,w,0]),p+A([0,w,0])];uv+=[(0,k),(1,k)]
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],uv
for i in range(NP_):add(f'fx_petala{i}',petala(),MP,CHN)
FL=([[.013,0,0],[-.013,0,0],[0,.004,0],[0,-.004,0],[0,0,.020],[0,0,-.012]],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],None)
for i in range(NG):add(('fx_floco%02d' if i%3 else 'fx_glint%02d')%i,FL,MA if i%3 else MD)
FN=[('fx_floco%02d' if i%3 else 'fx_glint%02d')%i for i in range(NG)]
H0=monta_fx((('FX_Risco','fx_risco',MF),('FX_FitaRosa','fx_fitar',MF),('FX_FitaOuro','fx_fitao',MH),('FX_Voluta','fx_voluta',ME),('FX_Carga','fx_carga',MG),('FX_Brilho','fx_brilho',MG),('FX_Halo','fx_halo',MV),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda0',MO),('FX_Onda2','fx_onda1',MO),('FX_OndaZ','fx_ondaz',MW),('FX_Petala','fx_petala',MP),('FX_Floco','fx_floco',MA),('FX_Glint','fx_glint',MD)),esc,SHY)
dirs=rng.normal(size=(NG,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.2;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,NG);FF=rng.uniform(0,6.28,NG)
gira=lambda f,i:R.from_rotvec([f*.30+FF[i],0,0])*R.from_rotvec([0,0,f*.22+FF[i]*2])
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        c=X['Staff']+Q['Staff'].apply(CAB-H['Staff']);t=f-FIRE
        if R0A<=f<FIRE:   # brilho na ponta que desenha
            k=min((f-R0A+1)/5,1);r['fx_carga']=(c+A([0,-.02,0]),R.from_rotvec([0,f*.3,0]),t3((.55+.55*(f-R0A)/(FIRE-R0A))*k*(1+.10*sin(f*2.2))))
        for i in range(NT):   # o risco fica no ar, gira de leve e corre para a ponta do cajado antes do golpe
            q=f-R0A-i
            if q>=1 and f<=FIRE:
                k=sm((f-29+i*.06)/(FIRE-28.4));p=H0[f'fx_risco{i:02d}'];G=R.from_rotvec([0,-1.5*k,0]);r[f'fx_risco{i:02d}']=(CV+G.apply(p-CV)*(1-k)+(SAI-CV)*k*k,G,t3((1.25 if q==1 else 1.)*(1-.9*k)))
        for i in range(8):   # flocos que se soltam do risco
            u=(f-R0A-2-i*2.0)/11.
            if 0<u<1 and f<FIRE:p=RIS[min(2+i*2,NT)];r[FN[i]]=(p+A([.05*cos(FF[i])*u,-.03*u,-.10*u*u+.03*u]),gira(f,i),t3(.8*min(1,u*5,(1-u)*4)))
        if t>=0:
            h=t/VOO
            if h<1:e=.60+.75*h**.7;r['fx_voluta0']=(CAM(h),R.from_rotvec([0,-t*.62,0]),t3(e));r['fx_halo0']=(CAM(h)+A([0,.05,0]),I,t3(.75*e));r['fx_brilho0']=(CAM(h),I,t3(.62*e))
            for i in range(NH):
                q=t-(i+.6)/NH*VOO
                if 0<q<10:
                    for nm in('fx_fitar','fx_fitao'):r[f'{nm}{i}']=(H0[f'{nm}{i}'],I,(lambda e:(max(e,.0001),max(min(q*1.3,1)*(1. if q<9 else .0001),.0001),max(e,.0001)))(min(q*1.3,1)*(1-q/10)**.7))
            if t<=6:r['fx_clarao0']=(SAI,R.from_rotvec([0,.18*t,0]),t3([1.,1.3,1.05,.75,.48,.26,.1][t]))
            for nm,p,t0,g,d,pl in(('fx_onda0',SAI,0,.72,9,0),('fx_onda1',CHN+A([0,0,.012]),10,1.7,15,1),('fx_ondaz0',CHN+A([0,0,.020]),14,1.25,16,1)):
                u=(t-t0)/d
                if 0<=u<1:s_=g*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(p,I,(s_,s_,1) if pl else (s_,1,s_))
            q=t-VOO
            if 0<=q<=9:r['fx_clarao1']=(ALVO,R.from_rotvec([0,.16*q,0]),t3([1.1,1.55,1.4,1.1,.8,.55,.36,.2,.1,.04][int(q)]));r['fx_brilho1']=(ALVO,I,t3([1.,1.3,1.2,1.,.8,.6,.42,.26,.13,.05][int(q)]));r['fx_halo1']=(ALVO,I,t3([.7,1.,1.1,1.,.85,.68,.5,.33,.18,.07][int(q)]))
            if 0<=q<8:u=q/8;r['fx_voluta2']=(ALVO,R.from_rotvec([0,-(6.2+q*.45),0]),t3((.95+.75*u)*(1-u**2.5)))
            if 1<=q<24:u=(q-1)/23;r['fx_voluta1']=(CHN+A([0,0,.030]),R.from_rotvec([0,0,-q*.13]),(lambda e:(e,e,1))(max(1.45*(1-(1-min(u*2.2,1))**2)*min(1,(1-u)/.35),.001)))
            for i in range(NP_):   # a flor: petalas sobem fechadas, abrem e murcham
                w=(q-1-(i%3)*.8)/22.
                if 0<w<1:cr=1-(1-min(w/.28,1))**2;ab=sm((w-.10)/.45);e=cr*min(1,(1-w)/.30)**.8;a=i*2*pi/NP_+.35+.5*ab;r[f'fx_petala{i}']=(CHN+A([cos(a),sin(a),0])*.05*ab+A([0,0,.004]),R.from_rotvec([0,0,a])*R.from_rotvec([0,np.radians(-14+62*ab),0]),t3(e*1.12))
            if q>=0:
                for i in range(NG):   # flocos sobem em roda e caem
                    w=(q-i*.30)/17.
                    if 0<w<1:a=i*2.4+w*2.6;d=.06+.46*(1-(1-w)**2);r[FN[i]]=(CHN+A([d*cos(a),d*sin(a),.30+(.75+.35*(i%4)/3)*w*(1.25-w)*1.6-.22*w*w]),gira(f,i),t3(1.35*min(1,w*6,(1-w)*3)))
    if clip in('Damage','Destroy'):
        c=A([.02,-.15,.56])
        for i in range(12):
            q=(f-1)/FPS;life=.22+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.85;r[FN[i]]=(c+w*q*(1-q*.6)+A([0,0,-1.1])*q*q,gira(f*1.6,i),t3(.95*(1-q/life)))
    return r
FXC={}
def fx(clip,f,Q,X):
    """efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario"""
    if clip not in FXC:
        N=CL[clip][1];L=[]
        for g in range(N+1):q=solve(CL[clip][0](g),g,N);L.append(fx_cru(clip,g,q[0],q[1]))
        for b in L[0]:
            if b=='fx_shield':continue
            vis=[g for g in range(N+1) if max(L[g][b][2])>.0002]
            for g in range(N+1):
                if vis and max(L[g][b][2])<=.0002:v=L[min(vis,key=lambda k:abs(k-g))][b];L[g][b]=(v[0],v[1],L[g][b][2])
        FXC[clip]=L
    return FXC[clip][f]
