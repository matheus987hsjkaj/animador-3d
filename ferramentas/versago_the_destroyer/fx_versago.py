# energia roxa: brilho nas garras, rastro dos dois cortes, X de garras que voa ate o alvo, estouro com a marca, e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.60,.02,.90),(1.,.84,1.)   # roxo, a pedido do usuario
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR=tex('fx_rastro',(np.exp(-(u_/.30)**2)+.35*np.exp(-(u_/.65)**2))*np.clip((1-abs(u_))/.2,0,1)*np.clip(v_/.9,0,1)**.9,C0,C1)
IC=tex('fx_corte',(.95*np.exp(-((u_-.66)/.17)**2)+.45*np.clip((u_+1)/1.66,0,1)**1.5)*np.clip((1-u_)/.12,0,1)*np.sin(pi*v_)**.6,C0,C1)
MG,MC,MO,MR,MK=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.15),mat('fx_rastro',IR,st=1.5),mat('fx_corte',IC,st=1.6)
MB=mat('fx_fagulha',None,(.80,.25,1.),2.4);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
ALVO=A([0,-2.30,.50]);PX=A([0,-.52,.50]);rng=np.random.default_rng(4)
def ponta(Q,X,s,i,k=1.):b=f'Finger{i}.{s}';return X[b]+Q[b].apply((T[b]-H[b])*k)
def palma(Q,X,s):b='Hand.'+s;return X[b]+Q[b].apply((T[b]-H[b])*1.25)
# rastro: uma fita fina atras de tres garras de cada mao, no caminho real, em 4 pedacos
TR={'R':[29.4,30.8,31.8,32.8,34.0],'L':[33.6,34.8,35.8,36.7,37.8]}
def fita(s,a,b,n=6):
    v=[];uv=[];f=[]
    for g_ in(1,2,4):
        p=[];
        for i in range(n+1):Q,X,_=solve(ATK(a+(b-a)*i/n));p.append((ponta(Q,X,s,g_,1.02),ponta(Q,X,s,g_,.62)))
        m=len(v)
        for i,(x,y) in enumerate(p):
            k=(a+(b-a)*i/n-TR[s][0])/(TR[s][-1]-TR[s][0]);c=x;w=(y-x)*(.35+.65*k);v+=[c-w*.12,c+w];uv+=[(0,k),(1,k)]
        for i in range(n):f.append((m+2*i,m+2*i+1,m+2*i+3,m+2*i+2))
    h=sum(v)/len(v);return ([x-h for x in v],f,uv),h
RH={}
for s in 'RL':
    for i in range(4):g_,h=fita(s,TR[s][i],TR[s][i+1]);RH[s,i]=h;add(f'fx_rastro{s}{i}',g_,MR,h)
# corte: tres riscos de garra em meia-lua na diagonal; cada risco tem uma fita de frente e uma deitada para tras
def riscos(sg,L=.46,n=12):
    d=nz([sg,0,-1.]);p=nz([1.,0,sg]);v=[];uv=[];f=[]
    for j,(of,k) in enumerate(((-.105,.80),(0,1.),(.105,.84))):
        for modo in(0,1):
            m=len(v)
            for i in range(n+1):
                t=i/n;s_=2*t-1;c=d*L*k*s_+p*(of+.05*(1-s_*s_))+A([0,-.13*(1-s_*s_),0]);w=(p*.050*k if modo==0 else A([0,-.10*k,0]))*(.35+.65*sin(pi*t));v+=[c-w,c+w*.35];uv+=[(0,t),(1,t)]
            for i in range(n):f.append((m+2*i,m+2*i+1,m+2*i+3,m+2*i+2))
    return v,f,uv
