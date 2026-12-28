# ataque: pontos de luz entram na lua do cajado, uma lua nova cresce ali; no golpe ela sai voando com um rastro de luas menores e se abre no alvo em estrelas, aneis e uma onda no chao
esc=escudo(SH,SHY)
O0,O1=(1.,.62,.12),(1.,.97,.80);L0,L1=(.34,.26,.98),(.86,.84,1.)   # dourado da lua e anil da roupa
IG=tex('fx_brilho',BRILHO,O0,O1);IV=tex('fx_halo',BRILHO,L0,L1);IO=tex('fx_onda',ONDA,O0,O1);IW=tex('fx_ondav',ONDA,L0,L1)
_e=np.clip(1-(abs(xx)**.5+abs(yy)**.5),0,1);EST=np.clip(_e*2.6,0,1)+.35*np.exp(-(rr/.28)**2)*fd;IS=tex('fx_estrela',np.clip(EST,0,1),O0,O1)
u_=np.linspace(0,1,32)[None];v_=np.linspace(0,1,128)[:,None];FI=np.clip(np.exp(-((u_-.70)/.26)**2)+.45*u_,0,1)*np.clip((1-u_)/.10,0,1)*np.clip(u_/.15,0,1)*np.clip(np.sin(v_*pi)*3.,0,1)
IL=tex('fx_lua',FI,O0,O1);IR=tex('fx_rastro',FI*.75,L0,L1)
MG,MV,MO,MW,MS,ML,MR=mat('fx_brilho',IG,st=1.5),mat('fx_halo',IV,st=1.3),mat('fx_onda',IO,st=1.3),mat('fx_ondav',IW,st=1.4),mat('fx_estrela',IS,st=1.8),mat('fx_lua',IL,st=2.0),mat('fx_rastro',IR,st=1.6)
MA=mat('fx_grao',None,(1.,.78,.30),2.2);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(5);ALVO=A([0,-2.30,.42]);CHN=ALVO*[1,1,0];VOO=10.;NR=6;NG=18;NE=6
def lua(r,n=22):   # crescente no plano XY local, costas para a frente (-y)
    v=[];f=[];uv=[]
    for i in range(n+1):
        a=pi*(-.12+1.24*i/n);p=A([cos(a),-sin(a),0.])*r;e=max(sin(pi*i/n),0)**.75*.60*r;q=p*(1-e/r)+A([0,.02*r,0]);v+=[q,p];uv+=[(0,i/n),(1,i/n)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
def lua3(r):   # duas laminas em leque, para a lua ter corpo de qualquer angulo
    V_=[];F_=[];U_=[]
    for g in(-16,16):
        v,f,uv=lua(r);k=len(V_);q=R.from_rotvec([0,np.radians(g),0]);V_+=[q.apply(p) for p in v];F_+=[tuple(j+k for j in x) for x in f];U_+=uv
    return V_,F_,U_
def cab(Q,X):return X['Staff']+Q['Staff'].apply(LUA-H['Staff'])
FQ,FX,_=solve(CL['Attack'][0](FIRE),FIRE,84);SAI=cab(FQ,FX)+A([0,-.10,0]);print('a lua sai de',SAI.round(3))
CAM=lambda k:SAI+(ALVO-SAI)*k+A([0,0,.06*sin(pi*k)])
TOR=np.radians(-38);GL=lambda k:R.from_rotvec([0,TOR*(1-.35*k),0])   # inclinada como o golpe
add('fx_lua',lua3(.30),ML,SAI)
for i in range(NR):add(f'fx_rastro{i}',lua3(.27),MR,CAM((i+.35)/NR))
add('fx_nova',lua3(.075),ML);add('fx_carga',quads(.15,P3),MG);add('fx_brilho0',quads(.20,P3),MG,SAI);add('fx_brilho1',quads(.34,P3),MG,ALVO);add('fx_halo',quads(.30,P3),MV,SAI)
add('fx_estrela0',quads(.34,P3),MS,SAI);add('fx_estrela1',quads(.50,P3),MS,ALVO)
for i in range(NE):add(f'fx_estrelinha{i}',quads(.10,P3[:1]+P3[2:]),MS,ALVO)
add('fx_onda0',quads(.5,[(X_,Z_)]),MO,SAI);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CHN);add('fx_ondav0',quads(.5,[(X_,Z_)]),MW,ALVO);add('fx_ondav1',quads(.5,[(X_,Y_)]),MW,CHN)
GR=([[.007,0,0],[-.0035,.006,0],[-.0035,-.006,0],[0,0,.012],[0,0,-.012]],[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)],None)
for i in range(NG):add(f'fx_grao{i:02d}',GR,MA)
H0=monta_fx((('FX_Lua','fx_lua',ML),('FX_Rastro','fx_rastro',MR),('FX_Nova','fx_nova',ML),('FX_Carga','fx_carga',MG),('FX_Brilho','fx_brilho',MG),('FX_Halo','fx_halo',MV),('FX_Estrela','fx_estrel',MS),('FX_Onda','fx_onda0',MO),('FX_Onda2','fx_onda1',MO),('FX_OndaV','fx_ondav',MW),('FX_Grao','fx_grao',MA)),esc,SHY)
dirs=rng.normal(size=(NG,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.2;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,NG)
rx=lambda x,y,z:R.from_rotvec([x,0,0])*R.from_rotvec([0,y,0])*R.from_rotvec([0,0,z])
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        c=cab(Q,X);t=f-FIRE
        if 10<=f<FIRE:   # carga dentro da lua do cajado
            k=(f-9)/(FIRE-10);r['fx_carga']=(c,R.from_rotvec([0,0,f*.25]),t3((.30+.85*k)*(1+.10*sin(f*2.2))))
            if f>=14:r['fx_nova']=(c,R.from_rotvec([0,0,-f*.30])*R.from_rotvec([pi/2,0,0]),t3(min((f-13)/12,1)*(1+.06*sin(f*1.7))))
            for i in range(NG):
                u=(f-10)/9.-i/NG*1.55
                if 0<u<1:a=i*2.4+u*5.;d=.32*(1-u)**1.2+.015;r[f'fx_grao{i:02d}']=(c+A([d*cos(a),d*sin(a)*.6,d*sin(a+.8)*.8]),rx(f*.5,i,0),t3(1.5*min(1,u*5,(1-u)*5)))
        if t>=0:
            h=t/VOO
            if h<1:e=.55+.75*h**.7;r['fx_lua']=(CAM(h),GL(h),t3(e));r['fx_halo']=(CAM(h)+A([0,.05,0]),R.from_rotvec([0,0,-f*.4]),t3(.8*e));r['fx_brilho0']=(CAM(h),R.from_rotvec([0,0,f*.4]),t3(.75*e))
            for i in range(NR):   # luas que ficam para tras e encolhem
                kp=(i+.35)/NR;q=t-kp*VOO-.6
                if 0<q<9:r[f'fx_rastro{i}']=(H0[f'fx_rastro{i}'],GL(kp),t3((.50+.70*kp**.7)*min(q,1)*(1-q/9)**.7))
            if t<=6:r['fx_estrela0']=(SAI,R.from_rotvec([0,.18*t,0]),t3([1.,1.3,1.05,.75,.48,.26,.1][t]))
            for nm,p,t0,g,d,pl in(('fx_onda0',SAI,0,.70,9,0),('fx_ondav0',ALVO,10,1.25,12,0),('fx_onda1',CHN+A([0,0,.012]),10,1.7,15,1),('fx_ondav1',CHN+A([0,0,.018]),14,1.35,15,1)):
                u=(t-t0)/d
                if 0<=u<1:s_=g*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(p,I,(s_,s_,1) if pl else (s_,1,s_))
            q=t-VOO
            if 0<=q<=10:
                r['fx_estrela1']=(ALVO,R.from_rotvec([0,.16*q,0]),t3([1.1,1.6,1.5,1.25,1.,.78,.58,.4,.25,.13,.05][int(q)]));r['fx_brilho1']=(ALVO,I,t3([1.,1.3,1.2,1.,.82,.64,.48,.33,.2,.1,.04][int(q)]))
            for i in range(NE):   # estrelinhas em volta do alvo, uma depois da outra
                w=(q-2-i*1.2)/13.
                if 0<w<1:a=i*2*pi/NE+.5;d=.16+.42*(1-(1-w)**2);r[f'fx_estrelinha{i}']=(ALVO+A([d*cos(a),-.06,d*sin(a)*.85+.10*w]),R.from_rotvec([0,w*1.6,0]),t3(sin(pi*min(w*1.6,1)/2)*(1-w)**.6*1.5))
            if q>=0:
                for i in range(NG):
                    w=(q-1-i*.35)/14.
                    if 0<w<1:a=i*2.4+w*3.;d=.08+.40*w;r[f'fx_grao{i:02d}']=(CHN+A([d*cos(a),d*sin(a),.05+.85*w**.8*(.6+.4*(i%3)/2)]),rx(f*.6,i,0),t3(1.9*min(1,w*6,(1-w)*3)))
    if clip in('Damage','Destroy'):
        c=A([-.02,-.16,.58])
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
