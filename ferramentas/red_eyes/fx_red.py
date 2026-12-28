# efeitos proprios do Red-Eyes: fogo escuro que se junta na boca, uma bola com fitas em espiral, impacto com labaredas e fumaca; circulo de brasas, coluna, ondas, faiscas e escudo padrao
from scipy.ndimage import gaussian_filter as gf
esc=escudo(SH,SHY)
C0,C1=(.85,.05,.03),(1.,.86,.55);V0,V1=(.32,.02,.10),(1.,.30,.10)   # brasa -> miolo; borda vinho -> laranja
# --- texturas
n_=512;Y2,X2=np.mgrid[0:n_,0:n_];X2=(X2+.5)/n_*2-1;Y2=(Y2+.5)/n_*2-1;r_=np.hypot(X2,Y2);th_=np.arctan2(Y2,X2);li=lambda d,w:np.exp(-(d/w)**2)
al=li(r_-.94,.012)+li(r_-.60,.008)+li(r_-.20,.010)+.35*np.clip(1-abs(r_-.94)/.06,0,1)
for k in range(7):   # sete rasgos de garra em curva, girando em volta do centro
    a=th_-k*2*pi/7-1.5*(r_-.6);a=(a+pi)%(2*pi)-pi;w=.105*np.clip((r_-.22)/.30,0,1)*np.clip((.92-r_)/.34,0,1);al+=np.clip(1-abs(a)*r_/np.maximum(w,1e-4),0,1)**.7*((r_>.22)&(r_<.92))*.95
al+=((r_>.965)&(np.cos(th_*42)>.2)&(r_<.99))*.7;al=np.clip(al+.16*np.clip(1-r_,0,1),0,1);iC=tex('fx_circulo',al*(r_<1),(.80,.05,.02),(1.,.62,.22))
def vert(f,c0,c1,w=8,h=128):u=np.linspace(0,1,h);p=np.ones((h,w,4));p[...,:3]=(A(c0)+(A(c1)-A(c0))*u[:,None])[:,None];p[...,3]=np.clip(f(u),0,1)[:,None];return p
iK=img('fx_coluna',vert(lambda u:.50*(1-u)**1.3,(1.,.42,.10),(.55,.02,.04)));iA=img('fx_anel',vert(lambda u:np.sin(pi*u**2.2)**1.4*.95,(.75,.06,.02),(1.,.74,.36)))
rs=np.random.default_rng(8);vv,uu=np.mgrid[0:128,0:64].astype(float);vv/=127;uu=uu/63*2-1
nz_=gf(rs.normal(size=(128,64)),(9,3));nz_/=nz_.std();lg=(.62*np.sin(pi*np.clip(vv*.86+.14,0,1))**.8*(1-vv)**.45+.03);wob=.16*np.sin(vv*7+.6)*vv
lb=np.exp(-((uu-wob)/lg)**2*1.6)*(1+.28*nz_)*np.clip(vv/.10,0,1)*np.clip((1-vv)/.15,0,1)*np.clip((1-abs(uu))/.12,0,1);iL=tex('fx_labareda',np.clip(lb,0,1)*.95,C0,C1)
lg2=.18+.60*vv**.8;ct=(np.exp(-(uu/(.45*lg2))**2)+.55*np.exp(-(uu/lg2)**2)*(1+.35*nz_))*vv**1.3*np.clip((1-abs(uu))/.2,0,1)*np.clip((1-vv)/.05,0,1);iT=tex('fx_cauda',np.clip(ct,0,1),C0,C1)
nf=gf(rs.normal(size=(128,128)),7);nf=nf/nf.std()+.5*gf(rs.normal(size=(128,128)),3)/gf(rs.normal(size=(128,128)),3).std();fa=np.clip((np.exp(-(rr/.55)**2)*(1+.30*nf)-.12),0,1)*fd*.72;pf=np.ones((128,128,4));pf[...,:3]=A([.055,.030,.040])+A([.30,.04,.02])*np.clip(fa-.45,0,1)[...,None];pf[...,3]=fa;iF=img('fx_fumaca',pf)
an=np.arctan2(yy,xx);franja=1+.05*np.sin(an*5+rr*7)+.03*np.sin(an*11-rr*12);rf=rr*franja   # bola: miolo claro, corpo em brasa e franja de chama
bola=np.clip(1.15*np.exp(-(rf/.30)**4)+.85*np.exp(-((rf-.46)/.14)**2)+.30*np.exp(-(rf/.62)**2),0,1)*np.clip((1-rr)/.45,0,1);iB=tex('fx_bola',bola,(.78,.04,.03),(1.,.78,.42))
iG,iS,iO=tex('fx_brilho',BRILHO*.9,C0,C1),tex('fx_clarao',CLARAO,C0,C1),tex('fx_onda',ONDA,C0,C1)
MC,MK,MA=mat('fx_circulo',iC,st=1.6),mat('fx_coluna',iK,st=1.3),mat('fx_anel',iA,st=1.6);ML,MT,MB=mat('fx_labareda',iL,st=1.8),mat('fx_cauda',iT,st=1.8),mat('fx_bola',iB,st=1.9);MG,MS,MO,MU=mat('fx_brilho',iG,st=1.4),mat('fx_clarao',iS,st=1.8),mat('fx_onda',iO,st=1.4),mat('fx_fumaca',iF,st=.8);MF=mat('fx_faisca',None,(1.,.34,.08),2.5);ME=mat('fx_olho',iG,st=2.)
es=np.clip(1.1*np.exp(-(rr/.26)**2)+.60*np.exp(-(rr*(1+.10*nf*rr)/.50)**2),0,1)*np.clip((1-rr)/.45,0,1)**1.3;MX=mat('fx_estouro',tex('fx_estouro',es,C0,C1),st=1.8)
gx,gy=np.meshgrid(np.linspace(0,1,128),np.linspace(-1,1,32));fv=1+.30*np.sin(gy*9+2*np.sin(gx*5))+.18*np.sin(gy*17+gx*6)   # vento: riscos claros que somem nas pontas
MV=mat('fx_vento',tex('fx_vento',np.clip(np.sin(pi*gx)**1.2*np.exp(-(gy/.50)**2)*fv,0,1)*np.clip((1-abs(gy))/.25,0,1)*.62,(.50,.53,.60),(.95,.96,1.)),st=1.)
nn=gf(rs.normal(size=(128,128)),9);nn/=nn.std();fa=np.clip(np.exp(-(rr/.52)**2)*(1+.20*nn)-.06,0,1)*np.clip((1-rr)/.45,0,1);pn=np.ones((128,128,4));pn[...,:3]=A([.34,.33,.36])+A([.22,.21,.22])*np.clip(fa*1.3,0,1)[...,None];pn[...,3]=fa*.27;MN_=mat('fx_nevoa',img('fx_nevoa',pn),st=.8)
# --- pecas
NV,NN=5,16;P7=[]   # sete planos fracos em direcoes espalhadas: a fumaca fica cheia de qualquer lado, sem virar estrela
for n in ((1,0,0),(0,1,0),(0,0,1),(1,1,1),(1,-1,1),(-1,1,1),(1,1,-1)):
    n=nz(A(n,float));a=nz(np.cross(n,(.31,.77,.55)));P7.append((a,np.cross(n,a)))