add('fx_corte0',riscos(1.),MK,PX);add('fx_corte1',riscos(-1.),MK,PX);add('fx_marca0',riscos(1.),MK,ALVO);add('fx_marca1',riscos(-1.),MK,ALVO)
for i in range(2):add(f'fx_carga{i}',quads(.15,P3),MG)
add('fx_clarao0',quads(.36,P3),MC,ALVO);add('fx_onda0',quads(.5,[(X_,Y_)]),MO,ALVO*[1,1,0]);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,ALVO*[1,1,0]);add('fx_onda2',quads(.5,[(X_,Z_)]),MO,ALVO)
NB=16
for i in range(NB):add(f'fx_fagulha{i:02d}',FAI,MB)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Corte','fx_corte',MK),('FX_Marca','fx_marca',MK),('FX_Carga','fx_carga',MG),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Fagulha','fx_fagulha',MB)),esc,SHY)
dirs=rng.normal(size=(NB,3));dirs[:,1]=-abs(dirs[:,1]);dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.7,NB);TV=9
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        if 11<=f<=33:
            k=min(1,(f-10)/13);e=1 if f<31 else (34-f)/4
            for i,s in enumerate('LR'):
                p=palma(Q,X,s);r[f'fx_carga{i}']=(p,R.from_rotvec([0,0,f*.35+i]),((.25+.80*k)*e*(1+.10*sin(f*2.1+i)),)*3)
            for i in range(NB):   # fagulhas entram nas garras
                p=palma(Q,X,'LR'[i%2]);u=((f-11)/9.+i/NB*2.3)%1.;a=i*2.4;s_=p+A([.34*np.cos(a),.30*np.sin(a*1.7)-.05,.34*np.sin(a)-.10]);q_=s_*(1-u*u)+p*u*u
                if 12<f<30 and .17<=u<=.83:r[f'fx_fagulha{i:02d}']=(q_,swing([0,0,1],p-s_),(.8*np.sin(pi*u)+.0001,)*3)
        for s in 'RL':
            for i in range(4):
                a=f-TR[s][i+1]
                if -.6<=a<=6:e=1 if a<=1.6 else max(1-(a-1.6)/4.4,.0001);r[f'fx_rastro{s}{i}']=(RH[s,i],I,(e,)*3)
        h=np.clip((f-FIRE)/TV,0,1);pos=PX+(ALVO-PX)*h
        for i,t0 in((0,FIRE-3),(1,FIRE)):
            if t0<=f<=FIRE+TV:
                c=min(1,(f-t0+1)/3.);e=(.42+.18*c)*(1+.75*h);r[f'fx_corte{i}']=(pos,I,(e*c if i==0 or c<1 else e,e,e*c if c<1 else e))
        t=f-FIRE-TV
        if t>=0:
            for i in(0,1):
                if t<=16:e=(1.10+.02*t)*(1 if t<9 else max((17-t)/8.,.0001));r[f'fx_marca{i}']=(ALVO,I,(e,)*3)
            if t<=10:r['fx_clarao0']=(ALVO,R.from_rotvec([0,0,.3*t]),([1.1,1.6,1.7,1.45,1.15,.85,.6,.4,.25,.13,.05][t],)*3)
            for i,(t0,g_,d,z_) in enumerate(((0,1.45,14,.016),(4,.95,12,.020),(0,1.25,11,.5))):
                u=(t-t0)/d
                if 0<=u<1:s_=g_*(.18+.82*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[f'fx_onda{i}']=((A([0,-2.30,z_])),I,(s_,s_,1) if i<2 else (s_,1,s_))
            for i in range(NB):
                q=t/FPS;life=.40+.18*(i%4)/3
                if q<life:w=dirs[i]*spd[i]*[1.3,.8,1.2]+[0,0,.35];r[f'fx_fagulha{i:02d}']=(ALVO+w*q*(1-q*.6)+A([0,0,-1.6])*q*q,swing([0,0,1],w+A([0,0,-3.2])*q),(1.7*(1-q/life),)*3)
    if clip in('Damage','Destroy'):
        c=A([.02,-.20,.62])
        for i in range(NB):
            q=(f-1)/FPS;life=.24+.13*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.9;r[f'fx_fagulha{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),(1.1*(1-q/life),)*3)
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
