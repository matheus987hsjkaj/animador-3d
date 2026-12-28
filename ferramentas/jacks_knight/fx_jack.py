# espadada normal: rastro claro da lamina, risco do corte e faiscas de metal no alvo, e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.80,.86,.96),(1.,1.,1.)
IS=tex('fx_clarao',BRILHO,(.75,.82,.95),C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR=tex('fx_rastro',(.80*np.exp(-((u_-.78)/.13)**2)+.36*np.clip((u_+1)/1.7,0,1)**1.8)*np.clip((1-u_)/.10,0,1)*np.clip(v_/.9,0,1)**.7,C0,C1)
IT=tex('fx_corte',(np.exp(-(u_/.20)**2)+.35*np.exp(-(u_/.5)**2))*np.clip((1-abs(u_))/.2,0,1)*np.sin(pi*v_)**.6,C0,C1)
MC,MR,MT=mat('fx_clarao',IS,st=1.1),mat('fx_rastro',IR,st=1.1),mat('fx_corte',IT,st=1.4)
MB=mat('fx_faisca',None,(1.,.86,.55),2.2);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(11);CEN=A([0,-2.30,.50]);nada=.0001
def emax(Q,X,p):return X['Sword']+Q['Sword'].apply(p-H['Sword'])
# rastro: tira entre o meio e a ponta da lamina, no caminho real da espada
TR=[F1-1.9,F1-1.2,F1-.6,F1,F1+2];RH=[]
def rastro(a,b,n=7):
    v=[];uv=[];f=[]
    for i in range(n+1):t=a+(b-a)*i/n;q,x,_=solve(ATK(t));k=(t-TR[0])/(TR[-1]-TR[0]);v+=[emax(q,x,PUN*.62+PONTA*.38),emax(q,x,PONTA+D0*.02)];k=.012+.976*k;uv+=[(.02,k),(.98,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    h=(v[-1]+v[-2])/2;return ([p-h for p in v],f,uv),h
for i in range(4):g,h=rastro(TR[i],TR[i+1]);RH.append(h);add(f'fx_rastro{i}',g,MR,h)
# risco do corte no alvo: arco fino na diagonal do golpe
def risco(L,w,n=12):
    e=nz(A([.72,0,-.69]));k=nz(A([.69,0,.72]));V=[];U=[];Fc=[]
    for i in range(n+1):s_=-1+2*i/n;c=e*L*s_+k*.10*(1-s_*s_);V+=[c-k*w,c+k*w];U+=[(0,i/n),(1,i/n)]
    for i in range(n):Fc.append((2*i,2*i+1,2*i+3,2*i+2))
    return V,Fc,U
add('fx_corte',risco(.42,.050),MT,CEN);add('fx_clarao',quads(.20,P3),MC,CEN)
NB=16
for i in range(NB):add(f'fx_faisca{i:02d}',FAI,MB)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Corte','fx_corte',MT),('FX_Clarao','fx_clarao',MC),('FX_Faisca','fx_faisca',MB)),esc,SHY)
dirs=rng.normal(size=(NB,3));dirs[:,1]*=.6;dirs+=A([.35,0,-.25]);dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,NB)
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else nada,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        for i in range(4):
            a=f-TR[i+1]
            if -.01<=a<=(3.2,3.4,3.6,2.6)[i]:r[f'fx_rastro{i}']=(RH[i],I,(1.,)*3)   # some do comeco para o fim, sem abrir buraco
        a=f-F1-1
        if 0<=a<=6:k=(.75,1.1,1.15,1.,.8,.5,.2)[a];r['fx_corte']=(CEN,I,(k,1.,k));r['fx_clarao']=(CEN,I,((.7,1.2,1.,.75,.5,.3,.12)[a],)*3)
        for i in range(NB):
            q=(f-F1-1)/FPS;life=.26+.16*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*1.1;r[f'fx_faisca{i:02d}']=(CEN+w*q*(1-q*.6)+A([0,0,-1.7])*q*q,swing([0,0,1],w+A([0,0,-3.4])*q),(1.4*(1-q/life),)*3)
    if clip in('Damage','Destroy'):
        c=A([.0,-.12,.67])
        for i in range(12):
            q=(f-1)/FPS;life=.22+.12*(i%4)/3
            if 0<=q<life:w=A([dirs[i][0],-abs(dirs[i][1])-.2,dirs[i][2]-.2])*spd[i]*.9;r[f'fx_faisca{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),(1.05*(1-q/life),)*3)
    return r
FXC={}
def fx(clip,f,Q,X):
    """efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario (60 por segundo)"""
    if clip not in FXC:
        N=CL[clip][1];L=[]
        for g in range(N+1):q=quadro(clip,g);L.append(fx_cru(clip,g,q[0],q[1]))
        for b in L[0]:
            if b=='fx_shield':continue
            vis=[g for g in range(N+1) if max(L[g][b][2])>.0002]
            for g in range(N+1):
                if vis and max(L[g][b][2])<=.0002:v=L[min(vis,key=lambda k:abs(k-g))][b];L[g][b]=(v[0],v[1],L[g][b][2])
        FXC[clip]=L
    return FXC[clip][f]
