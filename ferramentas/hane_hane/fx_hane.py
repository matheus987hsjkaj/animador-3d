# ataque: penas roxas e vermelhas entram na lamina; o machado desce deixando rastro e solta tres laminas de luz em leque; no alvo elas cruzam e abrem um redemoinho de penas (hane = pena)
esc=escudo(SH,SHY)
V0_,V1_=(.34,.05,.95),(.95,.82,1.);M0_,M1_=(1.,.04,.26),(1.,.72,.72);W0_,W1_=(.42,.62,1.),(.95,1.,1.)   # roxo das penas, vermelho da gola, azul claro do fio do machado
IV=tex('fx_brilho',BRILHO,V0_,V1_);IS=tex('fx_clarao',CLARAO,V0_,V1_);IO=tex('fx_onda',ONDA,V0_,V1_)
def pena_img(nme,c0,c1):   # pena: contorno em folha, nervura escura e barbas inclinadas
    vv,uu=np.mgrid[0:128,0:48];y=vv/127.;x=uu/23.5-1;w=(.10+.86*np.sin(pi*np.clip(y*1.02,0,1)**.62)**.8)*np.clip((1.-y)/.10,0,1)**.5;w=np.where(y<.14,.07,w);d=abs(x)/np.maximum(w,.02);a=np.clip((1.05-d)/.22,0,1)
    barb=.72+.28*np.cos((y*22-abs(x)*4.5)*2*pi/1.6);nerv=np.exp(-(x/.07)**2);k=np.clip(barb*(1-.35*d)*(1-.6*nerv)+.12,0,1);p=np.ones((128,48,4));p[...,:3]=A(c0)*(.35+.65*k[...,None])+(A(c1)-A(c0))*(k[...,None]**3)*.55;p[...,3]=a;return img(nme,p)
