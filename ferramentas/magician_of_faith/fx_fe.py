# lua crescente: brilho e anel de runas na lua do cajado, faiscas que se juntam, lua que voa girando com rastro, estouro em um ponto so e escudo padrao
esc=escudo(SH,SHY);C0,C1=(1.,.50,.10),(1.,.97,.80);V0,V1=(.62,.16,1.),(1.,.86,1.);TGT=A([0,-2.3,.42]);CHAO=A([0,-2.3,.012])
an_=np.arctan2(yy,xx);tr=lambda c,w:np.exp(-((rr-c)/w)**2)
RUNA=np.clip(tr(.90,.025)+tr(.62,.025)+(abs(rr-.76)<.085)*(sum((abs(((an_/(2*pi)*12+d)%1)-.5)<w)*(abs(rr-c)<h) for d,w,c,h in((0,.05,.76,.085),(.14,.14,.80,.018),(-.10,.10,.72,.018)))>0),0,1)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,V0,V1);IR=tex('fx_runa',RUNA,C0,C1)
u_=np.linspace(0,1,128);v_=np.linspace(-1,1,32);IT=tex('fx_rastro',np.outer(np.exp(-(v_/.22)**2)+.4*np.exp(-(v_/.55)**2)*np.clip((1-abs(v_))/.3,0,1),u_**1.5*np.clip((1-u_)/.06,0,1)),V0,V1)
MG,MS,MO,MN_,MT=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.2),mat('fx_runa',IR,st=1.6),mat('fx_rastro',IT,st=1.4);ML=mat('fx_lua',None,(1.,.74,.26),2.2);MF=mat('fx_faisca',None,(1.,.66,.22),2.4)
HB=(0,-.1,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def lua(r,w,n=18,m=6,ab=230):
    """crescente solida no plano XZ, grossa no meio e fina nas pontas"""
    v=[];f=[]
    for i in range(n+1):
        a=np.radians(-ab/2+ab*i/n);k=max(.02,np.cos(pi*(i/n-.5))**.8);d=A([np.cos(a),0,np.sin(a)]);c=d*(r-w*(k-.5))
        for j in range(m):b=2*pi*j/m;v.append(c+d*np.cos(b)*w*k+A([0,1,0])*np.sin(b)*w*.42*k)
    for i in range(n):
        for j in range(m):p,q=i*m+j,i*m+(j+1)%m;f+=[(p,q,q+m,p+m)]
    return v,f,None
def fita(L,w):   # rastro atras do projetil (+Y = para tras)
    v=[];f=[];uv=[]
    for s in(A([1.,0,0]),A([0,0,1.])):k=len(v);s=s*w;v+=[A([0,L,0])-s,A([0,L,0])+s,s,-s];f.append((k,k+1,k+2,k+3));uv+=[(0,0),(0,1),(1,1),(1,0)]
    return v,f,uv
NF=14
add('fx_brilho',quads(.13,P3),MG,HB);add('fx_runa',quads(.105,[(X_,Z_)]),MN_,HB);add('fx_runa2',quads(.105,[(X_,Z_)]),MN_,HB);add('fx_lua',lua(.085,.026),ML,HB);add('fx_halo',quads(.19,P3),MG,HB);add('fx_rastro',fita(.52,.075),MT,HB)
add('fx_estouro',quads(.26,P3),MG,HB);add('fx_clarao',quads(.30,P3),MS,HB);add('fx_onda',quads(.24,[(X_,Z_)]),MO,HB);add('fx_ondachao',quads(.24,[(X_,Y_)]),MO,HB);add('fx_selo',quads(.20,[(X_,Z_)]),MN_,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
for i in range(9):add(f'fx_carga{i}',FAI,MF,HB)   # ossos proprios: ficam presos ao cajado, as faiscas do estouro vao com o alvo
H0=monta_fx((('FX_Brilho','fx_brilho',MG),('FX_Runa','fx_runa',MN_),('FX_Lua','fx_lua',ML),('FX_Halo','fx_halo',MG),('FX_Rastro','fx_rastro',MT),('FX_Estouro','fx_estouro',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Selo','fx_selo',MN_),('FX_Faiscas','fx_faisca',MF),('FX_Carga','fx_carga',MF)),esc,SHY)
rng=np.random.default_rng(11);dirs=rng.normal(size=(NF,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];dimp=dirs.copy();dimp[:,1]=abs(dimp[:,1])*.7;dimp[:,2]=abs(dimp[:,2])*.9;dimp/=np.linalg.norm(dimp,axis=1)[:,None];spd=rng.uniform(.8,1.5,NF)
CHEGA=FIRE+9;E1=lambda e:(max(e,.0001),)*3;P0=[None]
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A(HB),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip!='Attack':return r
    pt=lambda Q,X:X['Staff']+Q['Staff'].apply(LUA-H['Staff'])
    L=pt(Q,X);qs=Q['Staff']
    if P0[0] is None:P0[0]=pt(*quadro('Attack',FIRE))
    if 9<=f<=FIRE+3:
        k=sm((f-8)/20)*(1 if f<=FIRE else [1,.6,.3,.1][f-FIRE]);r['fx_brilho']=(L,R.from_rotvec([0,0,.3*f]),E1(k*(1+.10*sin(f*2.4))))
    if 13<=f<=FIRE:
        k=sm((f-12)/10)*(1 if f<FIRE-1 else [.75,.4][f-FIRE+1]);n=qs.apply([0,1,0])
        r['fx_runa']=(L,R.from_rotvec(n*.11*f)*qs,E1(k*(1.02+.03*sin(f*1.3))));r['fx_runa2']=(L,R.from_rotvec(n*-.08*f)*qs,E1(k*.62))
    for i in range(18):   # faiscas em espiral para dentro da lua
        t0=11+i*1.1;q=(f-t0)/9
        if 0<=q<1 and f<FIRE-2:d=R.from_rotvec([0,0,2.2*q]).apply(dirs[i%NF]);p=L+d*.24*(1-q)**1.2;r[f'fx_carga{i%9}']=(p,swing([0,0,1],L-p),E1(.95*min(1,q*4)*(1-q*.5)))
    if FIRE<=f<=CHEGA:
        u=(f-FIRE)/(CHEGA-FIRE);p=P0[0]+(TGT-P0[0])*(.8*u+.2*u*u)+A([0,0,.05*4*u*(1-u)]);g=sm(.45+(f-FIRE)/4)
        qd=swing([0,-1,0],TGT-P0[0]);giro=R.from_rotvec([0,-.95*(f-FIRE),0])
        if f<CHEGA:r['fx_lua']=(p,qd*R.from_rotvec([0,0,.55])*giro,E1(1.35*g));r['fx_halo']=(p,I,E1(.95*g));s=min(1,(f-FIRE)/4);r['fx_rastro']=(p,qd,(1.*g,max(.0001,s),1.*g))
    t=f-CHEGA
    if 0<=t<=9:r['fx_estouro']=(TGT,I,E1([.75,1.2,1.05,.85,.66,.5,.35,.22,.12,.05][t]))
    if 0<=t<=5:r['fx_clarao']=(TGT+A([0,.03,0]),R.from_rotvec([0,.3*t,0]),E1([.85,1.35,1.1,.72,.4,.15][t]))
    if 0<=t<=13:u=t/13;r['fx_selo']=(TGT+A([0,.02,0]),R.from_rotvec([0,.12*t,0]),E1((.35+.95*sm(u*2.2))*(1 if u<.6 else (1-u)/.4)))
    if 1<=t<=11:u=(t-1)/10;r['fx_onda']=(TGT+A([0,.01,0]),I,E1((.3+1.5*u)*(1 if u<.6 else (1-u)/.4)))
    if 1<=t<=13:u=(t-1)/12;r['fx_ondachao']=(CHAO,I,E1((.4+1.9*u)*(1 if u<.6 else (1-u)/.4)))
    for i in range(NF):
        q=t/FPS;life=.30+.16*(i%4)/3
        if 0<=q<life:w=dimp[i]*spd[i]*1.15;r[f'fx_faisca{i:02d}']=(TGT+w*q*(1-q*.6)+A([0,0,-1.4])*q*q,swing([0,0,1],w+A([0,0,-2.8])*q),E1(1.1*(1-q/life)))
    return r
