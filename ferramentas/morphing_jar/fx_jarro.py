# ataque: energia roxa (os raios do fundo da carta) enche o pote; ele voa com um rastro, e a explosao no meio dos inimigos solta raios, ondas, fumaca e cacos de barro
import bmesh
esc=escudo(SH,SHY)
V0_,V1_=(.40,.05,.95),(.95,.82,1.);M0_,M1_=(.95,.06,.62),(1.,.84,.95);T0_,T1_=(.02,.55,.62),(.75,1.,.98)   # roxo e magenta da carta, turquesa do barro
IV=tex('fx_brilho',BRILHO,V0_,V1_);IS=tex('fx_clarao',CLARAO,M0_,M1_);IO=tex('fx_onda',ONDA,V0_,V1_);IW=tex('fx_ondat',ONDA,T0_,T1_)
y2,x2=np.mgrid[0:128,0:128]/63.5-1;r2=np.hypot(x2,y2);a2=np.arctan2(y2,x2);nv=.5+.25*np.sin(4.2*x2+2.1*np.sin(3.1*y2+.7))+.25*np.sin(4.6*y2-1.8*np.sin(3.4*x2+1.9))
fp=np.ones((128,128,4));fp[...,:3]=A((.070,.025,.120))+(A((.30,.15,.42))-A((.070,.025,.120)))*np.clip(.55*nv+.35*(1-r2),0,1)[...,None];fp[...,3]=np.clip(1-(r2/(.84+.07*np.sin(3*a2+1)+.05*np.sin(5*a2)))**2,0,1)**1.25*(.55+.35*nv);IF=img('fx_fumo',fp)
q2=np.clip(1-r2/(.86+.07*np.sin(3*a2+1)+.05*np.sin(5*a2)),0,1);cl=np.clip(q2*1.55*(.62+.55*nv),0,1);bp_=np.ones((128,128,4))   # fogo roxo: borda violeta, corpo magenta, miolo quase branco
for i_ in range(3):bp_[...,i_]=np.interp(cl,[0,.18,.42,.70,.95],[c_[i_] for c_ in((.16,.0,.50),(.42,.02,.80),(.95,.10,.62),(1.,.50,.72),(1.,.95,.92))])
bp_[...,3]=np.clip(cl*3.2,0,1)**1.2;IB=img('fx_bola',bp_)
IN_=tex('fx_nucleo',BRILHO,(1.,.30,.78),(1.,.97,1.))
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,64)[:,None];FT=(np.exp(-(u_/.26)**2)+.38*np.exp(-(u_/.7)**2))*np.clip((1-abs(u_))/.2,0,1)*(.86+.14*np.sin(v_*2*pi))
IR_=tex('fx_raio',FT,V0_,(1.,.95,1.));IT=tex('fx_rastro',FT,T0_,T1_)
MB,MBO,MC,MO,MW,MR,MT=mat('fx_brilho',IV,st=1.6),mat('fx_bola',IB,st=1.35),mat('fx_clarao',IS,st=1.8),mat('fx_onda',IO,st=1.4),mat('fx_ondat',IW,st=1.4),mat('fx_raio',IR_,st=2.2),mat('fx_rastro',IT,st=1.4)
MF=mat('fx_fumo',IF,st=.85);MN_=mat('fx_nucleo',IN_,st=2.)
MK=mat('fx_caco',None,(.015,.24,.27),1.1);MS=mat('fx_faisca',None,(1.,.22,.85),2.);P3_=[(X_,Z_),(X_,Y_),(Y_,Z_)]
rng=np.random.default_rng(37);ALVO=A([0,-2.18,.50]);CH=ALVO*[1,1,0];NR=6;NT=8;NE=9;NC=22;NF=8;NS=14
def boca(Q,X,d=0.):return .5*(X['Teeth']+X['Jaw'])+Q['Face'].apply(VB*(.10+d)+EB*(.03+d*.2))   # entre as duas fileiras de dentes
def tira(pts,w,vira=(0,0,1)):   # duas fitas cruzadas ao longo de uma linha
    v=[];f=[];uv=[];pts=[A(p,float) for p in pts];m=len(pts)
    for c in range(2):
        k0=len(v)
        for i,p in enumerate(pts):
            d=nz(pts[min(i+1,m-1)]-pts[max(i-1,0)]);a=nz(cruz3(d,A(vira,float)+1e-4));a=nz(cruz3(d,a)) if c else a;l=w*(1-.75*(i/(m-1))**2);v+=[p-a*l,p+a*l]
        for i in range(m-1):
            q=(k0+2*i,k0+2*i+1,k0+2*i+3,k0+2*i+2);f.append(q);t0,t1=i/(m-1),(i+1)/(m-1);uv+=[(0,t0),(1,t0),(1,t1),(0,t1)]
    return v,f,uv
