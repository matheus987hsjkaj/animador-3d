# corte do tigre: brilho no fio, rastro do golpe, tres garras de energia que voam ate o alvo e deixam tres riscos, faiscas, poeira do salto e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(1.,.30,.01),(1.,.93,.66)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR=tex('fx_rastro',(.9*np.exp(-((u_-.72)/.16)**2)+.50*np.clip((u_+1)/1.7,0,1)**1.6)*np.clip((1-u_)/.10,0,1)*np.clip(v_/.9,0,1)**.8,C0,C1)
IL=tex('fx_garra',(1.*np.exp(-((u_-.60)/.20)**2)+.45*np.clip((u_+1)/1.6,0,1)**1.4)*np.clip((1-u_)/.14,0,1)*np.sin(np.pi*np.clip(v_,0,1))**.45,C0,C1)
IM=tex('fx_marca',(np.exp(-(u_/.30)**2)+.4*np.exp(-(u_/.6)**2))*np.clip((1-abs(u_))/.2,0,1)*np.sin(np.pi*v_)**.6,C0,C1)
_n=np.random.default_rng(4);_g=sum(np.exp(-(((xx-a)/.34)**2+((yy-b)/.34)**2))*c for a,b,c in zip(_n.uniform(-.45,.45,9),_n.uniform(-.45,.45,9),_n.uniform(.3,.6,9)))
IP=tex('fx_poeira',np.clip(_g*.62,0,.62)*np.clip((1-rr)/.35,0,1),(.30,.23,.17),(.55,.46,.37))
MG,MC,MO,MR,ML,MM=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.15),mat('fx_rastro',IR,st=1.35),mat('fx_garra',IL,st=1.6),mat('fx_marca',IM,st=1.6)
MB=mat('fx_faisca',None,(1.,.55,.10),2.2);MP=mat('fx_poeira',IP,st=.8);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def emax(Q,X,p):return X['Axe']+Q['Axe'].apply(p-H['Axe'])
AT=CL['Attack'][0]
def laminas(t):   # ponta e base do fio que vai na frente do golpe
    Q,X,_=solve(AT(t));Qa,Xa,_=solve(AT(t+.25));a,b=(FIO,FIOD) if np.linalg.norm(emax(Qa,Xa,FIO)-emax(Q,X,FIO))>=np.linalg.norm(emax(Qa,Xa,FIOD)-emax(Q,X,FIOD)) else (FIOD,FIO)
    return emax(Q,X,CAB-D0*.13),emax(Q,X,PONTA*.45+a*.55)
FQ,FX,_=solve(AT(FIRE));PI_=emax(FQ,FX,CAB);PI_=A([PI_[0]*.5,PI_[1]-.05,.46]);ALVO=A([0,-2.30,.46]);AC=ALVO*[1,1,0];print('corte sai de',PI_.round(3));rng=np.random.default_rng(9)
TR=[30.4,31.6,32.4,33.1,33.8,34.6,35.6]
def rastro(a,b,n=7):
    v=[];uv=[];f=[]
    for i in range(n+1):
        t=a+(b-a)*i/n;k=(t-TR[0])/(TR[-1]-TR[0]);p,q=laminas(t);v+=[p,q];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    h=(v[-1]+v[-2])/2;return ([x-h for x in v],f,uv),h
NT=len(TR)-1;RH=[]
for i in range(NT):g,h=rastro(TR[i],TR[i+1]);RH.append(h);add(f'fx_rastro{i}',g,MR,h)
# garra: fita curva na diagonal do corte (do alto a direita dele para baixo a esquerda), com a barriga para a frente; duas fitas cruzadas, para aparecer de qualquer lado
DG=nz(A([-.62,0,.78]));PG=nz(A([.78,0,.62]));ESP=.135
def garra(L,barriga,w,n=14):
    v=[];uv=[];f=[]
    for eixo in(A([0,1.,0]),PG):
        k0=len(v)
        for i in range(n+1):
            k=i/n;a=(k-.5)*2;ww=w*(1-abs(a)**2.2)+.003;c=DG*a*L*.5+A([0,-barriga*(1-a*a),0])
            if eixo[1]:v+=[c+eixo*ww,c]
            else:v+=[c-eixo*ww*.42+A([0,.02,0]),c+eixo*ww*.42+A([0,.02,0])]
            uv+=[(0,k),(1,k)] if eixo[1] else [(.15,k),(1.,k)]
        for i in range(n):q=k0+2*i;f.append((q,q+1,q+3,q+2))
    return v,f,uv
for i,L in enumerate((.60,.74,.60)):add(f'fx_garra{i}',garra(L,.20*L/.74,.20*L/.74),ML,PI_+PG*ESP*(i-1))
def risco(L,w,n=10):
    v=[];uv=[];f=[]
    for i in range(n+1):
        k=i/n;a=(k-.5)*2;c=DG*a*L*.5+PG*.05*(1-a*a);ww=w*(1-a*a)**.7+.001;v+=[c-PG*ww,c+PG*ww];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
