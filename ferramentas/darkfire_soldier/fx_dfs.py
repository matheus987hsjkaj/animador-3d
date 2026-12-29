# "Burning Soldier": a lamina junta fogo, o corte solta um arco de chamas que voa e explode no alvo (a carta diz que ele e perito em explosivos). Texturas de fogo no jeito do Chaos Emperor Dragon
from scipy.ndimage import gaussian_filter as gf
esc=escudo(SH,SHY);rng=np.random.default_rng(23);nada=1e-4
def cor(a):  # densidade -> vermelho escuro, laranja, amarelo, quase branco
    k=np.clip(a,0,1);return np.stack([np.interp(k,[0,.25,.55,.8,1],c) for c in([.45,.95,1.,1.,1.],[.02,.16,.46,.80,.97],[.0,.01,.05,.25,.75])],-1)
def ftex(nme,a,al=None):p=np.ones((*a.shape,4));p[...,:3]=cor(a);p[...,3]=np.clip(a*1.7 if al is None else al,0,1);return img(nme,p)
def fbm(h,w,s,seed,ax=(1,1),m=('reflect','wrap')):
    r=np.random.default_rng(seed);q=0
    for i,k in enumerate(s):n=gf(r.normal(size=(h,w)),(k*ax[0],k*ax[1]),mode=m);q=q+n/n.std()*.6**i
    return (q-q.min())/(q.max()-q.min())
def bola(seed,cheio):n=fbm(128,128,(13,6,3),seed);a=np.clip(cheio-rr*1.25+(n-.5)*1.25,0,1);return a*np.clip((1-rr)/.18,0,1)
def lingua(seed):
    v,u=np.mgrid[0:128,0:64].astype(float);v/=127;u=u/31.5-1;n=fbm(128,64,(9,4,2),seed,(2.4,1));c=.18*np.sin(v*5+seed)*v;a=0
    for c0,l0,h0 in((-.42,.42,.55),(.05,.55,.98),(.46,.40,.68)) if seed%2 else ((-.30,.55,.92),(.34,.48,.70),(.62,.25,.42)):
        q=v/h0;w=l0*np.clip(1-q,0,1)**.6*(.55+.45*np.sin(pi*np.clip(q*.8+.25,0,1)))+.02;a=np.maximum(a,np.clip(1.1-abs(u-c0-c*(.6+c0)-.10*np.sin(v*9+seed+c0*7)*v)/w+(n-.5)*1.3*(v+.2),0,1)*(q<1.05)*np.clip((1.05-q)/.2,0,1))
    a=a*np.clip((1-v)/.12,0,1)*np.clip((1-abs(u))/.1,0,1)*np.clip(v/.05,0,1);return a*(1-.35*v)
def arco(seed):   # u: 0 = rabo de chamas, 1 = frente quente; v ao longo do arco
    v,u=np.mgrid[0:256,0:64].astype(float);v/=255;u/=63;n=fbm(256,64,(9,4,2),seed,(1,3.2),('reflect','reflect'));f=np.clip((u-.10-.62*n*(1-u))/.55,0,1);a=(.25+.85*u**1.5)*f*np.clip((1-u)/.07,0,1);return a*np.sin(pi*np.clip(v,0,1))**.45