def zigue(L,amp,k,s):   # raio: linha quebrada ao longo de +z
    g=np.random.default_rng(s);t=np.linspace(0,1,k);o_=g.uniform(-1,1,(k,2))*amp;o_[0]=0;return [A([o_[i,0],o_[i,1],L*t[i]]) for i in range(k)]
add('fx_carga',quads(.17,P3_),MB)
for i in range(NR):add(f'fx_raioA{i}',tira(zigue(.34,.045,6,50+i),.011),MR)
CAM_=[solve(CL['Attack'][0](SAL+k/4))[1]['Hips'] for k in range(4*(FIRE-SAL)+1)]
CAM=lambda k:A([np.interp(k*(len(CAM_)-1),range(len(CAM_)),[p[i] for p in CAM_]) for i in range(3)])+A([0,0,.05])
def hel(k,fs):r_=.31-.08*k;a=fs+k*2.6*pi;return CAM(k)+A([r_*cos(a),0,r_*sin(a)*.8])
def rastro(i,fs,n=5):
    v=[];uv=[];f=[];P0=hel(i/NT,fs)
    for j in range(n+1):
        k=(i+j/n)/NT;p=hel(k,fs);d=nz(hel(min(k+.02,1),fs)-hel(max(k-.02,0),fs));w=nz(cruz3(d,nz(p-CAM(k))))*(.022+.050*k);v+=[p-w-P0,p+w-P0];uv+=[(0,j/n),(1,j/n)]
    for j in range(n):f.append((2*j,2*j+1,2*j+3,2*j+2))
    return (v,f,uv),P0
for i in range(NT):
    for nm,m,fs in(('fx_rastroA',MR,.6),('fx_rastroB',MT,.6+pi)):g,h=rastro(i,fs);add(f'{nm}{i}',g,m,h)
add('fx_clarao0',quads(.72,P3_),MC,ALVO);add('fx_halo',quads(.95,P3_),MB,ALVO);add('fx_nucleo',quads(.62,P3_),MN_,ALVO);
for i in range(5):add(f'fx_bola{i}',quads((.50,.36,.36,.33,.33)[i],P3_),MBO,ALVO)
add('fx_onda0',quads(.5,[(X_,Z_)]),MO,ALVO);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CH);add('fx_ondat0',quads(.5,[(X_,Y_)]),MW,CH)
for i in range(NE):add(f'fx_raioB{i}',tira(zigue(.88,.085,8,80+i),.032),MR,ALVO)
for i in range(NF):add(f'fx_fumo{i}',quads(.27,P3_),MF,ALVO)
def caco(s):   # caco de pote: pedaco curvo de parede, com espessura
    g=np.random.default_rng(s);k=5;a=np.sort(g.uniform(0,2*pi,k)+np.arange(k)*.01);a=np.linspace(0,2*pi,k,False)+g.uniform(-.35,.35,k);r_=.034*g.uniform(.65,1.25,k);T_=[A([r_[i]*cos(a[i]),r_[i]*sin(a[i]),-3.5*(r_[i]*cos(a[i]))**2]) for i in range(k)]
    v=[p+A([0,0,.006]) for p in T_]+[p-A([0,0,.006]) for p in T_];f=[(0,i,i+1) for i in range(1,k-1)]+[(k,k+i+1,k+i) for i in range(1,k-1)]
    for i in range(k):j=(i+1)%k;f+=[(i,k+i,k+j),(i,k+j,j)]
    return v,f,None
