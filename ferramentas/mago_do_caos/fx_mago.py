# magia do caos: esfera de relampagos (Chaos Scepter Blast), circulo com estrela de seis pontas, coluna, veu, ondas, raios, faiscas e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.36,.06,.95),(1.,.90,1.)      # roxo do caos, miolo claro
V0,V1=(.0,.75,.62),(.85,1.,.97)       # verde-agua da joia do cajado
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IJ=tex('fx_joia',CLARAO,V0,V1)
ru=np.abs(np.linspace(-1,1,32));fita=np.exp(-(ru/.15)**2)+.42*np.exp(-(ru/.5)**2)*np.clip((1-ru)/.3,0,1);IR=tex('fx_raio',np.tile(fita,(8,1)),(.45,.12,1.),(1.,.95,1.))
# circulo: aneis, runas e estrela de seis pontas
n_=512;Y,Xx=np.mgrid[0:n_,0:n_];Xx=(Xx+.5)/n_*2-1;Y=(Y+.5)/n_*2-1;r_=np.hypot(Xx,Y);th_=np.arctan2(Y,Xx);lg=lambda d,w:np.exp(-(d/w)**2)
al=lg(r_-.95,.010)+lg(r_-.80,.007)+lg(r_-.36,.008)+lg(r_-.30,.004)+.30*np.clip(1-abs(r_-.95)/.05,0,1)
for k in(0,1):
    hx=np.max([Xx*np.cos(a+k*pi)+Y*np.sin(a+k*pi) for a in(pi/2,pi/2+2*pi/3,pi/2+4*pi/3)],axis=0);al+=lg(hx-.40,.008)*(r_<.815)
rg3=np.random.default_rng(8);sec=((th_+pi)/(2*pi)*30).astype(int)%30;u3=((th_+pi)/(2*pi)*30)%1;v3=(r_-.835)/.085
for i in range(30):   # runas: tracos sorteados em cada casa
    m=(sec==i)&(v3>0)&(v3<1);g3=np.zeros_like(al)
    for _ in range(3):
        a,b=rg3.uniform(.2,.8,2),rg3.uniform(.05,.95,2);d=np.array([a[1]-a[0],b[1]-b[0]]);t3=np.clip(((u3-a[0])*d[0]+(v3-b[0])*d[1])/(d@d+1e-6),0,1);g3=np.maximum(g3,lg(np.hypot(u3-a[0]-t3*d[0],v3-b[0]-t3*d[1]),.09))
    al+=g3*m*.9
for k in range(6):a=pi/2+k*pi/3;al+=lg(np.hypot(Xx-.8*np.cos(a),Y-.8*np.sin(a))-.045,.008)
al=np.clip(al+.13*np.clip(1-r_,0,1),0,1);px=np.ones((n_,n_,4));px[...,:3]=A((.42,.10,1.))+(A((1.,.85,1.))-A((.42,.10,1.)))*(al**1.6)[...,None];px[...,3]=al*(r_<1);IC=img('fx_circulo',px)
def vert(f,c0,c1,w=8,h=128):
    u=np.linspace(0,1,h);p=np.ones((h,w,4));p[...,:3]=(A(c0)+(A(c1)-A(c0))*u[:,None])[:,None];p[...,3]=f(u)[:,None];return p
IK=img('fx_coluna',vert(lambda u:.36*(1-u)**1.6,(.80,.55,1.),(.30,.05,.95)));IO=img('fx_onda',vert(lambda u:np.sin(pi*u**2.2)**1.4*.95,(.35,.08,1.),(1.,.88,1.)))
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
def veu(h,w,seed,pot,forca,c0,c1,borda=True):  # fiapos torcidos, continuos na volta
    r=np.random.default_rng(seed);t=0
    for sg,am in(((22,5),1.),((11,2.4),.75),((5,1.2),.4)):q=gf(r.normal(size=(h,w)),sg,mode='wrap');t=t+am*q/q.std()
    vv,uu=np.mgrid[0:h,0:w].astype(float);t=mc(t,[vv,uu+vv/h*w+8*np.sin(2*pi*vv/h*2)],order=1,mode='grid-wrap');t=(t-t.min())/(t.max()-t.min());a=np.clip((t-.45)/.45,0,1)**pot*forca
    if borda:z=np.linspace(0,1,h)[:,None];a=a*np.clip(z/.10,0,1)*np.clip((1-z)/.35,0,1)
    P=np.ones((h,w,4));P[...,:3]=A(c0)+(A(c1)-A(c0))*a[...,None];P[...,3]=a;return P