for i,L in enumerate((.56,.70,.56)):add(f'fx_marca{i}',risco(L,.040),MM,ALVO+PG*ESP*(i-1))
add('fx_carga',quads(.15,P3),MG,(0,0,.5));add('fx_clarao0',quads(.30,P3),MC,PI_);add('fx_clarao1',quads(.36,P3),MC,ALVO)
for i in range(3):add(f'fx_onda{i}',quads(.5,[(X_,Y_)]),MO,AC if i else PI_*[1,1,0])
NB,NP=18,10
for i in range(NB):add(f'fx_faisca{i:02d}',FAI,MB)
for i in range(NP):add(f'fx_poeira{i}',quads(.09,[(X_,Z_),(Y_,Z_)]),MP)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Garra','fx_garra',ML),('FX_Marca','fx_marca',MM),('FX_Carga','fx_carga',MG),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Faisca','fx_faisca',MB),('FX_Poeira','fx_poeira',MP)),esc,SHY)
dirs=rng.normal(size=(NB,3));dirs[:,1]=-abs(dirs[:,1])*.8;dirs[:,2]=dirs[:,2]*.8+.35;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.7,NB)
VO=9.   # quadros de voo ate o alvo
POE=[(27.,A([-.10,.10,0]),0,5),(34.,A([.10,-.42,0]),5,10)]   # poeira da arrancada e da aterrissagem
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        if 11<=f<=FIRE-1:   # o fio acende enquanto ele prepara o bote
            k=min(1,(f-10)/12);p=emax(Q,X,FIO*.6+CAB*.4);r['fx_carga']=(p,R.from_rotvec([0,0,f*.35]),((.30+.80*k)*(1+.12*sin(f*2.1)),)*3)
            for i in range(NB):   # faiscas correm para a lamina
                u=((f-11)/9.+i/NB*1.9)%1.;a=i*2.4;s=p+A([.34*np.cos(a),.34*np.sin(a),.22*np.sin(a*1.7)]);s[2]=max(s[2],.02);q=s*(1-u*u)+p*u*u
                if 11<f<FIRE-5 and 1.6/9.<=u<=1-1.2/9.:r[f'fx_faisca{i:02d}']=(q,swing([0,0,1],p-s),(.7*np.sin(pi*u)+.0001,)*3)
        for i in range(NT):
            a=f-TR[i+1]
            if -.01<=a<=5.5:e=1 if a<=1.5 else max(1-(a-1.5)/4.,.0001);r[f'fx_rastro{i}']=(RH[i],I,(e,)*3)
        t=f-FIRE
        for i in range(3):   # a do meio sai na frente, as outras um quadro depois
            a=t-(0 if i==1 else 1)
            if 0<=a<=VO:u=a/VO;c0=PI_+PG*ESP*(i-1);c1=ALVO+PG*ESP*1.12*(i-1);e=.45+.65*min(1,a/3.);r[f'fx_garra{i}']=(c0+(c1-c0)*u,I,(e,)*3)
            b=a-VO
            if 0<=b<=16:e=min(1,.45+.3*b);g=1 if b<7 else max(1-(b-7)/9.,.0001);r[f'fx_marca{i}']=(ALVO+PG*ESP*1.12*(i-1),I,(e*g,)*3)
        if 0<=t<=7:r['fx_clarao0']=(PI_,R.from_rotvec([0,0,.3*t]),([.9,1.25,1.1,.85,.6,.38,.2,.08][t],)*3)
        t1=t-VO
        if 0<=t1<=9:r['fx_clarao1']=(ALVO,R.from_rotvec([0,0,.3*t1]),([1.1,1.6,1.5,1.2,.9,.65,.45,.28,.15,.05][int(t1)],)*3)
        for i,(c,t0,g,d) in enumerate(((A([.10,-.42,0]),0,.80,10),(AC,VO,1.30,13),(AC,VO+4,.85,11))):
            u=(t-t0)/d
            if 0<=u<1:s_=g*(.18+.82*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[f'fx_onda{i}']=(c+A([0,0,.012+.003*i]),I,(s_,s_,1))
        if t>=0:
            for i in range(NB):
                c,t0=(PI_,0) if i<6 else (ALVO,VO);q=(t-t0)/FPS;life=.36+.16*(i%4)/3
                if 0<=q<life:w=dirs[i]*spd[i]*[1.2,1.,1.2];p=c+w*q*(1-q*.6)+A([0,0,-2.2])*q*q;p[2]=max(p[2],.012);r[f'fx_faisca{i:02d}']=(p,swing([0,0,1],w+A([0,0,-4.4])*q),(1.5*(1-q/life),)*3)
        for t0,c,a0,a1 in POE:
            for i in range(a0,a1):
                q=f-t0-(i%2);L=15.+2*(i%3)
                if 0<=q<L:a=2*pi*(i-a0)/(a1-a0)+.5;u=q/L;v=1-(1-u)**2;s=(.55+1.0*v)*min(1,(q+1)/2.)*(1 if u<.55 else max((1-u)/.45,.0001));r[f'fx_poeira{i}']=(c+A([np.cos(a)*.22*v,np.sin(a)*.20*v,.045+.06*v]),R.from_rotvec([0,0,a]),(s,)*3)
    if clip in('Damage','Destroy'):
        c=A([-.02,-.12,.66])
        for i in range(NB):
            q=(f-1)/FPS;life=.24+.13*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.9;r[f'fx_faisca{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),(1.1*(1-q/life),)*3)
    return r
FXC={}
def fx(clip,f,Q,X):
    """efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario (60 por segundo)"""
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
