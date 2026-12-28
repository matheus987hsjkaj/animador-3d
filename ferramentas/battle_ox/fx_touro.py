# Axe Crusher: brilho no fio, rastro do golpe, batida no chao, rachadura de brasa que corre ate o alvo com uma lamina de energia, pedras e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.95,.20,.02),(1.,.93,.62)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR=tex('fx_rastro',(.9*np.exp(-((u_-.72)/.16)**2)+.50*np.clip((u_+1)/1.7,0,1)**1.6)*np.clip((1-u_)/.10,0,1)*np.clip(v_/.9,0,1)**.8,C0,C1)
IL=tex('fx_lamina',(.95*np.exp(-((u_-.62)/.20)**2)+.42*np.clip((u_+1)/1.6,0,1)**1.3)*np.clip((1-u_)/.14,0,1)*np.clip(v_/.06,0,1)*np.clip((1-v_)/.45,0,1),C0,C1)
IF=tex('fx_racha',(np.exp(-(u_/.20)**2)+.45*np.exp(-(u_/.55)**2)*(.75+.25*np.sin(v_*37)))*np.clip((1-abs(u_))/.2,0,1),C0,C1)
MG,MC,MO,MR,ML,MF=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.15),mat('fx_rastro',IR,st=1.35),mat('fx_lamina',IL,st=1.4),mat('fx_racha',IF,st=1.5)
MB=mat('fx_brasa',None,(1.,.52,.12),2.2);MP=mat('fx_pedra',None,(.13,.095,.075),1.);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def emax(Q,X,p):return X['Axe']+Q['Axe'].apply(p-H['Axe'])
FQ,FX,_=solve(ATK(FIRE));_v=emax(FQ,FX,AX);PI_=_v[_v[:,2]<_v[:,2].min()+.02].mean(0)*[1,1,0];print('batida em',PI_.round(3))
ALVO=A([0,-2.30,0]);NR=8;rng=np.random.default_rng(9)
# rastro: tira entre a ponta de cima e a de baixo do fio, no caminho real do machado
FORA=PONTA;DENT=FIO*.45+FIOB*.55;TR=[30.2,32.2,33.2,34.0,34.8,36.0]
def rastro(a,b,n=7):
    v=[];uv=[];f=[]
    for i in range(n+1):
        t=a+(b-a)*i/n;Q,X,_=solve(ATK(t));k=(t-TR[0])/(TR[-1]-TR[0]);v+=[emax(Q,X,DENT),emax(Q,X,FORA)];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    h=(v[-1]+v[-2])/2;return ([x-h for x in v],f,uv),h
RH=[]
for i in range(5):g,h=rastro(TR[i],TR[i+1]);RH.append(h);add(f'fx_rastro{i}',g,MR,h)
# rachadura: 8 trechos em zigue-zague no chao, da batida ate o alvo
PT=[PI_]+[PI_+(ALVO-PI_)*k/NR+A([rng.uniform(.03,.065)*(-1)**k,0,0])*(0 if k==NR else 1) for k in range(1,NR+1)]
def trecho(a,b,w0,w1,z):
    m=(a+b)/2+A([rng.uniform(-.03,.03),0,0]);p=[a,m,b];w=[w0,(w0+w1)/2*1.25,w1];v=[];uv=[];f=[]
    for i in range(3):d=nz(A([-(b-a)[1],(b-a)[0],0]));v+=[p[i]-d*w[i],p[i]+d*w[i]];uv+=[(0,i/2),(1,i/2)]
    for i in range(2):f.append((2*i,2*i+1,2*i+3,2*i+2))
    for sg in(-1,1):   # galho
        q=m;d=nz(A([sg*.9,-.55-.3*rng.random(),0]));L=rng.uniform(.07,.14);n=A([-d[1],d[0],0])*w0*.55;k=len(v);v+=[q-n,q+n,q+d*L+n*.1,q+d*L-n*.1];uv+=[(0,0),(1,0),(1,1),(0,1)];f.append((k,k+1,k+2,k+3))
    return ([x-a+A([0,0,z]) for x in v],f,uv)
for i in range(NR):add(f'fx_racha{i}',trecho(PT[i],PT[i+1],.050,.050 if i<NR-1 else .02,.010+.0006*i),MF,PT[i])
# lamina de energia: tres crescentes em leque
def cres(Rr,w,n=12):
    v=[];uv=[];f=[]
    for i in range(n+1):
        k=i/n;a=np.radians(-2+118*k);r1=Rr;r0=Rr-w*np.sin(pi*(.16+.84*k))**.8-.004;c=A([0,Rr*.35,0]);v+=[c+[0,-r0*np.cos(a),r0*np.sin(a)],c+[0,-r1*np.cos(a),r1*np.sin(a)]];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
def gira(g,ang):q=R.from_rotvec([0,0,np.radians(ang)]);return [q.apply(x) for x in g[0]],g[1],g[2]
_c=[gira(cres(.42*s,.20*s),a) for a,s in((0,1.),(24,.86),(-24,.86))];V=[];Fc=[];U=[]
for g in _c:k=len(V);V+=list(g[0]);Fc+=[tuple(j+k for j in q) for q in g[1]];U+=list(g[2])
add('fx_lamina',(V,Fc,U),ML,PI_)
add('fx_carga',quads(.17,P3),MG,(0,0,.5));add('fx_clarao0',quads(.34,P3),MC,PI_);add('fx_clarao1',quads(.30,P3),MC,ALVO)
for i in range(4):add(f'fx_onda{i}',quads(.5,[(X_,Y_)]),MO,PI_ if i<2 else ALVO)
NB,NP=14,14
for i in range(NB):add(f'fx_brasa{i:02d}',FAI,MB)
def pedra():
    p=rng.normal(size=(6,3));p/=np.linalg.norm(p,axis=1)[:,None];p=A([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])*.020*rng.uniform(.6,1.25,(6,1))+p*.004;return list(p),[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],None
