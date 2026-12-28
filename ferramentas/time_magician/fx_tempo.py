# ataque: graos de luz giram para dentro do cajado, a esfera sai no pouso, deixa duas fitas em espiral e estoura no alvo em aneis e um redemoinho de graos
esc=escudo(SH,SHY)
O0,O1=(.95,.48,.05),(1.,.95,.70);R0_,R1_=(.42,.10,.95),(.90,.80,1.)   # dourado e violeta, as cores do modelo
IG=tex('fx_brilho',BRILHO,O0,O1);IV=tex('fx_halo',BRILHO,R0_,R1_);IS=tex('fx_clarao',CLARAO,O0,O1);IO=tex('fx_onda',ONDA,O0,O1);IW=tex('fx_ondav',ONDA,R0_,R1_)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None];FT=(np.exp(-(u_/.30)**2)+.4*np.exp(-(u_/.7)**2))*np.clip((1-abs(u_))/.2,0,1)*(.82+.18*np.sin(v_*2*pi))
ID=tex('fx_fita',FT,O0,O1);IE=tex('fx_fitav',FT,R0_,R1_)
MG,MV,MC,MO,MW,MD,ME=mat('fx_brilho',IG,st=1.5),mat('fx_halo',IV,st=1.3),mat('fx_clarao',IS,st=1.6),mat('fx_onda',IO,st=1.3),mat('fx_ondav',IW,st=1.4),mat('fx_fita',ID,st=1.5),mat('fx_fitav',IE,st=1.6)
MA=mat('fx_grao',None,(1.,.70,.18),2.2);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(12);ALVO=A([0,-2.30,.42]);CH=ALVO*[1,1,0];TOPOL=TOPO+D0*.02;VOO=10.;NF=9;NG=18
def cab(Q,X):return X['Staff']+Q['Staff'].apply(TOPOL-H['Staff'])
FQ,FX,_=solve(CL['Attack'][0](FIRE));SAI=cab(FQ,FX)+A([0,-.10,0]);print('esfera sai de',SAI.round(3))
CAM=lambda k:SAI+(ALVO-SAI)*k+A([0,0,.10*sin(pi*k)])
def hel(k,fase):raio=.030+.075*max(sin(pi*min(k*1.05,1)),0)**.8;a=fase+k*4.2*pi;return CAM(k)+A([raio*cos(a),0,raio*sin(a)])
def fita(i,fase,n=6):
    v=[];uv=[];f=[];P0=hel(i/NF,fase)
    for j in range(n+1):
        k=(i+j/n)/NF;p=hel(k,fase);c=CAM(k);d=nz(hel(min(k+.01,1.02),fase)-hel(k-.01,fase));w=nz(cruz3(d,nz(p-c)))*(.030-.010*k);v+=[p-w-P0,p+w-P0];uv+=[(0,j/n),(1,j/n)]
    for j in range(n):f.append((2*j,2*j+1,2*j+3,2*j+2))
    return (v,f,uv),P0
for i in range(NF):
    for nm,m,fs in(('fx_fitaA',MD,0.),('fx_fitaB',ME,pi)):g,h=fita(i,fs);add(f'{nm}{i}',g,m,h)