def helice(voltas,seg,larg):   # faixa de vento em espiral, raio 1, altura 0 a 1
    v=[];f=[];uv=[]
    for i in range(seg+1):
        u=i/seg;a=2*pi*voltas*u;ra=.86+.22*u
        for q,t in((-larg,.004),(larg,.996)):v.append([np.cos(a)*ra,np.sin(a)*ra,u*.55+q]);uv.append((.004+.992*u,t))
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(seg)],uv
HB=(0,-.05,.5);HC=(0,0,.008);NF=18;NL=7;rng=np.random.default_rng(31)
def tubo(k,r0,r1):
    v=[];f=[];uv=[]
    for j in(0,1):
        for i in range(k+1):a=2*pi*i/k;v.append([np.cos(a)*(r0,r1)[j],np.sin(a)*(r0,r1)[j],j]);uv.append((i/k,.004+.992*j))
    for i in range(k):f.append((i,i+1,i+k+2,i+k+1))
    return v,f,uv
def anel(k,a,b_):
    v=[];uv=[]
    for i in range(k+1):
        t=2*pi*i/k
        for r,w in((a,.004),(b_,.996)):v.append([np.cos(t)*r,np.sin(t)*r,0]);uv.append((i/k,w))
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)],uv
def lamina(n,larg):   # laminas cruzadas ao longo de -Y (0 a 1); v da textura cresce para a frente
    v=[];f=[];uv=[]
    for a in range(n):c,s=np.cos(pi*a/n),np.sin(pi*a/n);k=len(v);v+=[[-c*larg,0,-s*larg],[c*larg,0,s*larg],[c*larg,-1,s*larg],[-c*larg,-1,-s*larg]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
def fita(ph,voltas,seg,larg):   # fita em espiral que fecha na bola
    v=[];f=[];uv=[]
    for i in range(seg+1):
        z=i/seg;a=2*pi*voltas*z+ph;r=.35+.65*(1-z)**.7*np.sin(pi*min(z*2.2+.15,.5));w=larg*np.sin(pi*(z*.92+.04))**.7
        for q,t in((-w,.004),(w,.996)):v.append([np.cos(a)*r,-min(max(z+q,0),1),np.sin(a)*r]);uv.append((.5,.06+.88*t))
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(seg)],uv
def chama():   # tres laminas em pe, base na origem
    v=[];f=[];uv=[]
    for a in range(3):c,s=np.cos(pi*a/3)*.30,np.sin(pi*a/3)*.30;k=len(v);v+=[[-c,-s,0],[c,s,0],[c,s,1],[-c,-s,1]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
add('fx_circulo',([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],[(0,1,2,3)],UVQ),MC,HC);add('fx_coluna',tubo(28,.80,.86),MK,(0,0,0))
for i in range(3):add(f'fx_anel{i}',anel(36,.72,1.),MA,(0,0,.015))
for s in 'LR':add('fx_olho'+s,quads(.045,P3),ME,HB)
add('fx_carga',quads(.17,P3),MB,HB);add('fx_halo',quads(.24,P3),MG,HB);add('fx_aura',quads(.24,P3),MG,HB);add('fx_boca',quads(.27,P3),MS,HB)
add('fx_bola',quads(.17,P3+[((.707,.707,0),Z_),((.707,-.707,0),Z_)]),MB,HB);add('fx_rastro',lamina(3,1.),MT,HB)
for i in range(2):add(f'fx_fita{i}',fita(i*pi,1.3,28,.085),MT,HB)
for i in range(2):add(f'fx_puxa{i}',quads(.24,[(X_,Z_)]),MO,HB)
add('fx_estouro',quads(.17,P3+[((.707,.707,0),Z_),((.707,-.707,0),Z_)]),MX,HB);add('fx_clarao',quads(.27,P3),MS,HB);add('fx_onda',quads(.24,[(X_,Z_)]),MO,HB)
for i in range(NL):add(f'fx_labareda{i}',chama(),ML,(0,0,.01))
for i in range(4):add(f'fx_fumaca{i}',quads(.20,P3),MU,HB)
for i in range(NV):add(f'fx_vento{i}',helice(.80,26,.085),MV,HB)
for i in range(NN):add(f'fx_nevoa{i:02d}',quads(.36,P7),MN_,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Circulo','fx_circulo',MC),('FX_Coluna','fx_coluna',MK),('FX_Anel','fx_anel',MA),('FX_Olho','fx_olho',ME),('FX_Carga','fx_carga',MB),('FX_Halo','fx_halo',MG),('FX_Aura','fx_aura',MG),('FX_Boca','fx_boca',MS),('FX_Bola','fx_bola',MB),('FX_Rastro','fx_rastro',MT),('FX_Fita','fx_fita',MT),('FX_Puxa','fx_puxa',MO),('FX_Estouro','fx_estouro',MX),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Labareda','fx_labareda',ML),('FX_Fumaca','fx_fumaca',MU),('FX_Vento','fx_vento',MV),('FX_Nevoa','fx_nevoa',MN_),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
# olhos: acha o vermelho na textura do proprio modelo
im=[n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and any(l.to_socket.name=='Base Color' for l in n.outputs[0].links)][0];w_,h_=im.size;px=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h_,w_,4);uvl=o.data.uv_layers.active.data;hits={'L':[],'R':[]};E_X=RAL.apply(LAT)
for p in o.data.polygons:
    if dm[p.vertices[0]]!='Head':continue
    q=px[tuple((A([uvl[i].uv[:] for i in p.loop_indices]).mean(0)*[w_,h_]).astype(int)[::-1]%[h_,w_])]
    if q[0]>.35 and q[0]>2.2*q[1] and q[0]>2.2*q[2]:c=co[list(p.vertices)].mean(0);hits['L' if (c-H['Head'])@A([LAT[0],LAT[1],0])>0 else 'R'].append((c,A(p.normal[:])*p.area))