IV=img('fx_veu',veu(256,128,4,1.5,.42,(.30,.04,.80),(.95,.6,1.)))
# casca da esfera: veias de raio
r4=np.random.default_rng(12);q=gf(r4.normal(size=(128,256)),(7,9),mode='wrap');q/=q.std();q2=gf(r4.normal(size=(128,256)),(4,5),mode='wrap');q2/=q2.std();a=np.clip(np.exp(-(q/.10)**2)+.7*np.exp(-(q2/.10)**2)+.14,0,1);IE=tex('fx_esfera',a,(.38,.06,1.),(1.,.95,1.))
MG,MC,MJ,MR=mat('fx_brilho',IG,st=1.25),mat('fx_clarao',IS,st=1.5),mat('fx_joia',IJ,st=1.4),mat('fx_raio',IR,st=2.);MO,MK,MV,MI=mat('fx_onda',IO,st=1.4),mat('fx_coluna',IK,st=1.1),mat('fx_veu',IV,st=1.2),mat('fx_circulo',IC,st=1.5)
ME=mat('fx_esfera',IE,st=1.7);MN_=mat('fx_miolo',None,(.93,.72,1.),1.6);MF=mat('fx_faisca',None,(.72,.35,1.),2.4)
CEN=(0,-.03,.0);HB=(0,-.05,.5)
def tubo(k,rows,prof,z0=0.,z1=1.):
    v=[];f=[];uv=[]
    for j in range(rows+1):
        t=j/rows;r=prof(t)
        for i in range(k+1):a=2*pi*i/k;v.append([np.cos(a)*r,np.sin(a)*r,z0+(z1-z0)*t]);uv.append((i/k,.004+.992*t))
    for j in range(rows):
        for i in range(k):b=j*(k+1)+i;f.append((b,b+1,b+k+2,b+k+1))
    return v,f,uv
def esfera(r,k,rows):return tubo(k,rows,lambda t:max(r*np.sin(pi*t),1e-4),0,1) if 0 else (lambda g:([[p[0],p[1],-r*np.cos(pi*(p[2]))] for p in g[0]],g[1],g[2]))(tubo(k,rows,lambda t:max(r*np.sin(pi*t),1e-4)))
def anel(k,a,b_):
    v=[];f=[];uv=[]
    for i in range(k+1):
        t=2*pi*i/k
        for r,w in((a,.004),(b_,.996)):v.append([np.cos(t)*r,np.sin(t)*r,0]);uv.append((i/k,w))
    for i in range(k):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
