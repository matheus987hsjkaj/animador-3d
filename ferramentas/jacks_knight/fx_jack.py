# Thunder Break Sword: raios caem na espada erguida, faiscas correm na lamina, rastro do corte, raio que corre pelo chao ate o alvo, raios do ceu no alvo e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.06,.30,1.),(.92,.98,1.)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR=tex('fx_rastro',(.9*np.exp(-((u_-.76)/.15)**2)+.50*np.clip((u_+1)/1.7,0,1)**1.7)*np.clip((1-u_)/.10,0,1)*np.clip(v_/.9,0,1)**.7,C0,C1)
IT=tex('fx_raio',(np.exp(-(u_/.15)**2)+.42*np.exp(-(u_/.46)**2))*np.clip((1-abs(u_))/.2,0,1)*np.ones((32,1)),C0,C1)
MG,MC,MO,MR,MT=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.5),mat('fx_onda',IO,st=1.2),mat('fx_rastro',IR,st=1.4),mat('fx_raio',IT,st=1.9)
MB=mat('fx_faisca',None,(.45,.72,1.),2.4);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(11);ALVO=A([0,-2.30,0.]);CEN=ALVO+A([0,0,.34]);nada=.0001
def emax(Q,X,p):return X['Sword']+Q['Sword'].apply(p-H['Sword'])
def fita(p,w,ns):   # fita quebrada ao longo dos pontos p; ns: direcoes da largura (2 = cruzada)
    V=[];F=[];U=[];p=[A(q,float) for q in p]
    for d in ns:
        k=len(V)
        for i,q in enumerate(p):V+=[q-A(d)*w[i],q+A(d)*w[i]];U+=[(0,i/(len(p)-1)),(1,i/(len(p)-1))]
        for i in range(len(p)-1):F.append(tuple(k+m for m in(2*i,2*i+1,2*i+3,2*i+2)))
    return V,F,U
def soma_g(*gs):
    V=[];F=[];U=[]
    for v,f,u in gs:k=len(V);V+=list(v);F+=[tuple(i+k for i in q) for q in f];U+=u
    return V,F,U
def quebra(a,b,n,amp,e1,e2):   # caminho em zigue-zague de a ate b
    a,b=A(a,float),A(b,float);r=[a]
    for i in range(1,n):s=(-1)**i;r.append(a+(b-a)*(i+rng.uniform(-.25,.25))/n+A(e1)*s*amp*rng.uniform(.45,1.)+A(e2)*amp*rng.uniform(-.8,.8))
    return r+[b]
def raio_ceu(h,w,amp,n=9,galhos=3,abre=.20):   # do chao/ponta (0) para cima
    p=quebra([0,0,0],[rng.uniform(-abre,abre),rng.uniform(-abre,abre),h],n,amp,X_,Y_);g=[fita(p,np.linspace(w*.75,w*1.25,n+1),(X_,Y_))]
    for j in range(galhos):
        i=int(rng.integers(3,n));s=(-1)**j;q=quebra(p[i],p[i]+A([s*h*.17,rng.uniform(-.1,.1),-h*rng.uniform(.12,.2)]),4,amp*.5,Z_,Y_);g.append(fita(q,np.linspace(w*.6,w*.1,5),(X_,Y_)))
    return soma_g(*g)
TB=(16,21,26);PTS=[]   # raios que caem na espada
for t in TB:q,x,_=solve(ATK(t));PTS.append(emax(q,x,PONTA-D0*.02))
for j in range(3):add(f'fx_ceu{j}',raio_ceu(1.45,.045+.010*j,.095),MT,PTS[j])
# na lamina: brilho e tres faiscas que correm (geometria na pose de repouso, segue a espada)
CL_=PUN*.42+PONTA*.58;LA=np.linalg.norm(PONTA-PUN)/2;F0=cruz3(D0,N0);v=[];fc=[];uv=[]
for d in(N0,F0):k=len(v);v+=[-D0*LA*1.25-d*.085,D0*LA*1.25-d*.085,D0*LA*1.25+d*.085,-D0*LA*1.25+d*.085];fc.append((k,k+1,k+2,k+3));uv+=[(0,0),(1,0),(1,1),(0,1)]
add('fx_brilho',(v,fc,uv),MG,CL_)
for j in range(4):add(f'fx_arco{j}',fita(quebra(-D0*LA*(.75-.1*j),D0*LA*1.02,6+j%2,.040,N0*(-1)**j,F0),[.012,.017,.019,.019,.017,.015,.010,.008][:7+j%2],(N0,F0)),MT,CL_)
for j in range(3):add(f'fx_lampejo{j}',quads(.24,P3),MC,PTS[j])
# rastro: tira entre o meio e a ponta da lamina, no caminho real da espada
TR=[F1-2.6,F1-1.6,F1-.8,F1,F1+2];RH=[]
def rastro(a,b,n=7):
    v=[];uv=[];f=[]
    for i in range(n+1):t=a+(b-a)*i/n;q,x,_=solve(ATK(t));k=(t-TR[0])/(TR[-1]-TR[0]);v+=[emax(q,x,PUN*.62+PONTA*.38),emax(q,x,PONTA+D0*.02)];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    h=(v[-1]+v[-2])/2;return ([p-h for p in v],f,uv),h
