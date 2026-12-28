# pedra da espada que acende, rastro de cada corte, tres laminas de energia que voam ate o alvo, estouros e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.40,.07,.95),(.95,.88,1.)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR=tex('fx_rastro',(.9*np.exp(-((u_-.76)/.15)**2)+.50*np.clip((u_+1)/1.7,0,1)**1.7)*np.clip((1-u_)/.10,0,1)*np.clip(v_/.9,0,1)**.7,C0,C1)
IL=tex('fx_lamina',(.98*np.exp(-((u_-.60)/.19)**2)+.45*np.clip((u_+1)/1.6,0,1)**1.4)*np.clip((1-u_)/.14,0,1)*np.sin(pi*v_)**.45,C0,C1)
MG,MC,MO,MR,ML=mat('fx_brilho',IG,st=1.3),mat('fx_clarao',IS,st=1.5),mat('fx_onda',IO,st=1.2),mat('fx_rastro',IR,st=1.4),mat('fx_lamina',IL,st=1.6)
MB=mat('fx_faisca',None,(.72,.42,1.),2.2);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def emax(Q,X,p):return X['Sword']+Q['Sword'].apply(p-H['Sword'])
rng=np.random.default_rng(4);ALVO=A([0,-2.30,.52]);BASEL=JOIA+D0*.05;VOO=9;FF=(F1,F2,F3)
# rastro: tira entre o meio e a ponta da lamina, no caminho real da espada
TR=[[t-2,t,t+1,t+2] for t in FF];RH={}
def rastro(tr,a,b,n=7):
    v=[];uv=[];f=[]
    for i in range(n+1):
        t=a+(b-a)*i/n;Q,X,_=solve(ATK(t));k=(t-tr[0])/(tr[-1]-tr[0]);v+=[emax(Q,X,BASEL*.72+PONTA*.28),emax(Q,X,PONTA+D0*.015)];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    h=(v[-1]+v[-2])/2;return ([x-h for x in v],f,uv),h
for j,tr in enumerate(TR):
    for i in range(3):g,h=rastro(tr,tr[i],tr[i+1]);RH[j,i]=h;add(f'fx_rastro{j}{i}',g,MR,h)
# laminas de energia: arco que voa para a frente (-y), aberto na direcao do corte
def cres(c,Rr,w,n=14,ab=68):
    c=nz(c);nrm=cruz3(c,[0,-1.,0]);V=[];Fc=[];U=[]
    for ang,s in((0,1.),(26,.82),(-26,.82)):
        q=R.from_rotvec(c*np.radians(ang));k0=len(V)
        for i in range(n+1):
            k=i/n;a=np.radians(-ab+2*ab*k);r1=Rr*s;r0=r1-w*s*np.sin(pi*k)**.7-.003;o_=A([0,Rr*s*.55,0])
            for r_ in(r0,r1):V.append(q.apply(o_+A([0,-r_*np.cos(a),0])+c*r_*np.sin(a)))
            U+=[(0,k),(1,k)]
        for i in range(n):Fc.append(tuple(k0+m for m in(2*i,2*i+1,2*i+3,2*i+2)))
    return V,Fc,U