for i in range(NC):add(f'fx_caco{i:02d}',caco(200+i),MK)
for i in range(NS):add(f'fx_faisca{i:02d}',FAI,MS)
H0=monta_fx((('FX_Carga','fx_carga',MB),('FX_RaioA','fx_raioA',MR),('FX_RastroA','fx_rastroA',MR),('FX_RastroB','fx_rastroB',MT),('FX_Clarao','fx_clarao',MC),('FX_Bola','fx_bola',MBO),('FX_Halo','fx_halo',MB),('FX_Nucleo','fx_nucleo',MN_),('FX_Onda','fx_onda0',MO),('FX_Onda2','fx_onda1',MO),('FX_OndaT','fx_ondat',MW),('FX_RaioB','fx_raioB',MR),('FX_Fumo','fx_fumo',MF),('FX_Caco','fx_caco',MK),('FX_Faisca','fx_faisca',MS)),esc,SHY)
dirs=rng.normal(size=(NC,3));dirs[:,2]=abs(dirs[:,2])*.8+.25;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(1.3,2.5,NC);gir=rng.normal(size=(NC,3))
dre=rng.normal(size=(NE,3));dre[:,2]=np.linspace(-.25,1.1,NE)[rng.permutation(NE)];
for i in range(NE):a=2*pi*i/NE+.4;dre[i,:2]=cos(a),sin(a)
def onda(u,g):s_=g*(.15+.85*(1-(1-u)**2));return s_*(1 if u<.6 else max((1-u)/.4,.001))
t3=lambda e:(max(e,.0001),)*3
def cacos(r,b,c,ks,v,vida,esc_=1.):   # voam, batem no chao e encolhem
    q=b/FPS
    for i in ks:
        life=vida*(.75+.5*((i*7)%5)/4)
        if 0<=q<life:
            w=dirs[i]*spd[i]*v;p=c+dirs[i]*.10+w*q+A([0,0,-3.4])*q*q
            if p[2]<.012:p[2]=.012
            r[f'fx_caco{i:02d}']=(p,R.from_rotvec(gir[i]*q*9.),t3(esc_*min(1,.4+q*12)*min(1,(1-q/life)*2.6)))