def zig(n,amp,w,seed):   # raio de 0 a 1 em +Z: fita quebrada em dois planos, com um galho
    r=np.random.default_rng(seed);z=np.linspace(0,1,n+1);x,y=(np.cumsum(r.normal(0,amp,n+1)) for _ in'ab')
    x-=np.linspace(x[0],x[-1],n+1);y-=np.linspace(y[0],y[-1],n+1);P_=np.c_[x,y,z];v=[];f=[];uv=[]
    def fita_(P_,w0,w1):
        m=len(P_)-1
        for e in(A([1.,0,0]),A([0,1.,0])):
            k=len(v)
            for i,p in enumerate(P_):q=w0+(w1-w0)*i/m;v.extend([p-e*q,p+e*q]);uv.extend([(0,.5),(1,.5)])
            for i in range(m):f.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2))
    fita_(P_,w,w*.35);i=n//2;d=nz(P_[-1]-P_[i]+A([r.choice([-1,1])*.35,r.normal()*.2,0]));g=[P_[i]]
    for _ in range(3):g.append(g[-1]+d*.12+r.normal(0,amp*.7,3))
    fita_(A(g),w*.6,w*.15);return v,f,uv
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
add('fx_circulo',([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]),MI,CEN)
add('fx_coluna',tubo(28,1,lambda t:.80+.06*t),MK,CEN);add('fx_veu',tubo(24,6,lambda t:.62+.22*t),MV,CEN)
for i in range(3):add(f'fx_onda{i}',anel(36,.72,1.),MO,CEN)
add('fx_miolo',esfera(1.,14,8),MN_,HB);add('fx_esfera',esfera(1.,18,10),ME,HB)
for i in range(2):add(f'fx_brilho{i}',quads(1.,P3),MG,HB)
add('fx_clarao',quads(1.,P3),MC,HB);add('fx_joia',quads(1.,P3),MJ,HB)
NR,NF=14,18
for i in range(NR):add(f'fx_raio{i:02d}',zig(7,.075,.030,40+i),MR,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',([[.007,0,0],[-.005,.006,0],[-.005,-.006,0],[0,0,.045],[0,0,-.018]],[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)],None),MF,HB)
H0=monta_fx((('FX_Circulo','fx_circulo',MI),('FX_Coluna','fx_coluna',MK),('FX_Veu','fx_veu',MV),('FX_Onda','fx_onda',MO),('FX_Miolo','fx_miolo',MN_),('FX_Esfera','fx_esfera',ME),('FX_Brilho','fx_brilho',MG),('FX_Clarao','fx_clarao',MC),('FX_Joia','fx_joia',MJ),('FX_Raio','fx_raio',MR),('FX_Faisca','fx_faisca',MF)),esc,SHY)
rng=np.random.default_rng(21);az=rng.uniform(0,2*pi,NF);sp_=rng.uniform(.5,1.2,NF);up_=rng.uniform(.7,1.7,NF);DR=rng.normal(size=(NR,40,3));DR/=np.linalg.norm(DR,axis=2)[...,None];LR=rng.uniform(.7,1.25,(NR,40))
UPZ=A([0,0,1.]);TGT=A([0,-2.3,.42]);env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));GEM=co[(dm=='Cajado')&(co[:,1]<-.19)&(co[:,2]>.85)&(co[:,2]<.89)].mean(0)
def fx(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);e=1e-4;c0=A(CEN)
    def put(n,p,q=I,s=1.):
        s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),e) for v in s))
    def onda(n,t0,d,R1,p=c0,q=I,z=.012):
        k=(f-t0)/d
        if 0<=k<1:g=1-(1-k)**2.4;w=min(1,(1-k)/.25);put(n,A(p)+A([0,0,z]),q,(R1*g*w**.3,R1*g*w**.3,1))
    def faiscas(t0,p,vel=1.,ids=range(NF),life=20,g_=2.6):
        for i in ids:
            q=(f-t0-(i%4))/30;L=(life+(i%4)*4)/30
            if 0<=q<L:v=A([np.cos(az[i])*sp_[i],np.sin(az[i])*sp_[i],up_[i]])*vel;g=A([0,0,-g_]);put(f'fx_faisca{i:02d}',A(p)+v*q+g*q*q/2,swing(UPZ,v+g*q),(1-q/L)*1.2)
    def suga(ids,c,raio,T_,a,b,s_=.75):   # faiscas sugadas para o ponto c; somem 1 quadro na volta do ciclo
        for i in ids:
            k=(f*1.+i*T_/len(ids))%T_
            if a<=f<=b and 1<=k<T_-1:q=k/T_;d=A([np.cos(az[i]),np.sin(az[i]),up_[i]-1.2]);put(f'fx_faisca{i:02d}',c+d*raio*(1-q)**1.4,swing(UPZ,-d),np.sin(pi*q)*s_*env(f,a-1,a+5,b-3,b+1))
    def arcos(ids,c,r0,r1,forca=1.,sem=0,cima=False):  # raios que saem do centro, ficam 2 quadros, somem 2 e voltam em outro lugar (2 escondidos para nao piscar no caminho)
        for i in ids:
            j=(f+i)//4;ph=(f+i)%4
            if ph>1 or (i*7+j*5)%7==0:continue
            d=DR[i,(j+sem)%40].copy();L=LR[i,(j+sem)%40]
            if cima:d[2]=abs(d[2])*.7+.1;d=nz(d)
            put(f'fx_raio{i:02d}',c+d*r0,swing(UPZ,d)*R.from_rotvec([0,0,j*1.7+i]),((r1-r0)*L*.75*(1-.35*ph)*forca,)*2+((r1-r0)*L,))
    g=lambda p:X['Cajado']+Q['Cajado'].apply(p-H['Cajado']);tp=g(TIP);gm=g(GEM)
    if clip=='Summon':
        s=env(f,0,14,112,134);put('fx_circulo',c0+A([0,0,.008]),E3((0,0,f*1.0)),(.92*s,.92*s,s))
        pu=1+.05*np.sin(f*.7)
        if 8<=f<92:
            s=env(f,8,24,99,100);put('fx_coluna',c0,E3((0,0,f*2)),(s*pu,s*pu,1.7*env(f,8,30,74,91)));put('fx_veu',c0,E3((0,0,f*7)),(.95*s,.95*s,1.35*env(f,8,34,72,91)))
        onda('fx_onda0',64,15,.95)
        if 20<=f<=74:
            for i in range(NF):
                k=(f*.026*(1+.35*sp_[i])+i/NF)%1
                if .04<k<.95:put(f'fx_faisca{i:02d}',c0+A([np.cos(az[i]+k*2.4)*.66,np.sin(az[i]+k*2.4)*.66,k*1.25]),I,np.sin(pi*k)*.95*env(f,19,27,66,75))
        if 30<=f<72:arcos(range(5),c0+A([0,0,.02]),.50,.95,.8,cima=True)
        s=env(f,79,92,SLAM+8,SLAM+30);put('fx_joia',gm,E3((0,f*9,0)),(.17+.10*max(0,1-abs(f-SLAM)/4))*s*(1+.1*np.sin(f*2.1)))
        b=g(BOT);b[2]=.03
        onda('fx_onda1',SLAM,22,1.65,b*[.5,.5,0]);onda('fx_onda2',SLAM+4,24,1.05,b*[1,1,0]);faiscas(SLAM,b,1.35)
        if SLAM<=f<SLAM+18:arcos(range(NR),b,.03,.60*env(f,SLAM-1,SLAM+2,SLAM+8,SLAM+20)+.06,1.1,7,True)
        k=(f-SLAM)/9
        if 0<=k<1:put('fx_clarao',b+A([0,0,.05]),E3((0,f*8,0)),.42*(1-k)**.8);put('fx_brilho1',b+A([0,0,.04]),I,.40*(1-k))
    if clip=='Attack':
        S0=16;R0=.115;p=None;cr=0;dn=nz(tp-g(GR));bola=lambda X_,Q_:X_['Cajado']+Q_['Cajado'].apply(TIP+D0*.055-H['Cajado'])
        if S0<=f<FIRE:p=bola(X,Q);u=(f-S0)/(FIRE-4-S0);cr=min(1,.12+.88*u**1.25 if u>0 else .12)*(1+.05*np.sin(f*1.9))
        elif FIRE<=f<HITF:
            Xf,Qf=FQ[1],FQ[0];p0=bola(Xf,Qf);u=(f-FIRE)/(HITF-FIRE);u=u**1.15;p=p0+(TGT-p0)*u+A([0,0,.06*np.sin(pi*u)]);cr=1.12+.10*np.sin(f*2.4)
        s=env(f,8,18,FIRE+2,FIRE+16);put('fx_joia',gm,E3((0,f*9,0)),.15*s*(1+.12*np.sin(f*2.3)))
        if p is not None:
            st=1.;q=R.from_euler('XYZ',[f*17,f*11,f*23],degrees=True);put('fx_miolo',p,q,.060*cr);put('fx_esfera',p,q,R0*cr);put('fx_brilho0',p,E3((f*5,f*3,0)),.33*cr);put('fx_clarao',p,E3((0,f*6,f*4)),.30*cr*(1+.15*np.sin(f*3.1)))
            arcos(range(8 if f<FIRE else 11),p,R0*cr*.55,R0*cr*(2.3+.6*(f>=FIRE)),1.)
            if f<FIRE:suga(range(12),p,.46,14,18,FIRE-3)
            elif f<HITF-1:
                for i in range(NF):   # rastro
                    k=(f-FIRE)-(i%6)*1.3
                    if k>0 and i<12:d=A([np.cos(az[i]),.2,np.sin(az[i])]);w=max(0,1-(i%6)/7);put(f'fx_faisca{i:02d}',p-(TGT-FQP)*.028*(1+i%6)+d*.06*sp_[i],swing(UPZ,[0,1,0]),(1.1*w,1.1*w,2.*w))
        # carga: circulo pequeno no chao em volta dele
        s=env(f,10,24,FIRE+4,FIRE+20);put('fx_circulo',c0+A([0,0,.008]),E3((0,0,f*2.2)),(.62*s,.62*s,s))
        k=(f-FIRE)/7
        if 0<=k<1:put('fx_brilho1',FQP,I,.36*(1-k)**.7)
        onda('fx_onda2',FIRE,9,.42,FQP,swing(UPZ,nz(TGT-FQP)),0)
        if f>=HITF:   # estouro no alvo
            u=(f-HITF)/26
            if u<1:
                kk=(1-u)**.8*(1+.9*max(0,1-abs(f-HITF-1)/4));q=R.from_euler('XYZ',[f*13,f*19,f*7],degrees=True)
                put('fx_brilho0',TGT,E3((f*4,f*3,0)),.50*kk);put('fx_clarao',TGT,E3((f*3,0,f*5)),.62*kk);w=min(1,(f-HITF+1)/4)*(1-u)**.6;put('fx_esfera',TGT,q,(.17+.20*u**.5)*w);put('fx_miolo',TGT,q,.12*w*(1-u))
                arcos(range(NR),TGT,.06,.62*env(f,HITF-1,HITF+3,HITF+14,HITF+27)+.10,1.25,3)
            onda('fx_onda0',HITF,16,.55,TGT,E3((90,0,0)),0);onda('fx_onda1',HITF+1,24,1.0,TGT*A([1,1,0]))
            for i in range(NF):
                q=(f-HITF-1-(i%3))/30;L=(16+(i%5)*3)/30
                if 0<=q<L:v=A([np.cos(az[i]),-.25+.5*np.sin(3*az[i]),np.sin(az[i])])*sp_[i]*1.5;h=A([0,0,-1.8]);put(f'fx_faisca{i:02d}',TGT+v*q*(1-.5*q)+h*q*q/2,swing(UPZ,v+h*q),(1-q/L)*1.4)
    if clip=='Damage':faiscas(1,A([.02,-.13,.68]),.85,range(9),10)
    if clip=='Destroy':
        faiscas(1,A([.02,-.13,.68]),.95,range(9),11)
        if 30<=f<50:arcos(range(6),gm,.02,.24*env(f,29,34,42,51),1.,5);
        s=env(f,28,36,44,58);put('fx_joia',gm,E3((0,f*9,0)),.19*s*(1+.18*np.sin(f*2.9)))
        onda('fx_onda0',54,18,1.05)
        s=env(f,60,74,106,120);put('fx_circulo',c0+A([0,0,.008]),E3((0,0,-f*1.2)),(.9*s,.9*s,s))
        if 62<=f<120:s=env(f,61,74,130,131);h=env(f,64,82,102,119);put('fx_coluna',c0,E3((0,0,-f*2)),(s,s,.75*h));put('fx_veu',c0,E3((0,0,-f*7)),(.95*s,.95*s,.85*h))
        if 68<=f<=119:
            for i in range(NF):
                k=(f*.028*(1+.3*sp_[i])+i/NF)%1
                if .04<k<.95:put(f'fx_faisca{i:02d}',c0+A([np.cos(az[i]-k*2)*.6*sp_[i],np.sin(az[i]-k*2)*.6*sp_[i],k*1.05]),I,np.sin(pi*k)*env(f,67,76,108,119.5))
        if 76<=f<108:arcos(range(5),c0+A([0,0,.02]),.35,.75,.8,2,True)
        onda('fx_onda1',103,18,.9)
    return r
FQ=solve(ATK(FIRE),FIRE,110)[:2];FQP=FQ[1]['Cajado']+FQ[0]['Cajado'].apply(TIP+D0*.055-H['Cajado'])