def rasto(seed):v,u=np.mgrid[0:128,0:64].astype(float);v/=127;u/=63;n=fbm(128,64,(9,4,2),seed,(3.2,1),('reflect','reflect'));a=np.clip(.62+.75*u**1.2-.80*n*(1-u*.55),0,1)*np.clip((1-u)/.08,0,1)*np.clip(u/.10,0,1);return a*np.clip(v/.55,0,1)**.6
MB1=mat('fx_fogo1',ftex('fx_fogo1',bola(3,1.02)*.80),st=1.25);MB2=mat('fx_fogo2',ftex('fx_fogo2',bola(8,1.22)),st=1.5);ML=mat('fx_chama',ftex('fx_chama',lingua(2)),st=1.4);ML2=mat('fx_chamb',ftex('fx_chamb',lingua(5)),st=1.4)
MA=mat('fx_arco',ftex('fx_arco',arco(4)),st=1.6);MR=mat('fx_rastro',ftex('fx_rastro',rasto(6)),st=1.6);g_=(np.exp(-(rr/.25)**2)+.45*np.exp(-(rr/.55)**2))*np.clip((1-rr)/.25,0,1);MG=mat('fx_brilho',ftex('fx_brilho',g_*.95,g_*.9),st=1.5)
MO=mat('fx_onda',ftex('fx_onda',np.clip((np.exp(-((rr-.84)/.05)**2)*.85+.28*np.exp(-((rr-.70)/.13)**2))*np.clip((1-rr)/.08,0,1),0,1)*(.72+.28*np.sin(np.arctan2(yy,xx)*7+rr*9))),st=1.3);MF=mat('fx_brasa',None,(1.,.42,.06),2.6)
def nuvem(seed):n=fbm(128,128,(16,8,4),seed);a=np.clip(1.05-rr*1.25+(n-.5)*.9,0,1)*np.clip((1-rr)/.2,0,1);c=.10+.20*np.clip(n*.8+(yy+1)*.18,0,1);p=np.ones((128,128,4));p[...,0]=c*1.15;p[...,1]=c*.95;p[...,2]=c*.88;p[...,3]=np.clip(a,0,.62);return img('fx_fumaca',p)
MS=mat('fx_fumaca',nuvem(21),st=1.)
HB=(0,-.05,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];CEN=A([0,-2.28,.42]);TV=7.   # TV: quadros de voo
IMP=F1+1+TV
def emE(q,x,p):return x['Sword']+q['Sword'].apply(p-H['Sword'])
# pontos ao longo do fio da lamina, da guarda para a ponta
_l=LAM;_t=(_l-GD)@nz(PONTA-GD);FIO=[]
for a in(.10,.30,.50,.70,.88):
    k=_l[abs(_t-a*np.linalg.norm(PONTA-GD))<.022];FIO.append(k[np.argmax(k@N0)])