print('olhos',{k:(len(v),(sum(c for c,_ in v)/len(v)).round(3).tolist() if v else None) for k,v in hits.items()})
OLHO={k:sum(c for c,_ in v)/len(v)+nz(sum(m for _,m in v))*.008 for k,v in hits.items() if v}
# --- animacao
az=rng.uniform(0,2*pi,NF);sp1=rng.uniform(.5,1.2,NF);up1=rng.uniform(.7,1.7,NF);dirs=rng.normal(size=(NF,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));UP=[0,0,1.];vida=lambda q:np.sin(pi*np.clip((q-.09)/.82,0,1))
MIRA=A(ALVO_);LAB=[(0,.0,1.25,0)]+[(.17+.05*(i%2),i*2*pi/6+.3,.72+.18*((i*5)%3)/2,1.5+i%3) for i in range(6)]   # (raio, angulo, altura, atraso)
g_=lambda Q,X,b,p:X[b]+Q[b].apply(p-H[b])
def boca_(Q,X):return (g_(Q,X,'Head',BICO)*.45+g_(Q,X,'Jaw',QUEIXO)*.55)*.8+g_(Q,X,'Head',GARG)*.2
def fx(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    def olhos(e):
        if e>.02:
            for k,p in OLHO.items():put('fx_olho'+k,g_(Q,X,'Head',p),Q['Head'],e*(1+.12*sin(f*1.9)))
    def ondan(n,t0,d,R1,p=(0,0,0),z=.015):
        k=(f-t0)/d
        if 0<=k<=1:e=1-(1-k)**2.4;put(n,A(p)*[1,1,0]+[0,0,z],I,(R1*e,R1*e,1))
    def faiscas(t0,p,vel=1.,ids=range(NF),life=20):
        for i in ids:
            q=(f-t0-(i%5))/30;L=(life+(i%4)*4)/30
            if 0<=q<L:v=A([np.cos(az[i])*sp1[i],np.sin(az[i])*sp1[i],up1[i]])*vel;gv=A([0,0,-2.6]);put(f'fx_faisca{i:02d}',A(p)+v*q+gv*q*q/2,swing(UP,v+gv*q),(1-q/L)*1.15)
    def labaredas(t0,t1,p,R1,alt,ids=range(NL)):   # linguas de fogo que nascem, tremem e encolhem
        for i in ids:
            ra,an_,al_,dl=LAB[i];e=env(f,t0+dl,t0+dl+4,t1-9-dl,t1-dl)
            if e>0:put(f'fx_labareda{i}',A(p)*[1,1,0]+[np.cos(an_)*ra*R1,np.sin(an_)*ra*R1,.004],E3((5*sin(f*.55+i),5*sin(f*.47+i*2),f*2.+i*50)),(alt*(.65+.35*e)*e**.5,)*2+(alt*al_*e*(1+.13*sin(f*1.3+i*2.1)),))
    b=boca_(Q,X);d0=nz(Q['Head'].apply(EIXO))
    if clip=='Summon':
        s=env(f,0,12,112,130);put('fx_circulo',(0,0,.008),E3((0,0,f*1.0)),(.95*s,.95*s,1));s=env(f,8,24,92,96);pu=1+.05*sin(f*.7);put('fx_coluna',(0,0,0),E3((0,0,f*2)),(s*pu,s*pu,1.7*env(f,8,30,76,94)))
        ondan('fx_anel0',96,22,1.65);ondan('fx_anel1',72,14,.95);ondan('fx_anel2',117,20,1.2);faiscas(95,(0,0,.35),1.3);labaredas(66,104,(0,0,0),3.6,.46,range(1,NL));olhos(env(f,80,94,120,138)*(1+.7*max(0,1-abs(f-96)/5)))
        if 18<=f<88:
            for i in range(NF):q=(f*.022*(1+.4*sp1[i])+i/NF)%1;put(f'fx_faisca{i:02d}',A([np.cos(az[i]+q*2)*.70,np.sin(az[i]+q*2)*.70,q*1.2]),I,vida(q)*.9*env(f,18,26,80,88))
    if clip=='Attack':
        T0=FOGO;TI=T0+VOO;G1=GIRO[1]-2;olhos(env(f,8,24,TI+8,TI+28)*(1+.5*env(f,G1,T0-6,T0+2,TI)))
        ab=env(f,24,T0-8,T0-1,T0+1);ch=np.clip((f-24)/(T0-26),0,1);ondan('fx_anel2',17,16,1.05) if f<60 else ondan('fx_anel2',POUSO,16,.95)
        vo=P_vo(f);ab0=T0-4   # vento e fumaca: poeira na decolagem, redemoinho durante o giro, rajada quando as asas abrem, poeira no pouso
        for i in range(NV):
            q=(f-GIRO[0]-i*2.4)/12;n=int(q//1);ult=int((GIRO[1]+2-GIRO[0]-i*2.4)//12)
            if 0<=q and n<ult:u=q-n;e=vida(u);put(f'fx_vento{i}',(0,0,vo+.02+.13*i*1.1+.16*u),E3((4*sin(i*2),4*np.cos(i*3),_gang(f)*1.5+f*5+i*137)),((.40+.22*u+.03*i)*e**.5,)*2+(1.05*e,))
            q=(f-ab0-i*.6)/11
            if 0<=q<1:e=vida(q);put(f'fx_vento{i}',(0,0,vo+.10+.12*i),E3((7*sin(i*2),7*np.cos(i*3),f*17+i*72)),((.35+.85*q**.7)*e**.4,)*2+(1.0*e,))
        def nevoa(i,q,p,t):
            if 0<q<1:put(f'fx_nevoa{i:02d}',p,E3((q*50+i*30,i*50,q*70+i*20)),t*(.55+.95*q)*np.clip(q/.16,0,1)*np.clip((1-q)/.5,0,1)**.7)
        for i in range(NN):
            an_=i*2*pi/NN*3+.4;ds=A([np.cos(an_),np.sin(an_),0]);k=1+.25*sin(i*2.7)
            if i%2==0:q=(f-17-(i%3))/15;nevoa(i,q,ds*(.16+.62*k*max(q,0)**.6)+[0,0,.05+.10*max(q,0)],.95)
            s0=GIRO[0]+1+i*.45 if i%2 else 36+i*.6
            while s0+14<=T0-6.5:   # sai do corpo girando e e jogada para fora
                q=(f-s0)/14
                if 0<q<1:a_=np.radians(float(ATK(s0)['gi'][0]))+i*2.4+q*2.6;ra=.20+.55*q**.7*k;nevoa(i,q,A([np.cos(a_)*ra,np.sin(a_)*ra,vo+.28+.42*((i*5)%7)/6+.12*q]),.95)
                s0+=16
            q=(f-ab0-(i%4)*.5)/20;nevoa(i,q,ds*(.18+.95*k*max(q,0)**.5)+[0,0,vo+.45+.28*sin(i*1.9)+.10*q],1.10)
            if i%2:q=(f-POUSO-(i%3))/16;nevoa(i,q,ds*(.16+.55*k*max(q,0)**.6)+[0,0,.05+.10*max(q,0)],.85)
        if f<T0 and ab>0:put('fx_carga',b+d0*.02,E3((f*8,f*6,0)),ab*(.22+.55*ch**1.3)*(1+.09*sin(f*2.3)));put('fx_aura',b+d0*.02,E3((0,f*4,0)),ab*(.35+.75*ch)*(1+.12*sin(f*1.7+1)))
        bt=max(0,1-abs(f-T0-.5)/3.2)
        if bt>0:put('fx_boca',b+d0*.06,swing(UP,d0)*E3((0,0,f*17)),1.45*bt)
        for i in range(2):
            q=((f-G1)/9+i/2)%1
            if G1<=f<T0-3:put(f'fx_puxa{i}',b+d0*.03,swing([0,-1,0],d0)*E3((16*(1-2*i),0,14*(2*i-1))),.62*(1-q)**1.1*np.sin(pi*min(q*1.6+.15,1))**.5*env(f,G1,G1+3,T0-6,T0-3))
        if 26<=f<G1:   # brasas que ficam no ar pelo caminho da boca durante o giro
            for i in range(NF):
                k=(f*1+i*5)%15;s0=f-k
                if s0>=24:put(f'fx_faisca{i:02d}',_boca(clip,s0)+dirs[i]*.05+A([0,0,-.006*k])+dirs[i]*.010*k,E3((i*40,i*70,0)),vida((k+.5)/15)*1.5*min(1,(G1-1-f)/4))
        if G1<=f<T0-1:
            for i in range(NF):q=((f-G1)/12+i/NF)%1;d=dirs[i]*A([1,-np.sign(dirs[i][1]),1]);put(f'fx_faisca{i:02d}',b+d*.42*(1-q)**1.3,swing(UP,-d),vida(q)*.70*env(f,G1,G1+3,T0-5,T0-1))
        if T0<=f<=TI:
            p0=_boca(clip,T0);k=min((f-T0+.4)/VOO,1);v=MIRA-p0;L=np.linalg.norm(v);dn=v/L;p=p0+v*k+A([0,0,.05*sin(pi*k)]);qd=swing([0,-1,0],dn);cp=min(L*k,.62)
            put('fx_rastro',p-dn*cp*.94+dn*.05,qd*R.from_rotvec([0,f*.8,0]),(.17,max(cp,.02),.17))
            if f<TI:
                put('fx_bola',p,E3((f*31,f*23,0)),1.02+.08*sin(f*2.));put('fx_halo',p,E3((0,f*9,0)),1.15)
                for i in range(2):put(f'fx_fita{i}',p-dn*cp*.80,qd*R.from_rotvec([0,-f*.75,0]),(.105,max(cp*.86,.02),.105))
        u=(f-TI)/13
        if 0<=u<=1:e=(1-u)**.8*min(1,(f-TI+1)/2);put('fx_estouro',MIRA,E3((f*9,f*5,0)),2.9*e);put('fx_clarao',MIRA,E3((f*13,0,f*7)),2.5*(1-u)**1.4*min(1,(f-TI+1)/2));put('fx_onda',MIRA,I,(.5+3.0*(1-(1-u)**2))*(1 if u<.6 else (1-u)/.4))
        ondan('fx_anel0',TI+1,18,.95,MIRA,.012);ondan('fx_anel1',TI+6,18,.70,MIRA,.018);labaredas(TI+1,TI+38,MIRA,1.,.62)
        for i in range(4):
            q=(f-TI-3-i*3)/26
            if 0<=q<1:put(f'fx_fumaca{i}',MIRA*[1,1,0]+A([.13*np.cos(i*1.9),.13*np.sin(i*1.9),.30+.10*i+.42*q]),E3((q*40,i*50,q*60)),(.6+1.1*q)*np.clip(q/.18,0,1)*np.clip((1-q)/.45,0,1)**.7)
        for i in range(NF):
            q=(f-TI)/24
            if 0<=q<1:d=nz([np.cos(az[i]),.35+.5*sp1[i]*np.sin(az[i]),abs(np.sin(az[i]))+.35]);put(f'fx_faisca{i:02d}',MIRA+d*(.06+.85*sp1[i]*q)+A([0,0,-.62*q*q]),swing(UP,d-A([0,0,.8*q])),(1-q)*1.3)
    if clip=='Damage':faiscas(1,(0,-.24,.55),.9,range(9),10)
    if clip=='Destroy':
        faiscas(1,(0,-.24,.55),1.,range(9),12);ondan('fx_anel0',54,18,1.05);ondan('fx_anel1',102,16,1.0);olhos(env(f,24,33,44,64)*(.35 if f in(47,48,53,57,58) else 1))
        s=env(f,62,76,106,119);put('fx_circulo',(0,0,.008),E3((0,0,-f*1.1)),(.92*s,.92*s,1));s=env(f,62,76,118,119);put('fx_coluna',(0,0,0),E3((0,0,-f*2)),(s,s,.75*env(f,68,84,102,117)));labaredas(72,117,(0,0,0),3.4,.42,range(1,NL))
        for i in range(4):
            q=(f-66-i*9)/30
            if 0<=q<1 and f<118:put(f'fx_fumaca{i}',A([.32*np.cos(i*2.1+.5),.30*np.sin(i*2.1+.5),.15+.50*q]),E3((q*30,i*50,q*50)),(.8+1.1*q)*np.clip(q/.2,0,1)*np.clip((1-q)/.5,0,1)**.7)
        if 70<=f<=118:
            for i in range(NF):q=((f-70)*.026*(1+.3*sp1[i])+i/NF)%1;put(f'fx_faisca{i:02d}',A([np.cos(az[i])*.6*sp1[i],np.sin(az[i])*.6*sp1[i],q*1.05]),I,vida(q)*env(f,70,78,108,118))
    if f in(0,CL[clip][1]):
        for k in r:
            if k!='fx_shield':r[k]=(r[k][0],r[k][1],(1e-4,)*3)
    return r
_gang=lambda f:float(np.interp(f,_GT,_GA))
P_vo=lambda f:float(CL['Attack'][0](f)['vo'][0])
def _boca(clip,f):return boca_(*quadro(clip,f))
json.dump(dict(T0=FOGO,V=VOO,z=float(-_boca('Attack',FOGO)[1])),open('/root/w/red/alvo.json','w'))
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
