# ataque: energia roxa e sementes entram pela boca aberta; ele cospe uma esfera com duas fitas neon; no alvo ela vira uma bocarra de presas que fecha junto com a mordida dele e espirra suco
esc=escudo(SH,SHY)
V0_,V1_=(.32,.04,.95),(.93,.78,1.);M0_,M1_=(.95,.04,.50),(1.,.80,.95);L0_,L1_=(.22,.90,.05),(.90,1.,.62)   # roxo e magenta da lingua, verde das folhas; os neons do fundo da carta
IV=tex('fx_brilho',BRILHO,V0_,V1_);IM=tex('fx_halo',BRILHO,M0_,M1_);IS=tex('fx_clarao',CLARAO,M0_,M1_);IO=tex('fx_onda',ONDA,V0_,V1_);IW=tex('fx_ondav',ONDA,L0_,L1_)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None];FT=(np.exp(-(u_/.30)**2)+.4*np.exp(-(u_/.7)**2))*np.clip((1-abs(u_))/.2,0,1)*(.82+.18*np.sin(v_*2*pi))
IA=tex('fx_fita',FT,M0_,M1_);IB=tex('fx_fitav',FT,L0_,L1_)
# presa: borda forte, miolo translucido, ponta clara
uu,vv=np.meshgrid(np.linspace(0,1,64),np.linspace(0,1,64));pt=(vv**1.6);al=np.clip(.62+.38*pt,0,1)*np.clip(vv/.10,0,1)**.7;px=np.ones((64,64,4));px[...,:3]=A(V0_)+(A((1.,.93,1.))-A(V0_))*(np.clip(.18+.82*pt,0,1)*(.80+.20*np.cos(uu*6*pi)))[...,None];px[...,3]=al;IP=img('fx_presa',px)
MB,MH,MC,MO,MW,MA_,MB_=mat('fx_brilho',IV,st=1.6),mat('fx_halo',IM,st=1.3),mat('fx_clarao',IS,st=1.7),mat('fx_onda',IO,st=1.4),mat('fx_ondav',IW,st=1.3),mat('fx_fita',IA,st=1.6),mat('fx_fitav',IB,st=1.5)
MP=mat('fx_presa',IP,st=1.5);MS=mat('fx_semente',None,(1.,.72,.20),1.5);MJ=mat('fx_suco',None,(.80,.035,.015),1.15);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(21);ALVO=A([0,-2.30,.40]);CH=ALVO*[1,1,0];VOO=9.;NF=9;NG=16;NJ=18
def boca(Q,X,d=0.):   # meio da boca aberta, um pouco para fora dos dentes
    u=A([-.01,-.300-d,.345]);return .5*(X['Head']+Q['Head'].apply(u-H['Head'])+X['Jaw']+Q['Jaw'].apply(u-H['Jaw']))
FQ,FX,_=solve(CL['Attack'][0](FIRE));SAI=boca(FQ,FX,.10);print('esfera sai de',SAI.round(3))
CAM=lambda k:SAI+(ALVO-SAI)*k+A([0,0,.13*sin(pi*k)])
def hel(k,fase):raio=.025+.080*max(sin(pi*min(k*1.05,1)),0)**.8;a=fase+k*3.6*pi;return CAM(k)+A([raio*cos(a),0,raio*sin(a)])
def fita(i,fase,n=6):
    v=[];uv=[];f=[];P0=hel(i/NF,fase)
    for j in range(n+1):
        k=(i+j/n)/NF;p=hel(k,fase);c=CAM(k);d=nz(hel(min(k+.01,1.02),fase)-hel(k-.01,fase));w=nz(cruz3(d,nz(p-c)))*(.030-.010*k);v+=[p-w-P0,p+w-P0];uv+=[(0,j/n),(1,j/n)]
    for j in range(n):f.append((2*j,2*j+1,2*j+3,2*j+2))
    return (v,f,uv),P0
for i in range(NF):
    for nm,m,fs in(('fx_fitaA',MA_,0.),('fx_fitaB',MB_,pi)):g,h=fita(i,fs);add(f'{nm}{i}',g,m,h)
# bocarra: duas coroas de presas curvas com gengiva em aro; a de baixo encaixa nos vaos da de cima
def coroa(sg,n=11,raio=.33,alt=.30,fase=0.):
    v=[];f=[];uv=[]
    for i in range(n):
        a=2*pi*(i+fase)/n;e=A([cos(a),sin(a)*.92,0]);tg=A([-sin(a),cos(a),0]);h=alt*(1.+.22*cos(2*a)+.10*(i%2));k0=len(v);R_=5;L_=5
        for q in range(L_):
            t=q/(L_-1);c=e*(raio-.10*t**1.7)+A([0,0,sg*(-h*t)]);w=.062*(1-t)**.8+.0015
            for j in range(R_+1):b=2*pi*j/R_;v.append(c+(tg*cos(b)+e*.75*sin(b))*w);uv.append(None)
        for q in range(L_-1):
            for j in range(R_):
                x=k0+q*(R_+1)+j;f.append((x,x+1,x+R_+2,x+R_+1))
                U_=[(j/R_,q/(L_-1)),((j+1)/R_,q/(L_-1)),((j+1)/R_,(q+1)/(L_-1)),(j/R_,(q+1)/(L_-1))];UVF.extend(U_)
    return v,f