MEI=GD+(PONTA-GD)*.22
# rastro de fogo: tira entre o meio e a ponta da lamina, no caminho real da espada
TR=[F1-2.2,F1-1.4,F1-.7,F1,F1+1,F1+2.2];RH=[]
def rastro(a,b,n=7):
    v=[];uv=[];f=[]
    for i in range(n+1):t=a+(b-a)*i/n;q,x,_=solve(ATK(t),t,88);k=(t-TR[0])/(TR[-1]-TR[0]);k=.012+.976*k;v+=[emE(q,x,MEI),emE(q,x,PONTA+(PONTA-GD)*.06)];uv+=[(.02,k),(.98,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    h=(v[-1]+v[-2])/2;q=swing([0,1.,0],h-(v[0]+v[1])/2);qi=q.inv();return ([qi.apply(p-h) for p in v],f,uv),(h,q)
for i in range(5):g,h=rastro(TR[i],TR[i+1]);RH.append(h);add(f'fx_rastro{i}',g,MR,h[0])
# arco de chamas: meia-lua na diagonal do corte, com duas folhas cruzadas para aparecer de qualquer lado
E1=nz([-.74,0,-.67]);E2=nz([-.67,0,.74])
def lua(n=18):
    V=[];U=[];F_=[]
    for w_,(p0,p1) in(((0,-1.,0),(.17,.0)),((*E2,),(.085,.085))):
        b0=len(V);w_=A(w_,float)
        for i in range(n+1):
            a=(-1+2*i/n)*1.15;c=E1*.40*np.sin(a)+A([0,-1.,0])*(.30*np.cos(a)-.12);k=np.cos(a/1.15*pi/2)**.6;V+=[c-w_*p0*k,c+w_*p1*k];U+=[(.02,i/n),(.98,i/n)] if p1==0 else [(.55,i/n),(.98,i/n)]
        for i in range(n):F_.append((b0+2*i,b0+2*i+1,b0+2*i+3,b0+2*i+2))
        if p1:   # folha de frente: miolo quente, bordas em chama
            U[b0:]=[(.10+.0*j,(j//2)/n) if j%2==0 else (.97,(j//2)/n) for j in range(2*(n+1))]
    return V,F_,U
for i in range(2):add(f'fx_arco{i}',lua(),MA,HB)
def cham(k):
    v=[];f=[];uv=[]
    for a in range(k):c,q=np.cos(pi*a/k+.4),np.sin(pi*a/k+.4);b=len(v);v+=[[-c*.42,-q*.42,0],[c*.42,q*.42,0],[c*.42,q*.42,1],[-c*.42,-q*.42,1]];f.append((b,b+1,b+2,b+3));uv+=UVQ
    return v,f,uv
NL,NC,NP,NB,NS=8,10,15,18,5   # chamas no chao, chamas na lamina, bolas de fogo, brasas, fumaca
LN=[f"fx_cham{'ab'[i%2]}L{i:02d}" for i in range(NC)];CN=[f"fx_cham{'ab'[i%2]}C{i:02d}" for i in range(NL)];PN=[f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}" for i in range(NP)]
for i in range(NC):add(LN[i],cham(2),ML2 if i%2 else ML,HB)
for i in range(NL):add(CN[i],cham(2),ML2 if i%2 else ML,HB)
for i in range(NP):add(PN[i],quads(.5,P3),MB2 if i%3==0 else MB1,HB)
for i in range(3):add(f'fx_brilho{i}',quads(.5,P3),MG,HB)
add('fx_onda0',quads(.5,[(X_,Y_)]),MO,HB);add('fx_onda1',quads(.5,[(X_,Z_)]),MO,HB)
for i in range(NS):add(f'fx_fumaca{i}',quads(.5,P3),MS,HB)
for i in range(NB):add(f'fx_brasa{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Arco','fx_arco',MA),('FX_Fogo','fx_fogo',MB1),('FX_Quente','fx_quente',MB2),('FX_Chamas','fx_chama',ML),('FX_Chamas2','fx_chamb',ML2),('FX_Brilho','fx_brilho',MG),('FX_Onda','fx_onda',MO),('FX_Fumaca','fx_fumaca',MS),('FX_Brasas','fx_brasa',MF)),esc,SHY)
for q in bpy.data.objects:
    if q.name.startswith('FX_'):q.data.shade_smooth()
rot=[R.from_rotvec(rng.normal(size=3)*1.3) for _ in range(120)];rn=rng.uniform(-1,1,(200,3));dirs=rng.normal(size=(NB,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];UP=[0,0,1.]
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));LG_=[(A([.40*np.cos(i*2.4+.5)*(.45+.55*abs(rn[i,0])),CEN[1]+.36*np.sin(i*2.4+.5)*(.5+.5*abs(rn[i,1])),0]),IMP+1+i*.35,.17+.09*abs(rn[i,2])) for i in range(NL)]
def fx_cru(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A(HB,float),I,(.001 if q=='fx_shield' else nada,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),nada) for v in s))
    if clip in('Damage','Destroy'):   # brasas curtas da pancada no peito
        for i in range(12):
            q=(f-1-i%2)/(8+i%4)
            if 0<=q<1:v=nz(dirs[i]*A([1,.6,.8])+A([0,-.45,.25]));put(f'fx_brasa{i:02d}',A([.02,-.12,.70])+v*(.05+.40*(1-(1-q)**2))+A([0,0,-.24*q*q]),swing(UP,v-A([0,0,.7*q])),(1-q)*1.25)
    if clip!='Attack':return r
    P_=[emE(Q,X,p) for p in FIO];ant=quadro(clip,max(f-1,0));V_=[p-emE(ant[0],ant[1],b) for p,b in zip(P_,FIO)]
    # fogo que cresce na lamina enquanto ele arma e se solta no corte
    c=env(f,8,27,F1+1,F1+5)
    for i in range(NC):
        j=i%5;ph=(f*.115+i*.37)%1;l=c*(.10+.045*sin(i*1.7+f*.9)+.05*(j in(2,3)))*np.sin(pi*(.12+.76*ph))**.5;b=P_[j]*(1-.35*(i>=5))+P_[max(j-1,0)]*(.35*(i>=5));d=nz(A([0,0,.055])-V_[j]*1.4+rn[i]*.012);put(LN[i],b-d*l*.10,swing(UP,d)*R.from_rotvec([0,0,i*1.1+f*.25]),(l*1.15,l*1.15,l*(1.15+min(np.linalg.norm(V_[j])*2.,.45))) if l>.004 else nada)
    m=(P_[2]+P_[3])/2;put('fx_brilho0',m,rot[f%7],(.16+.20*env(f,18,30,F1,F1+2))*env(f,8,24,F1,F1+3)*(1+.10*np.sin(f*2.3)))
    for i in range(NB):   # brasas sugadas para a lamina
        if 8<=f<31:
            q=((f-8)/11+i/NB)%1;v=dirs[i];put(f'fx_brasa{i:02d}',P_[i%5]+v*.30*(1-q)**1.4,swing(UP,-v),np.sin(pi*np.clip((q-.105)/.79,0,1))*.85*env(f,8,13,27,31))
    for i in range(5):
        if f>=TR[i+1]-.01:k=1-(f-F1-.3-i*.85)/.85;k=min(k,1.);(put(f'fx_rastro{i}',RH[i][0],RH[i][1],(1.,k,1.)) if k>.02 else None)   # o rabo do rastro corre atras da lamina, trecho por trecho
    # arco voando
    a=f-F1-1
    if 0<=a<=TV:
        u=a/TV;p=A([-.02,-.62,.50])*(1-u)+CEN*u+A([0,0,.05*np.sin(pi*u)]);g=.62+.50*min(u*1.6,1)
        for i in range(2):k=g*(1-.12*i)*(1+.05*np.sin(f*3+i));put(f'fx_arco{i}',p+A([0,.10*i,0]),R.from_rotvec(A([0,-1.,0])*(.16*np.sin(f*1.3)*(i*2-1))),(k,k*(1+.25*u),k))
        put('fx_brilho1',p+A([0,.03,0]),rot[f%9],.42*g)
    for i in range(6):   # bolas de fogo que ficam para tras no voo
        b=f-F1-2-i
        if 0<=b<6:u=(i+.6)/TV;p=A([-.02,-.62,.50])*(1-u)+CEN*u+E1*.26*rn[i+40][0];put(PN[i+9],p+A([0,.02*b,.012*b]),rot[i]*R.from_rotvec([.2*b,.1*b,0]),.24*(1-b/6)**.7*(.6+.4*min(b,1)))
    # explosao no alvo
    a=f-IMP
    if 0<=a<=13:
        for i in range(9):
            b=a-(i%3)*.8;T_=8+(i%4)
            if 0<=b<T_:q=b/T_;v=nz(dirs[i]*A([1,.8,.9])+A([0,.1,.35]));s=(.30+.42*(1-(1-q)**2))*(1-q)**.45*(1.25 if i==0 else .85+.25*rn[i,0]);put(PN[i],CEN+v*(.06+.40*(1-(1-q)**2))*(i>0)+A([0,0,.20*q*q]),rot[i+20]*R.from_rotvec([.14*b,.10*b,0]),s)
        put('fx_brilho2',CEN,rot[f%5],(1.05,1.30,1.12,.88,.62,.42,.28,.18,.11,.06,.03,.015,.007,.003)[int(a)])
        u=min((a+.6)/9,1);s=1.55*(.2+.8*(1-(1-u)**2.2));e=1 if u<.55 else max((1-u)/.45,.01)**.6;put('fx_onda0',CEN*[1,1,0]+A([0,0,.014]),I,(s,s,1.) if u<1 else nada);put('fx_onda1',CEN+A([0,.05,0]),I,(s*.72*e,1.,s*.72*e) if u<1 else nada)
    for i in range(NB):
        q=(f-IMP-(i%3)*.4)/(11+i%6)
        if 0<=q<1:v=nz(dirs[i]*A([1,.8,.8])+A([0,.05,.55]));put(f'fx_brasa{i:02d}',CEN+v*(.10+(.55+.35*abs(rn[i,1]))*(1-(1-q)**1.8))+A([0,0,-.55*q*q]),swing(UP,v-A([0,0,1.1*q])),(1-q)**.6*1.7)
    for i,(p,t0,h) in enumerate(LG_):   # foguinhos que sobram no chao
        a=f-t0
        if a<=0:continue
        e=np.interp(a,[0,4,7],[0,1.15,1.])*np.interp(f,[IMP+16+i*.7,IMP+29+i*.7],[1,0]);hh=h*e*(1+.20*np.sin(f*1.1+i*1.7)+.12*np.sin(f*2.3+i));w=h*1.1*e**.6 if e>0 else 0;put(CN[i],p,R.from_rotvec([.10*np.sin(f*.7+i),.12*np.sin(f*.9+i*2),i*1.1+.25*np.sin(f*.5+i)]),(w,w,hh))
    for i in range(NS):
        a=(f-IMP-3-i*1.2)/20
        if 0<=a<1:put(f'fx_fumaca{i}',CEN+A([.24*rn[i+60][0],.18*rn[i+60][1],.10+.52*a+.08*rn[i+60][2]])*[1,1,1],rot[i+50]*R.from_rotvec([.4*a,.5*a,0]),(.22+.42*a**.7)*np.sin(pi*(a*.9+.08))**.8*(1-a)**.35)
    return r
FXC={}
def fx(clip,f,Q,X):
    '''efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario'''
    if clip not in FXC:
        N=CL[clip][1];L=[]
        for g in range(N+1):q=quadro(clip,g);L.append(fx_cru(clip,g,q[0],q[1]))
        for g in(0,N):
            for b in L[g]:
                if b!='fx_shield':L[g][b]=(L[g][b][0],L[g][b][1],(nada,)*3)
        for b in L[0]:
            if b=='fx_shield':continue
            vis=[g for g in range(N+1) if max(L[g][b][2])>.0002]
            for g in range(N+1):
                if vis and max(L[g][b][2])<=.0002:v=L[min(vis,key=lambda k:abs(k-g))][b];L[g][b]=(v[0],v[1],L[g][b][2])
        FXC[clip]=L
    return FXC[clip][f]
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