IPR=pena_img('fx_penaroxa',(.44,.10,.92),(.95,.80,1.));IPV=pena_img('fx_penaverm',(.95,.03,.18),(1.,.62,.55))
u_=np.linspace(0,1,64)[None];v_=np.linspace(-1,1,128)[:,None];fio=np.exp(-((u_-.90)/.055)**2);cor=.62*np.clip(u_/.9,0,1)**2.2*(u_<.93);LA=np.clip(fio+cor,0,1)*np.clip((1-abs(v_))/.25,0,1)**.6*(.88+.12*np.cos(u_*26+v_*3));IL=tex('fx_lamina',LA,V0_,(.97,.95,1.))
RA=(.25*np.clip(u_/.15,0,1)*(u_<.94)+.75*np.clip(u_,0,1)**2.5*np.clip((1-u_)/.06,0,1))*np.clip((v_+1)/1.1,0,1)**.8;IR=tex('fx_rastro',RA,W0_,W1_)
FT=(np.exp(-((u_*2-1)/.34)**2)+.35*np.exp(-((u_*2-1)/.75)**2)*np.clip((1-abs(u_*2-1))/.2,0,1))*np.clip((1-abs(v_))/.18,0,1);IVT=tex('fx_vento',FT*.85,V0_,V1_)
MB,MC,MO=mat('fx_brilho',IV,st=1.5),mat('fx_clarao',IS,st=1.7),mat('fx_onda',IO,st=1.4);ML,MR,MV=mat('fx_lamina',IL,st=1.9),mat('fx_rastro',IR,st=1.4),mat('fx_vento',IVT,st=1.3);MPR,MPV=mat('fx_penaroxa',IPR,st=1.15),mat('fx_penaverm',IPV,st=1.15)
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];ALVO=A([0,-2.30,.42]);CH=ALVO*[1,1,0];VOO=8.;BATE=FIRE+int(VOO);NL=3;NP=20;NR=8;NW=2
LAM=co[dm=='Axe'];LAM=LAM[(LAM-H['Axe'])@BD>.10];PM=LAM.mean(0);FI=LAM[((LAM-H['Axe'])@BD)>np.percentile((LAM-H['Axe'])@BD,75)];t_=(FI-H['Axe'])@UX;PTA=FI[t_.argmax()];FIO=FI.mean(0)   # meio da lamina, ponta de cima e meio do fio
na=lambda Q,X,p:X['Axe']+Q['Axe'].apply(p-H['Axe'])
def arco(raio,ab,larg,n=16):   # lua crescente no plano YZ, barriga para a frente (-y)
    v=[];uv=[];f=[]
    for i in range(n+1):
        k=i/n*2-1;a=k*ab;w=larg*(1-abs(k)**2.2)+.004;e=A([0,-cos(a),sin(a)]);v+=[e*(raio-w)+[0,raio*.55+w*.0,0],e*raio+[0,raio*.55,0]];uv+=[(0,i/n),(1,i/n)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
def folha(c=.115,l=.021):   # pena curva, ao longo de z
    v=[];uv=[];f=[];m=4
    for j in range(m+1):q=j/m;z=(q-.5)*c;y=.020*(4*(q-.5)**2-.5);v+=[[-l,y,z],[l,y,z]];uv+=[(0,q),(1,q)]
    for j in range(m):f.append((2*j,2*j+1,2*j+3,2*j+2))
    return v,f,uv
def helice(fase,r0=.17,r1=.36,h=.95,vol=1.6,n=30,w=.072):
    v=[];uv=[];f=[]
    for i in range(n+1):q=i/n;a=fase+q*vol*2*pi;r=r0+(r1-r0)*q;c=A([r*cos(a),r*sin(a),h*q]);v+=[c-A([0,0,w]),c+A([0,0,w])];uv+=[(0,q),(1,q)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
for i in range(NL):add(f'fx_lamina{i}',arco(.40,1.25,.17),ML,(0,-1.2,.45))
# rastro: fita entre o fio e o cabo, ao longo do golpe de verdade
G0_,G1_=FIRE-6.,FIRE+1.5;PR=[]
for t in np.linspace(G0_,G1_,NR*4+1):q=solve(CL['Attack'][0](t));PR.append((na(q[0],q[1],PM+UX*.10-BD*.02),na(q[0],q[1],FIO*.35+PTA*.65)))
for i in range(NR):
    s_=PR[i*4:i*4+5];hd=(s_[2][0]+s_[2][1])/2;v=[];uv=[]
    for j,(a,b) in enumerate(s_):v+=[a-hd,b-hd];uv+=[(0,(i*4+j)/(NR*4)),(1,(i*4+j)/(NR*4))]
    add(f'fx_rastro{i}',(v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(4)],uv),MR,hd)
for i in range(NP):add(f'fx_penaR{i:02d}',folha(),MPR)
for i in range(NP//2):add(f'fx_penaV{i:02d}',folha(.095,.017),MPV)
for i in range(NW):add(f'fx_vento{i}',helice(i*pi),MV,CH)
add('fx_carga',quads(.20,P3),MB);add('fx_clarao0',quads(.26,P3),MC);add('fx_clarao1',quads(.46,P3),MC,ALVO)
_c=quads(.5,[(X_,Z_)]);add('fx_corte0',_c,MC,ALVO);add('fx_corte1',_c,MC,ALVO)
add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CH);add('fx_onda0',quads(.5,[(X_,Y_)]),MO,(0,-.9,.01))
H0=monta_fx((('FX_Lamina','fx_lamina',ML),('FX_Rastro','fx_rastro',MR),('FX_PenaRoxa','fx_penaR',MPR),('FX_PenaVerm','fx_penaV',MPV),('FX_Vento','fx_vento',MV),('FX_Carga','fx_carga',MB),('FX_Clarao','fx_clarao',MC),('FX_Corte','fx_corte',MC),('FX_Onda','fx_onda',MO)),esc,SHY)
rng=np.random.default_rng(17);NT=NP+NP//2;NOM=[f'fx_penaR{i:02d}' for i in range(NP)]+[f'fx_penaV{i:02d}' for i in range(NP//2)];DR=rng.normal(size=(NT,3));DR/=np.linalg.norm(DR,axis=1)[:,None];SP_=rng.uniform(.75,1.35,NT);FS=rng.uniform(0,2*pi,NT)
rx=lambda x,y,z:R.from_rotvec([x,0,0])*R.from_rotvec([0,y,0])*R.from_rotvec([0,0,z])
_q=solve(CL['Attack'][0](FIRE));SAI=na(_q[0],_q[1],FIO);SAI=A([SAI[0],SAI[1]-.05,max(SAI[2],.42)]);print('lamina de luz sai de',SAI.round(3))
CAM=lambda k:SAI+(ALVO-SAI)*k
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        if 10<=f<FIRE:   # penas entram na lamina, que acende
            c=na(Q,X,PM);k=(f-9)/(FIRE-10);r['fx_carga']=(c,R.from_rotvec([0,f*.25,0]),t3((.25+.95*k)*(1+.08*sin(f*2.1))))
            for i in range(NT):
                u=(f-10)/11.-(i*7%NT)/NT*1.25
                if 0<u<1:a=FS[i]+u*4.6;d=.62*(1-u)**1.1+.02;p=c+A([d*cos(a),-.25*(1-u)*SP_[i],d*sin(a)*.8]);p[2]=max(p[2],.03);r[NOM[i]]=(p,rx(FS[i]+f*.20,a,f*.25),t3(1.15*min(1,u*5,(1-u)*4)))
        for i in range(NR):   # rastro do golpe
            q=(f-(G0_+(i+.6)/NR*(G1_-G0_)))
            if 0<=q<8 and f<=FIRE+2:r[f'fx_rastro{i}']=(H0[f'fx_rastro{i}'],I,t3(1 if f<FIRE+2 else .7))
        t=f-FIRE;h=min(max(t,0)/VOO,1)
        if 0<=t<=VOO:   # tres laminas em leque
            for i in range(NL):
                rl=(0,-1,1)[i];e=(.62+.50*h)*(1 if i==0 else .80)*(.55 if t==0 else 1);r[f'fx_lamina{i}']=(CAM(h)+A([rl*.16*sin(pi*h*.9),.10*abs(rl),0]),R.from_rotvec([0,rl*.62+.0*h,0]),(e,e,e))
        if 0<=t<=6:c=na(Q,X,FIO);c[2]=max(c[2],.06);r['fx_clarao0']=(c,R.from_rotvec([0,.25*t,0]),t3([1.1,1.5,1.2,.85,.5,.28,.1][t]))
        if 0<=t<VOO+16:   # penas acompanham as laminas e depois sobem no redemoinho
            for i in range(NT):
                b=f-BATE-(i%4)*.6
                if b<0:
                    k=np.clip((t-(i%5)*.45)/VOO,0,1)
                    if t-(i%5)*.45>0:a=FS[i]+t*.75;d=.09+.20*k;p=CAM(k)+A([d*cos(a),.10*(i%3)+.04,d*sin(a)]);r[NOM[i]]=(p,rx(-pi/2+.4*sin(a),0,a*.8),t3(1.25*min(1,t/2)))
        for i in range(NT):
            b=f-BATE-(i%4)*.6;life=24+(i%5)*2.2
            if 0<=b<life:u=b/life;a=FS[i]+VOO*.75+b*(.62-.012*b)*1.0;d=.12+.34*min(1,b/7.)*(1-.25*u)*(.7+.4*(i%3)/2);z=.10+.95*SP_[i]*.8*u**.8+.10*sin(FS[i]);p=CH+A([d*cos(a),d*sin(a),max(z+.30*(1-min(1,b/5.)),.03)]);r[NOM[i]]=(p,R.from_rotvec([0,0,a+pi/2])*rx(.5*sin(b*.5+FS[i]),.9+.3*sin(b*.35),0),t3(1.45*min(1,(life-b)/8.)))
        b=f-BATE
        if 0<=b<=26:
            for i in range(NW):
                q=b-1-i*2
                if 0<=q<22:e=min(1,(q+1)/5.);e=e*(2-e);s_=e*(1 if q<14 else max(1-((q-14)/8.),.001));r[f'fx_vento{i}']=(CH+A([0,0,.02]),R.from_rotvec([0,0,q*.55]),(s_*(.75+.02*q),s_*(.75+.02*q),max(s_,.0001)*(.85+.012*q)))
        if 0<=b<=8:r['fx_clarao1']=(ALVO,R.from_rotvec([0,.25*b,0]),t3([1.2,1.6,1.4,1.1,.85,.6,.4,.22,.1][int(b)]))
        for i,(ang,t0) in enumerate(((.80,0),(-.80,3))):   # os dois cortes cruzados
            q=b-t0
            if 0<=q<=7:l=[1.2,2.5,2.7,2.7,2.5,2.0,1.2,.4][int(q)];g=[.5,.42,.32,.24,.17,.12,.07,.03][int(q)];r[f'fx_corte{i}']=(ALVO+A([0,-.03-.02*i,0]),R.from_rotvec([0,ang,0]),(l*.62,1,g))
        u=b/15.
        if 0<=u<1:s_=1.8*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r['fx_onda1']=(CH+A([0,0,.012]),I,(s_,s_,1))
        u=t/11.
        if 0<=u<1:c=na(Q,X,FIO);s_=.85*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r['fx_onda0']=(A([_q[1]['Axe'][0],SAI[1]+.12,.012]),I,(s_,s_,1))
    if clip in('Damage','Destroy'):   # penas soltas no golpe, ate o q16
        c=A([-.08,-.12,.60])
        for i in range(12):
            j=(i if i%2 else NP+i//2);q=(f-1)/FPS;life=.32+.16*(i%4)/3
            if 0<=q<life:w=DR[i]*[1,.8,.8]*SP_[i]*1.05+A([0,-.25,.35]);r[NOM[j]]=(c+w*q*(1-q*.8)+A([0,0,-.9])*q*q,rx(FS[i]+q*7,q*9,FS[i]),t3(1.05*min(1,(life-q)/life*2.2)))
    return r
FXC={}
def fx(clip,f,Q,X):
    '''efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario'''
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