def malha(sg,fase):
    global UVF;UVF=[];v,f=coroa(sg,fase=fase);return v,f,UVF
def aro(r,w,n=30):   # gengiva: argola em pe
    v=[];f=[];uv=[]
    for i in range(n+1):a=2*pi*i/n;c=A([cos(a)*r,sin(a)*r*.92,0]);v+=[c-A([0,0,w]),c+A([0,0,w])];uv+=[(0,3*i/n),(1,3*i/n)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
def addf(nm,g,m,hd=(0,0,.5)):   # malha com uv por canto de face
    v,f,u=g;bn.append((nm,A(hd,float),[A(x,float) for x in v],f,None,m));UVC[nm]=u
UVC={}
addf('fx_presaA',malha(1,0.),MP,ALVO);addf('fx_presaB',malha(-1,.5),MP,ALVO);add('fx_aroA',aro(.335,.034),MA_,ALVO);add('fx_aroB',aro(.335,.034),MA_,ALVO)
add('fx_carga',quads(.17,P3),MB);add('fx_esfera',quads(.20,P3),MB,SAI);add('fx_halo',quads(.32,P3),MH,SAI);add('fx_clarao0',quads(.30,P3),MC,SAI);add('fx_clarao1',quads(.46,P3),MC,ALVO)
add('fx_onda0',quads(.5,[(X_,Z_)]),MO,SAI);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CH);add('fx_ondav0',quads(.5,[(X_,Y_)]),MW,CH)
_co=[(0,.017),(.0062,.007),(.0085,-.003),(.0050,-.0105),(-.0050,-.0105),(-.0085,-.003),(-.0062,.007)];_n=len(_co)   # semente: gota chata
SE=([[x,0,z] for x,z in _co]+[[0,.0034,-.002],[0,-.0034,-.002]],[(i,(i+1)%_n,_n) for i in range(_n)]+[((i+1)%_n,i,_n+1) for i in range(_n)],None)
GO=([[.013*cos(a)*cos(b),.013*sin(a)*cos(b),.013*sin(b)] for b in(-.6,.6) for a in np.arange(5)*2*pi/5]+[[0,0,.026],[0,0,-.013]],[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)]+[(5+j,5+(j+1)%5,10) for j in range(5)]+[((j+1)%5,j,11) for j in range(5)],None)   # gota
for i in range(NG):add(f'fx_semente{i:02d}',SE,MS)
for i in range(NJ):add(f'fx_suco{i:02d}',GO,MJ)
H0=monta_fx((('FX_Fita','fx_fitaA',MA_),('FX_FitaV','fx_fitaB',MB_),('FX_Presa','fx_presa',MP),('FX_Gengiva','fx_aro',MA_),('FX_Carga','fx_carga',MB),('FX_Esfera','fx_esfera',MB),('FX_Halo','fx_halo',MH),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda0',MO),('FX_Onda2','fx_onda1',MO),('FX_OndaV','fx_ondav',MW),('FX_Semente','fx_semente',MS),('FX_Suco','fx_suco',MJ)),esc,SHY)
_pr=bpy.data.objects['FX_Presa'].data;_l=_pr.uv_layers.new(name='UVMap')
for i,q in enumerate(UVC['fx_presaA']+UVC['fx_presaB']):_l.data[i].uv=q
dirs=rng.normal(size=(NJ,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.2;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.5,NJ)
rx=lambda x,y,z:R.from_rotvec([x,0,0])*R.from_rotvec([0,y,0])*R.from_rotvec([0,0,z])
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        if 10<=f<FIRE:   # carga dentro da boca
            c=boca(Q,X);k=(f-9)/(FIRE-10);r['fx_carga']=(c,R.from_rotvec([0,f*.3,0]),t3((.35+1.25*k)*(1+.10*sin(f*2.2))))
            for i in range(NG):
                u=(f-10)/9.-i/NG*1.75
                if 0<u<1:a=i*2.4+u*5.;d=.50*(1-u)**1.2+.02;r[f'fx_semente{i:02d}']=(c+A([d*cos(a),-.30*(1-u),d*sin(a)*.8]),rx(f*.5,i,0),t3(2.2*min(1,u*5,(1-u)*5)))
        t=f-FIRE;h=min(max(t,0)/VOO,1)
        if t>=0:
            if t<VOO:e=.80+.40*h+.08*sin(f*2.4);r['fx_esfera']=(CAM(h),R.from_rotvec([0,f*.5,0]),t3(e));r['fx_halo']=(CAM(h),R.from_rotvec([0,-f*.4,0]),t3(e*(1 if t else .6)))
            for i in range(NF):
                a=h*NF-i;fim=12+i*1.1
                if a>0 and t<fim+7:e=min(1,a)*(1 if t<fim else max(1-(t-fim)/7,.0001));r[f'fx_fitaA{i}']=(H0[f'fx_fitaA{i}'],I,t3(e));r[f'fx_fitaB{i}']=(H0[f'fx_fitaB{i}'],I,t3(e))
            if t<=6:r['fx_clarao0']=(SAI,R.from_rotvec([0,.25*t,0]),t3([1.0,1.3,1.05,.8,.5,.28,.1][t]))
            u=t/9.
            if 0<=u<1:s_=.80*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r['fx_onda0']=(SAI,I,(s_,1,s_))
        b=f-BITE;g0=FIRE+VOO   # a bocarra nasce no q46 e fecha no q53
        if g0<=f<=BITE+14:
            k=(f-g0+1)/5.;e=min(1,k);e=1.12*e*(2-e) if k<1 else 1.12-.12*min(1,(k-1)/.6);ab=.10+.30*min(1,k)**.7
            if b>=-2:ab=(.30,.15,.012)[int(b)+2] if b<=0 else .012+.022*np.exp(-b/2.)*sin(b*2.4)
            gi=.10*(f-g0)*np.exp(-max(b+2,0)/3) if b<-2 else .10*(BITE-2-g0)
            if b>5:q=(b-5)/9.;e*=max(1-q**1.5,.0001);ab*=max(1-q,0)
            G_=R.from_rotvec([0,0,gi]);r['fx_presaA']=(ALVO+A([0,0,.15+ab]),G_,t3(e));r['fx_presaB']=(ALVO+A([0,0,-.15-ab]),G_,t3(e));r['fx_aroA']=(ALVO+A([0,0,.155+ab]),G_,t3(e));r['fx_aroB']=(ALVO+A([0,0,-.155-ab]),G_,t3(e))
        if 0<=b<=9:r['fx_clarao1']=(ALVO,R.from_rotvec([0,.25*b,0]),t3([1.2,1.65,1.45,1.15,.9,.66,.45,.28,.15,.06][int(b)]))
        for nm,p,t0,g,d in(('fx_onda1',CH+A([0,0,.012]),0,1.75,15),('fx_ondav0',CH+A([0,0,.018]),4,1.35,15)):
            u=(b-t0)/d
            if 0<=u<1:s_=g*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(p,I,(s_,s_,1))
        if b>=0:   # suco e sementes espirram para os lados
            for i in range(NJ):
                q=b/FPS;life=.46+.26*(i%5)/4;a=i*2.4;w=A([cos(a)*(1.0+.5*(i%3)/2),sin(a)*(1.0+.5*(i%3)/2),1.3+.9*((i*7)%5)/4])
                if q<life:p=ALVO+A([cos(a)*.10,sin(a)*.10,0])+w*q+A([0,0,-2.6])*q*q;p[2]=max(p[2],.012);r[f'fx_suco{i:02d}']=(p,swing([0,0,1],w+A([0,0,-5.2])*q+1e-6),t3(2.7*min(1,.5+q*12)*(1-(q/life)**2)))
            for i in range(NG):
                q=b/FPS;life=.36+.24*(i%4)/3;a=i*2.4+1.1;w=A([cos(a)*1.5,sin(a)*1.5,1.0+.9*((i*5)%7)/6])
                if q<life:p=ALVO+A([cos(a)*.12,sin(a)*.12,.02])+w*q+A([0,0,-2.4])*q*q;p[2]=max(p[2],.012);r[f'fx_semente{i:02d}']=(p,rx(f*.7,i,f*.3),t3(2.3*(1-(q/life)**2)))
    if clip in('Damage','Destroy'):   # suco no golpe, ate o q13
        c=A([.02,-.34,.52])
        for i in range(12):
            q=(f-1)/FPS;life=.24+.16*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.7]*spd[i]*.95;r[f'fx_suco{i:02d}']=(c+w*q*(1-q*.6)+A([0,0,-1.4])*q*q,swing([0,0,1],w+A([0,0,-2.8])*q),t3(1.7*(1-(q/life)**2)))
    return r
FXC={}
def fx(clip,f,Q,X):
    '''efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario'''
    if clip not in FXC:
        N=CL[clip][1];L=[]
        for g in range(N+1):q=solve(CL[clip][0](g),g,N);L.append(fx_cru(clip,g,q[0],q[1]))
        for b in L[0]:
            if b=='fx_shield':continue
            vis=[g for g in range(N+1) if max(L[g][b][2])>.0002]
            for g in range(N+1):
                if vis and max(L[g][b][2])<=.0002:v=L[min(vis,key=lambda k:abs(k-g))][b];L[g][b]=(v[0],v[1],L[g][b][2])
        # uma peca que some e volta em outro lugar no mesmo clipe: troca de lugar no meio do tempo escondido, ja coberto acima
        FXC[clip]=L
    return FXC[clip][f]