for i in range(4):g,h=rastro(TR[i],TR[i+1]);RH.append(h);add(f'fx_rastro{i}',g,MR,h)
# raio que corre pelo chao da ponta da espada ate o alvo, em 5 trechos
q,x,_=solve(ATK(F1+1));SAI=emax(q,x,PONTA);SAI[2]=max(SAI[2],.03);print('ponta no golpe',SAI.round(3));NC=5;CM=[SAI]+[SAI+(ALVO+A([0,0,.10])-SAI)*k/NC+A([.05*(-1)**k*(k<NC),0,.02*(k%2)]) for k in range(1,NC+1)]
for k in range(NC):
    a,b=CM[k],CM[k+1];g=[]
    for s in(0,1):g.append(fita(quebra([0,0,0],b-a,5,.050+.03*s,X_,Z_),[.034-.013*s]*6,(X_,Z_)))
    g.append(fita(quebra((b-a)*.4,(b-a)*.4+A([.16*(-1)**k,-.10,.05-CM[k][2]*.5]),3,.03,Y_,Z_),[.018,.014,.009,.004],(Y_,Z_)));add(f'fx_corre{k}',soma_g(*g),MT,a)
# no alvo: tres raios do ceu, clarao, ondas, marca e faiscas que sobram no chao
BD=[(ALVO,2.15,.085,.16),(ALVO+A([-.26,.10,0]),1.8,.050,.13),(ALVO+A([.24,-.06,0]),1.9,.055,.13)];TA=(F1+5,F1+9,F1+12)
for j,(p,h,w,am) in enumerate(BD):add(f'fx_queda{j}',raio_ceu(h,w,am,10,4 if j==0 else 2,.15),MT,p)
for j in range(3):add(f'fx_estouro{j}',quads((.52,.30,.34)[j],P3),MC,(CEN,BD[1][0]+A([0,0,.16]),BD[2][0]+A([0,0,.16]))[j])
add('fx_onda0',quads(.5,[(X_,Z_)]),MO,CEN);add('fx_ondachao0',quads(.5,[(X_,Y_)]),MO,ALVO);add('fx_ondachao1',quads(.5,[(X_,Y_)]),MO,ALVO)
def estrela(n=7):
    g=[]
    for i in range(n):
        a=2*pi*(i+.3*rng.random())/n;d=A([cos(a),sin(a),0]);e=A([-d[1],d[0],0]);L=rng.uniform(.24,.40);p=quebra(d*.02,d*L,4,.035,e,e*.2);V=[];U=[];F=[]
        for i_,(q_,w_) in enumerate(zip(p,(.030,.026,.020,.013,.004))):V+=[q_-e*w_,q_+e*w_];U+=[(0,i_/4),(1,i_/4)]
        for i_ in range(4):F.append((2*i_,2*i_+1,2*i_+3,2*i_+2))
        g.append((V,F,U))
    return soma_g(*g)
