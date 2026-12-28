# rastro da lamina e das garras (gerado do caminho real), estouro em um ponto so, marcas da mordida, faiscas e escudo padrao
esc=escudo(SH,SHY);C0,C1=(.62,.95,.08),(1.,1.,.86);TGT=A([0,-2.3,.55]);CHAO=A([0,-2.3,.012])
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(0,1,128);v_=np.linspace(0,1,48);lin=np.exp(-((v_-.88)/.06)**2)+.55*np.clip(v_,0,1)**2.2*np.clip((1-v_)/.10,0,1)
IC=tex('fx_corte',np.outer(lin,u_**1.2),C0,C1);w_=np.linspace(-1,1,48);rs=np.exp(-(w_/.16)**2)+.4*np.exp(-(w_/.5)**2)*np.clip((1-abs(w_))/.3,0,1);IR=tex('fx_risco',np.outer(rs,np.sin(pi*u_)**.8),C0,C1)
MG,MS,MO,MC,MR=mat('fx_brilho',IG,st=1.1),mat('fx_clarao',IS,st=1.3),mat('fx_onda',IO,st=1.1),mat('fx_corte',IC,st=1.4),mat('fx_risco',IR,st=1.5);MF=mat('fx_faisca',None,(.75,1.,.25),2.2)
HB=(0,-.05,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];FITA=[]
def ponto(t,s,b,p):Q,X,_=solve(ATK(t));return X[b]+Q[b].apply(p-H[b])-ATK(t)['lp']
def fita(s,a,b,largo):   # uma peca por quadro, todas no mesmo caminho
    hb='Hand.R' if s=='R' else 'Hand.L';ts=np.linspace(a,b,(b-a)*6+1);tip=A([ponto(t,s,hb,TIP[s]) for t in ts]);mid=A([ponto(t,s,hb,MID[s]) for t in ts])
    if s=='L':mid=tip+(mid-tip)*.6
    piv=tip.mean(0)
    for i in range(b-a):
        v=[];f=[];uv=[]
        for k in range(7):j=i*6+k;u=j/(len(ts)-1);v+=[mid[j]+(tip[j]-mid[j])*(1-u)*(1-largo)-piv,tip[j]+(tip[j]-mid[j])*.06-piv];uv.append(((u,0),(u,1)))
        for k in range(6):f.append((2*k,2*k+1,2*k+3,2*k+2))
        U=[q for k in range(6) for q in(uv[k][0],uv[k][1],uv[k+1][1],uv[k+1][0])];nme=f'fx_corte{len(FITA):02d}'
        add(nme,(v,f,None),MC,HB);bn[-1]=(*bn[-1][:4],None,MC);UVF[nme]=(v,f,U);FITA.append((nme,piv,a+i,b))
def risco(L,w):
    v=[];f=[];uv=[]
    for s in([1.,0,0],[0,1.,0]):k=len(v);s=A(s)*w;v+=[A([0,0,-L])-s,A([0,0,-L])+s,A([0,0,L])+s,A([0,0,L])-s];f.append((k,k+1,k+2,k+3));uv+=[(0,0),(0,1),(1,1),(1,0)]
    return v,f,uv
UVF={}
fita('R',HIT-4,HIT+1,.9);fita('L',HIT-4,HIT+1,.8);fita('R',RIP-3,RIP,.9)
# uv por canto: refaz as fitas com vertices proprios por quadrilatero
for i,q in enumerate(bn):
    if q[0] in UVF:
        v,f,U=UVF[q[0]];V=[A(v[j],float) for g in f for j in g];bn[i]=(q[0],q[1],V,[tuple(range(4*k,4*k+4)) for k in range(len(f))],U,MC)
add('fx_brilho',quads(.12,P3),MG,HB);add('fx_estouro',quads(.26,P3),MG,HB);add('fx_clarao',quads(.32,P3),MS,HB);add('fx_onda',quads(.24,[(X_,Z_)]),MO,HB);add('fx_ondachao',quads(.24,[(X_,Y_)]),MO,HB)
for i in range(4):add(f'fx_risco{i}',risco(.30,.045),MR,HB)
for i in range(14):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Corte','fx_corte',MC),('FX_Brilho','fx_brilho',MG),('FX_Estouro','fx_estouro',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Risco','fx_risco',MR),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
rng=np.random.default_rng(8);dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*.8;dirs[:,2]=abs(dirs[:,2])*.9;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,14)
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    ev=[(1,A([0,-.05,.64]),.6,1.3)] if clip in('Damage','Destroy') else []
    if clip=='Attack':
        lp=ATK(f)['lp']
        if 10<=f<=HIT+1:   # brilho corre para a ponta da lamina enquanto carrega
            k=sm((f-9)/9)*(1 if f<HIT else .5);u=.25+.75*sm((f-10)/(SAI-10));p=MID['R']+(TIP['R']-MID['R'])*u;r['fx_brilho']=(X['Hand.R']+Q['Hand.R'].apply(p-H['Hand.R']),R.from_rotvec([0,0,.35*f]),(k*(1+.14*sin(f*2.6)),)*3)
        for nme,piv,a,b in FITA:   # cada peca nasce quando a lamina passa; as mais velhas somem primeiro
            if a+1<=f<=min(a+4,b+2):r[nme]=(piv+lp,I,(1-.03*max(0,f-b),)*3)
        for t0,g in((HIT,1.),(BITE,.8)):
            t=f-t0
            if 0<=t<=8:e=.8*g*[.7,1.15,1.,.8,.62,.45,.3,.17,.07][t];r['fx_estouro']=(TGT,I,(e,)*3)
            if 0<=t<=5:e=.78*g*[.8,1.3,1.05,.7,.4,.15][t];r['fx_clarao']=(TGT+A([0,.03,0]),R.from_rotvec([0,.3*t+t0,0]),(e,)*3)
            if t0==BITE and 0<=t<=5:   # marcas da mordida: dois pares que se fecham
                for i in range(4):e=[.55,1.,1.05,.8,.5,.2][t];sx=(-1,1)[i%2];sz=(-1,1)[i//2];r[f'fx_risco{i}']=(TGT+A([sx*.055,.02,sz*(.10-.03*min(t,2))]),R.from_rotvec([0,sx*sz*.30,0]),(e,e,.62*e))
            if 1<=t<=(8 if t0==HIT else 11):n=7 if t0==HIT else 10;u=(t-1)/n;r['fx_onda']=(TGT+A([0,.01,0]),I,(g*(.3+1.5*u)*(1 if u<.6 else (1-u)/.4+.0001),)*3)
        t=f-HIT
        if 1<=t<=13:u=(t-1)/12;r['fx_ondachao']=(CHAO,I,((.4+1.9*u)*(1 if u<.6 else (1-u)/.4+.0001),)*3)
        ev=[(HIT,TGT,.75,1.5),(BITE+8,TGT,1.15,1.5)]
    for f0,c,gf,gr in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.10*(i%4)/3 if clip=='Attack' else .26+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*gf*A([1,.6 if clip=='Attack' else 1,1]);r[f'fx_faisca{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