for i in range(NP):add(f'fx_pedra{i:02d}',pedra(),MP)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Racha','fx_racha',MF),('FX_Lamina','fx_lamina',ML),('FX_Carga','fx_carga',MG),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Brasa','fx_brasa',MB),('FX_Pedra','fx_pedra',MP)),esc,SHY)
dirs=rng.normal(size=(NB,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.25;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.7,NB)
VEL=4;T1=FIRE+NR/VEL*4+2   # a rachadura chega ao alvo em 10 quadros
HEAD=lambda t:np.clip((t-FIRE)/10.,0,1)
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        if 13<=f<=FIRE-1:   # o fio acende enquanto o machado sobe
            k=min(1,(f-12)/14);p=emax(Q,X,FIO*.7+FIOB*.3);r['fx_carga']=(p,R.from_rotvec([0,0,f*.35]),((.30+.80*k)*(1+.10*sin(f*2.1)),)*3)
            for i in range(NB):   # brasas sobem do chao ate a lamina
                u=((f-13)/11.+i/NB*1.9)%1.;a=i*2.4;s=A([.42*np.cos(a),.42*np.sin(a)-.05,.02]);q=s*(1-u*u)+p*u*u+A([0,0,.10*np.sin(pi*u)])
                if f>13 and f<FIRE-4 and 1/11.<=u<=1-1/11.:r[f'fx_brasa{i:02d}']=(q,swing([0,0,1],p-s),(.75*np.sin(pi*min(u*1.02,1))+.0001,)*3)
        for i in range(5):
            t0=TR[i+1];a=f-t0
            if -.01<=a<=5.5:e=1 if a<=1.8 else max(1-(a-1.8)/3.7,.0001);r[f'fx_rastro{i}']=(RH[i],I,(e,)*3)
        h=HEAD(f)
        if f>=FIRE:
            t=f-FIRE
            for i in range(NR):
                a=h*NR-i
                if a>0:
                    ab=min(1,a);fim=FIRE+22+i*1.2;w=(1.25-.25*min(1,(f-FIRE)/6)) if f<fim else max(1-(f-fim)/10,.0001);w*=1+.08*sin(f*1.7+i)
                    if f<fim+10:r[f'fx_racha{i}']=(H0[f'fx_racha{i}'],I,(w,ab if f<fim else 1,1)) if w>.001 else r[f'fx_racha{i}']
            if t<=11:
                p=PI_+(ALVO-PI_)*h;e=(.55+.55*h) if t<=10 else .5;r['fx_lamina']=(p,I,(e,e,e*(1 if t else .6)))
            if t<=8:r['fx_clarao0']=(PI_+A([0,0,.05]),R.from_rotvec([0,0,.3*t]),([1.15,1.4,1.2,.95,.7,.48,.3,.16,.06][t],)*3)
            t1=f-FIRE-10
            if 0<=t1<=9:r['fx_clarao1']=(ALVO+A([0,0,.10]),R.from_rotvec([0,0,.3*t1]),([1.2,1.6,1.5,1.2,.9,.65,.45,.28,.15,.05][t1],)*3)
            for i,(c,t0,g,d) in enumerate(((PI_,0,1.15,11),(PI_,4,.75,10),(ALVO,10,1.35,13),(ALVO,14,.85,11))):
                u=(f-FIRE-t0)/d
                if 0<=u<1:s_=g*(.18+.82*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[f'fx_onda{i}']=(c+A([0,0,.016+.003*i]),I,(s_,s_,1))
            for i in range(NB):
                c,t0=(PI_,0) if i<7 else (ALVO,10);q=(f-FIRE-t0)/FPS;life=.36+.16*(i%4)/3
                if 0<=q<life:w=dirs[i]*spd[i]*[1.2,.8,1.5];r[f'fx_brasa{i:02d}']=(c+A([0,0,.03])+w*q*(1-q*.6)+A([0,0,-2.6])*q*q,swing([0,0,1],w+A([0,0,-5.2])*q),(1.5*(1-q/life),)*3)
            for i in range(NP):   # pedras saltam quando a rachadura passa
                k=i/(NP-1);c=PI_+(ALVO-PI_)*k;q=(f-FIRE-10*k)/FPS;vz=1.25+.55*((i*7)%5)/4;vx=(.35+.25*((i*3)%4)/3)*(-1)**i;zz=.015+vz*q-3.4*q*q;life=.55+.08*(i%3)
                if 0<=q<life:e=1 if q<life-.14 else (life-q)/.14;r[f'fx_pedra{i:02d}']=(c+A([vx*q+.03*(-1)**i,-.25*q,max(zz,.012)]),R.from_rotvec(A([5.,3.*(-1)**i,2.])*min(q,.5)*2),(max(1.35*e*(1 if i%3 else 1.5),.0001),)*3)
    if clip in('Damage','Destroy'):
        c=A([.02,-.14,.66])
        for i in range(NB):
            q=(f-1)/FPS;life=.24+.13*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.9;r[f'fx_brasa{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),(1.1*(1-q/life),)*3)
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