add('fx_marca',estrela(),MT,ALVO+A([0,0,.012]))
for j in range(4):a=2*pi*j/4+.5;p=A([.22*cos(a),.20*sin(a),.015]);add(f'fx_resto{j}',fita(quebra([0,0,0],A([.17*cos(a+1.9),.17*sin(a+1.9),.12]),4,.045,Z_,X_),[.016,.018,.016,.012,.006],(X_,Z_)),MT,ALVO+p)
NB=18
for i in range(NB):add(f'fx_faisca{i:02d}',FAI,MB)
H0=monta_fx((('FX_Raio',('fx_ceu','fx_arco','fx_corre','fx_queda','fx_marca','fx_resto'),MT),('FX_Brilho','fx_brilho',MG),('FX_Clarao',('fx_lampejo','fx_estouro'),MC),('FX_Rastro','fx_rastro',MR),('FX_Onda','fx_onda',MO),('FX_Faisca','fx_faisca',MB)),esc,SHY)
dirs=rng.normal(size=(NB,3));dirs[:,2]=abs(dirs[:,2])*.9+.25;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.7,NB)
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else nada,)*3) for q in H0};fx_escudo(r,H0,clip,f);RZ=lambda a:R.from_rotvec([0,0,a])
    if clip=='Attack':
        qs=Q['Sword'];cl=emax(Q,X,CL_)
        for j,t0 in enumerate(TB):   # raio na espada: 4 quadros, engrossa e afina
            a=f-t0
            if 0<=a<=3:w=(1.,1.35,.7,.35)[a]*(1+.12*j);r[f'fx_ceu{j}']=(PTS[j],RZ(.9*(a//2)),(w,w,1.))
            if 0<=a<=5:r[f'fx_lampejo{j}']=(PTS[j],RZ(.3*a),((.9,1.35,1.1,.7,.4,.15)[a]*(1+.12*j),)*3)
        if TB[0]<=f<=F1+16:   # a lamina fica carregada
            k=(.55+.2*min(sum(f>=t for t in TB),3))*(1+.14*sin(f*2.3))*float(np.interp(f,[F1+4,F1+16],[1,.12]));r['fx_brilho']=(cl,qs,(k,)*3)
            for j in range(4):
                if 30<=f<=F1+3 or (f*3+j*5)%7<(4 if f<F1+6 else 2):e=(.8+.35*((f*7+j*3)%5)/4)*min(1,.5+.25*sum(f>=t for t in TB));r[f'fx_arco{j}']=(cl,qs*R.from_rotvec(D0*(pi*((f+j)%2))),(e,)*3)
        for i in range(4):
            a=f-TR[i+1]
            if -.01<=a<=5.2:e=1 if a<=1.6 else max(1-(a-1.6)/3.6,nada);r[f'fx_rastro{i}']=(RH[i],I,(e,)*3)
        for k in range(NC):   # corre pelo chao: um trecho por quadro, cintila e apaga
            a=f-(F1+1+k)
            if 0<=a<=9 and a not in(5,7):w=(1.,1.5,1.2,1.,.85,0,.7,0,.5,.3)[a];r[f'fx_corre{k}']=(CM[k],I,(1.,1.,1.) if a==0 else (1.+.15*(w-1),1.,w))
        for j,t0 in enumerate(TA):
            a=f-t0;b=(1.,.8,.85)[j]
            if 0<=a<=(8 if j==0 else 5) and a!=3:w=(1.,1.5,1.2,0,1.15,.8,.6,.4,.2)[a];r[f'fx_queda{j}']=(BD[j][0],RZ(1.1*(a//2)),(w,w,1.))
            if 0<=a<=9:r[f'fx_estouro{j}']=(H0[f'fx_estouro{j}'],RZ(.25*a),(b*(.8,1.45,1.6,1.35,1.05,.8,.55,.35,.18,.07)[a],)*3)
        for nm,t0,d,m in(('fx_onda0',F1+5,12.,1.25),('fx_ondachao0',F1+5,14.,1.70),('fx_ondachao1',F1+11,14.,1.35)):
            u=(f-t0)/d
            if 0<=u<1:s_=m*(.18+.82*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(H0[nm]+A([0,0,.016 if nm[-1]=='0' else .022])*(nm!='fx_onda0'),I,(s_,1,s_) if nm=='fx_onda0' else (s_,s_,1))
        a=f-F1-5
        if 0<=a<=24:s_=min(1.15,.45+.35*a)*(1 if a<14 else max(1-(a-14)/11,.05))*(1+.10*sin(f*2.7));r['fx_marca']=(H0['fx_marca'],I,(s_,s_,1))
        for j in range(4):
            if 6<=a<=25 and (a*2+j*3)%7<3:s_=.7+.6*((a*5+j)%4)/3;s_*=1 if a<16 else .65;r[f'fx_resto{j}']=(H0[f'fx_resto{j}'],RZ(2.1*((a+j)%3)),(s_,)*3)
        for i in range(NB):
            q=(f-(F1+5 if i<11 else F1+10))/FPS;life=.34+.18*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*1.25;r[f'fx_faisca{i:02d}']=(CEN*[1,1,.5]+w*q*(1-q*.6)+A([0,0,-1.9])*q*q,swing([0,0,1],w+A([0,0,-3.8])*q),(1.7*(1-q/life),)*3)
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