def faiscas(r,b,c,ks,v,vida,e0):
    q=b/FPS
    for i in ks:
        life=vida*(.7+.6*((i*5)%4)/3)
        if 0<=q<life:w=dirs[(i*3)%NC]*A([1,1,.8])*v*(.8+.5*((i*7)%5)/4);r[f'fx_faisca{i:02d}']=(c+w*q*(1-q*.5)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q+1e-6),t3(e0*(1-(q/life)**2)))
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        c=boca(Q,X)
        if 10<=f<FIRE+1:   # brilho dentro do pote
            k=min(1,(f-9)/(SAL-10));r['fx_carga']=(boca(Q,X,-.075),Q['Face']*R.from_rotvec([0,.25*sin(f*.9),0]),t3((.30+.80*k)*(1+.12*sin(f*2.2))))
        if 13<=f<SAL+1:   # raios saltam da boca do pote para o aro, dois ou tres de cada vez
            for i in range(NR):
                fase=(f+i*3)%9
                if fase<4 and i<2+(f-13)//4:
                    a=i*2*pi/NR+((f+i*3)//9)*1.9;u=nz(Q['Face'].apply(A([sin(a),0,0])+VB*cos(a)+EB*.75));k=min(1,(f-11)/12);r[f'fx_raioA{i}']=(c+u*.04,swing([0,0,1],u)*R.from_rotvec([0,0,f*1.7+i]),t3((.65,1.,.85,.45)[fase]*(.7+.5*k)))
        t=f-SAL
        if t>=0:   # rastro do voo
            h=t/(FIRE-SAL)
            for i in range(NT):
                a=h*NT-i;fim=9+i*.9
                if a>0 and t<fim+7:e=min(1,a)*(1 if t<fim else max(1-(t-fim)/7,.0001));r[f'fx_rastroA{i}']=(H0[f'fx_rastroA{i}'],I,t3(e));r[f'fx_rastroB{i}']=(H0[f'fx_rastroB{i}'],I,t3(e))
        b=f-FIRE
        if 0<=b<=9:r['fx_clarao0']=(ALVO,R.from_rotvec([0,.22*b,0]),t3([1.15,1.65,1.5,1.2,.95,.7,.48,.3,.15,.05][int(b)]))
        if 0<=b<=16:r['fx_halo']=(ALVO,R.from_rotvec([0,0,.1*b]),t3(np.interp(b,[0,2,8,16],[.6,1.25,1.05,.05])))
        if 0<=b<=10:r['fx_nucleo']=(ALVO,R.from_rotvec([0,0,.12*b]),t3(np.interp(b,[0,1,3,6,10],[.7,1.25,1.15,.75,.05])))
        for i,(p,t0,g) in enumerate((((0,0,0),0,1.),((.25,.06,.12),1,1.),((-.24,-.04,.06),1,1.05),((.08,-.05,-.20),2,1.),((-.06,.08,.27),2,1.))):   # bola de fogo roxa: cinco tufos que estouram, giram e murcham
            q=b-t0
            if 0<=q<=14:r[f'fx_bola{i}']=(ALVO+A(p)*np.interp(q,[0,3,14],[.5,1.0,1.1])+A([0,0,.012*q]),R.from_rotvec([0,(.05,-.06,.06,-.05,.07)[i]*q,.04*q])*R.from_rotvec([.45*i,0,.8*i]),t3(g*np.interp(q,[0,1,3,6,10,14],[.55,1.,1.25,1.2,.80,.02])))
        for nm,p,t0,g,d,vz in(('fx_onda0',ALVO,0,2.3,12,1),('fx_onda1',CH+A([0,0,.012]),0,2.7,17,0),('fx_ondat0',CH+A([0,0,.018]),4,2.0,16,0)):
            u=(b-t0)/d
            if 0<=u<1:s_=onda(u,g);r[nm]=(p,I,(s_,1,s_) if vz else (s_,s_,1))
        if 0<=b<=13:   # raios para todos os lados, piscando
            for i in range(NE):
                l=(b+i*2)%5
                if b<3 or l<3:k=(1.0 if b<3 else (1.,.8,.45)[l])*(1-max(0,b-6)/8.);j=(b+i*2)//5;r[f'fx_raioB{i}']=(ALVO+nz(dre[i])*.10,swing([0,0,1],dre[i]+A([.35*sin(j*2.1+i),.35*cos(j*1.7+i),0])*(b>=3))*R.from_rotvec([0,0,i+j*1.3]),t3(max(k,.0001)*(.85+.35*((i*5)%4)/3)))
        for i in range(NF):   # fumaca roxa escura sobe e abre
            q=(b-3-(i%3))/(24.+3*(i%3))
            if 0<=q<1:a=2*pi*i/NF+.3;d=.20+.36*q**.6;e=(.60+1.0*q**.55)*min(1,q*7)*(1 if q<.50 else max((1-q)/.50,.0001)**.9);r[f'fx_fumo{i}']=(ALVO+A([d*cos(a),d*sin(a)*.8,-.20+.10*(i%3)+.62*q]),R.from_rotvec([0,.6*q*(1 if i%2 else -1)+i,0])*R.from_rotvec([.5*(i%3),0,.4*i]),t3(e))
        cacos(r,b,ALVO,range(NC),1.0,.85);faiscas(r,b,ALVO,range(NS),2.6,.55,1.9)
        u=(f-CAI)/11.   # pousa: onda baixa de poeira turquesa em volta da carta
        if 0<=u<1:s_=onda(u,1.55);r['fx_ondat0']=(A([0,0,.012]),I,(s_,s_,1))
    if clip in('Damage','Destroy') and f>=1:   # lascas e faiscas curtas na pancada, ate o q13
        c=A([0,-.42,.34]);cacos(r,f-1,c,range(0,NC,3),.62,.30,.75);faiscas(r,f-1,c,range(0,NS,2),1.5,.28,1.5)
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
        FXC[clip]=L
    return FXC[clip][f]