def aro(r,w,n=28):   # argola lisa, vista dos dois lados
    v=[];f=[];uv=[]
    for i in range(n+1):a=2*pi*i/n;c=A([cos(a),0,sin(a)]);v+=[c*(r-w),c*(r+w)];uv+=[(0,4*i/n),(1,4*i/n)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
add('fx_argolaA0',aro(.13,.016),MD);add('fx_argolaB0',aro(.105,.014),ME);add('fx_argolaA1',aro(.34,.026),MD,ALVO);add('fx_argolaB1',aro(.28,.024),ME,ALVO)
add('fx_carga',quads(.16,P3),MG);add('fx_esfera',quads(.20,P3),MG,SAI);add('fx_halo',quads(.30,P3),MV,SAI);add('fx_clarao0',quads(.32,P3),MC,SAI);add('fx_clarao1',quads(.42,P3),MC,ALVO)
add('fx_onda0',quads(.5,[(X_,Z_)]),MO,SAI);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CH);add('fx_ondav0',quads(.5,[(X_,Z_)]),MW,SAI);add('fx_ondav1',quads(.5,[(X_,Y_)]),MW,CH)
GR=([[.007,0,0],[-.0035,.006,0],[-.0035,-.006,0],[0,0,.012],[0,0,-.012]],[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)],None)
for i in range(NG):add(f'fx_grao{i:02d}',GR,MA)
H0=monta_fx((('FX_Fita','fx_fitaA',MD),('FX_FitaV','fx_fitaB',ME),('FX_Argola','fx_argolaA',MD),('FX_ArgolaV','fx_argolaB',ME),('FX_Carga','fx_carga',MG),('FX_Esfera','fx_esfera',MG),('FX_Halo','fx_halo',MV),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda0',MO),('FX_Onda2','fx_onda1',MO),('FX_OndaV','fx_ondav',MW),('FX_Grao','fx_grao',MA)),esc,SHY)
dirs=rng.normal(size=(NG,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.2;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,NG)
rx=lambda x,y,z:R.from_rotvec([x,0,0])*R.from_rotvec([0,y,0])*R.from_rotvec([0,0,z])
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        c=cab(Q,X)
        if 10<=f<FIRE:   # carga na cabeca do cajado
            k=(f-9)/(FIRE-10);r['fx_carga']=(c,R.from_rotvec([0,0,f*.3]),t3((.35+.95*k)*(1+.10*sin(f*2.2))))
            g=min(1,(f-9)/6);r['fx_argolaA0']=(c,rx(f*.22,.5,f*.10),t3(g*(1.25-.45*k)));r['fx_argolaB0']=(c,rx(.9,-f*.26,f*.13),t3(g*(1.30-.45*k)))
            for i in range(NG):
                u=(f-10)/9.-i/NG*1.55
                if 0<u<1:a=i*2.4+u*5.5;d=.34*(1-u)**1.2+.02;r[f'fx_grao{i:02d}']=(c+A([d*cos(a),d*sin(a)*.6,d*sin(a+.8)*.8]),rx(f*.5,i,0),t3(1.5*min(1,u*5,(1-u)*5)))
        t=f-FIRE
        if t>=0:
            h=min(t/VOO,1)
            if t<VOO:e=.75+.45*h+.08*sin(f*2.4);r['fx_esfera']=(CAM(h),R.from_rotvec([0,0,f*.5]),t3(e));r['fx_halo']=(CAM(h),R.from_rotvec([0,0,-f*.4]),t3(e*(1 if t else .6)))
            for i in range(NF):
                a=h*NF-i;fim=16+i*1.3
                if a>0 and t<fim+7:e=min(1,a)*(1 if t<fim else max(1-(t-fim)/7,.0001));r[f'fx_fitaA{i}']=(H0[f'fx_fitaA{i}'],I,t3(e));r[f'fx_fitaB{i}']=(H0[f'fx_fitaB{i}'],I,t3(e))
            if t<=6:r['fx_clarao0']=(SAI,R.from_rotvec([0,.25*t,0]),t3([1.1,1.35,1.1,.8,.5,.28,.1][t]))
            for nm,p,t0,g,d,pl in(('fx_onda0',SAI,0,.75,9,0),('fx_ondav0',SAI+A([0,-.18,0]),2,.60,9,0),('fx_onda1',CH+A([0,0,.012]),10,1.7,15,1),('fx_ondav1',CH+A([0,0,.018]),14,1.35,15,1)):
                u=(t-t0)/d
                if 0<=u<1:s_=g*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(p,I,(s_,s_,1) if pl else (s_,1,s_))
            q=t-VOO
            if 0<=q<=9:r['fx_clarao1']=(ALVO,R.from_rotvec([0,.25*q,0]),t3([1.2,1.65,1.5,1.2,.95,.7,.48,.3,.16,.06][int(q)]))
            if 0<=q<=20:
                k=q/20;e=(1-(1-min(k*2.2,1))**2)*(1 if q<13 else max((20-q)/7,.0001))+.02;r['fx_argolaA1']=(ALVO,rx(q*.20,.4,q*.12),t3(e));r['fx_argolaB1']=(ALVO,rx(1.1,-q*.24,q*.15),t3(e))
                for i in range(NG):   # redemoinho no alvo
                    w=(q-1-i*.35)/13.
                    if 0<w<1:a=i*2.4+w*6.5;d=.10+.34*w;r[f'fx_grao{i:02d}']=(CH+A([d*cos(a),d*sin(a),.04+.95*w**.8*(.6+.4*(i%3)/2)]),rx(f*.6,i,0),t3(1.9*min(1,w*6,(1-w)*3)))
    if clip in('Damage','Destroy'):
        c=A([.02,-.16,.52])
        for i in range(12):
            q=(f-1)/FPS;life=.22+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.9;r[f'fx_grao{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),t3(1.25*(1-q/life)))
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