CD=[(.74,0,-.67),(-.90,0,.43),(0,0,1.)];SAI=[]
for j,t in enumerate(FF):Q_,X_1,_=solve(ATK(t));SAI.append(emax(Q_,X_1,BASEL*.35+PONTA*.65))
for j in range(3):add(f'fx_lamina{j}',cres(CD[j],(.45,.45,.58)[j],(.21,.21,.28)[j]),ML,SAI[j])
add('fx_joia',quads(.13,P3),MG,JOIA);add('fx_lampejo',quads(.26,P3),MC,JOIA)
for j in range(3):add(f'fx_clarao{j}',quads(.32,P3),MC,ALVO)
for j in range(3):add(f'fx_onda{j}',quads(.5,[(X_,Z_)]),MO,ALVO)
add('fx_ondachao',quads(.5,[(X_,Y_)]),MO,ALVO*[1,1,0])
NB=16
for i in range(NB):add(f'fx_faisca{i:02d}',FAI,MB)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Lamina','fx_lamina',ML),('FX_Joia','fx_joia',MG),('FX_Clarao',('fx_clarao','fx_lampejo'),MC),('FX_Onda','fx_onda',MO),('FX_Faisca','fx_faisca',MB)),esc,SHY)
dirs=rng.normal(size=(NB,3));dirs[:,1]=abs(dirs[:,1])*.6;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.7,NB)
BR=[1.15,1.5,1.35,1.1,.8,.55,.36,.2,.08]
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        jo=emax(Q,X,JOIA)
        if 9<=f<=F3+4:   # a pedra acende, brilha antes de cada corte e apaga depois do ultimo
            k=min(1,(f-8)/13)*(1 if f<=F3-1 else max(1-(f-F3+1)/6,.05));k*=1+.09*sin(f*2.1);br=1.5-.55*np.clip((f-F1+3)/3,0,1);r['fx_joia']=(jo,I,((.45+(br-.45)*k) if f<=F3-1 else br*k,)*3)
        for a0,g in((19,1.25),(F1-5,.8),(F3-6,.9)):
            a=f-a0
            if 0<=a<=7:r['fx_lampejo']=(jo,R.from_rotvec([0,0,.25*a]),(g*[.5,1.1,1.3,1.1,.8,.5,.28,.1][a],)*3)
        if f<=31:   # fagulhas entram na pedra
            for i in range(NB):
                u=((f-9)/10.+i/NB*1.7)%1.;a=i*2.4;s=jo+A([.34*np.cos(a),.20*np.sin(a*1.3),.30*np.sin(a)-.05]);q=s*(1-u*u)+jo*u*u
                if f>10 and .15<=u<=.85:r[f'fx_faisca{i:02d}']=(q,swing([0,0,1],jo-s),(.62*np.sin(pi*u)+.0001,)*3)
        for j in range(3):
            for i in range(3):
                a=f-TR[j][i+1]
                if -.01<=a<=5.2:e=1 if a<=1.6 else max(1-(a-1.6)/3.6,.0001);r[f'fx_rastro{j}{i}']=(RH[j,i],I,(e,)*3)
            t=f-FF[j];b=1. if j<2 else 1.25
            if 0<=t<=VOO:h=t/VOO;s_=(.55+.45*min(1,t/4));s_*=1 if t<VOO else .55;r[f'fx_lamina{j}']=(SAI[j]+(ALVO-SAI[j])*h,I,(s_,)*3)
            t=f-FF[j]-VOO
            if 0<=t<=8:r[f'fx_clarao{j}']=(ALVO,R.from_rotvec([0,.35*t,0]),(b*BR[t],)*3)
            u=(f-FF[j]-VOO)/(11. if j<2 else 14.)
            if 0<=u<1:s_=(.80 if j<2 else 1.25)*(.18+.82*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[f'fx_onda{j}']=(ALVO+A([0,.02*j,0]),I,(s_,1,s_))
        u=(f-F3-VOO)/13.
        if 0<=u<1:s_=1.5*(.18+.82*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r['fx_ondachao']=(ALVO*[1,1,0]+A([0,0,.014]),I,(s_,s_,1))
        for i in range(NB):   # fagulhas do estouro: 5 no primeiro, 5 no segundo, 6 no ultimo
            j=0 if i<5 else 1 if i<10 else 2;q=(f-FF[j]-VOO)/FPS;life=.32+.16*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*1.25;r[f'fx_faisca{i:02d}']=(ALVO+w*q*(1-q*.6)+A([0,0,-1.6])*q*q,swing([0,0,1],w+A([0,0,-3.2])*q),(1.6*(1-q/life),)*3)
    if clip in('Damage','Destroy'):
        c=A([.0,-.13,.66])
        for i in range(NB):
            q=(f-1)/FPS;life=.22+.12*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,-1,.7]*spd[i]*.9;r[f'fx_faisca{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),(1.05*(1-q/life),)*3)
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
