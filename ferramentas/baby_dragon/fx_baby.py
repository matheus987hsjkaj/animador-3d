# "Dragon Breath" (nome japones do ataque no anime): brasas entram na boca, sopro de fogo ate o alvo, foguinhos no chao e, no fim, um soluco de fumaca. Texturas de fogo do Chaos Emperor Dragon
from scipy.ndimage import gaussian_filter as gf
esc=escudo(SH,SHY);rng=np.random.default_rng(11)
def cor(a):  # densidade -> vermelho escuro, laranja, amarelo, quase branco
    k=np.clip(a,0,1);return np.stack([np.interp(k,[0,.25,.55,.8,1],c) for c in([.45,.95,1.,1.,1.],[.02,.16,.46,.80,.97],[.0,.01,.05,.25,.75])],-1)
def ftex(nme,a,al=None):p=np.ones((*a.shape,4));p[...,:3]=cor(a);p[...,3]=np.clip(a*1.7 if al is None else al,0,1);return img(nme,p)
def fbm(h,w,s,seed,ax=(1,1),m=('reflect','wrap')):
    r=np.random.default_rng(seed);q=0
    for i,k in enumerate(s):n=gf(r.normal(size=(h,w)),(k*ax[0],k*ax[1]),mode=m);q=q+n/n.std()*.6**i
    return (q-q.min())/(q.max()-q.min())
yy,xx=np.mgrid[0:128,0:128]/63.5-1;rr=np.hypot(xx,yy)
def bola(seed,cheio):
    n=fbm(128,128,(13,6,3),seed);a=np.clip(cheio-rr*1.25+(n-.5)*1.25,0,1);return a*np.clip((1-rr)/.18,0,1)
def lingua(seed):
    v,u=np.mgrid[0:128,0:64].astype(float);v/=127;u=u/31.5-1;n=fbm(128,64,(9,4,2),seed,(2.4,1));c=.18*np.sin(v*5+seed)*v;a=0
    for c0,l0,h0 in((-.42,.42,.55),(.05,.55,.98),(.46,.40,.68)) if seed%2 else ((-.30,.55,.92),(.34,.48,.70),(.62,.25,.42)):
        q=v/h0;w=l0*np.clip(1-q,0,1)**.6*(.55+.45*np.sin(pi*np.clip(q*.8+.25,0,1)))+.02;a=np.maximum(a,np.clip(1.1-abs(u-c0-c*(.6+c0)-.10*np.sin(v*9+seed+c0*7)*v)/w+(n-.5)*1.3*(v+.2),0,1)*(q<1.05)*np.clip((1.05-q)/.2,0,1))
    a=a*np.clip((1-v)/.12,0,1)*np.clip((1-abs(u))/.1,0,1)*np.clip(v/.05,0,1);return a*(1-.35*v)
def jato(seed):
    v,u=np.mgrid[0:256,0:64].astype(float);v/=255;u=u/31.5-1;n=fbm(256,64,(8,4,2),seed,(4,1));a=np.clip(.98-abs(u)*1.25-.35*v+(n-.5)*1.5,0,1)*np.clip((1-abs(u))/.15,0,1);return a*np.clip(v/.02,0,1)*np.clip((1-v)/.15,0,1)
MB1=mat('fx_fogo1',ftex('fx_fogo1',bola(3,1.02)*.80),st=1.25);MB2=mat('fx_fogo2',ftex('fx_fogo2',bola(8,1.22)),st=1.5);ML=mat('fx_chama',ftex('fx_chama',lingua(2)),st=1.4);ML2=mat('fx_chamb',ftex('fx_chamb',lingua(5)),st=1.4);MJ_=mat('fx_jato',ftex('fx_jato',jato(5)),st=1.6)
g_=(np.exp(-(rr/.25)**2)+.45*np.exp(-(rr/.55)**2))*np.clip((1-rr)/.25,0,1);MG=mat('fx_brilho',ftex('fx_brilho',g_*.95,g_*.9),st=1.5);MF=mat('fx_brasa',None,(1.,.42,.06),2.6)
def nuvem(seed):   # fumaca clara e macia
    n=fbm(128,128,(16,8,4),seed);a=np.clip(1.05-rr*1.25+(n-.5)*.9,0,1)*np.clip((1-rr)/.2,0,1);c=.30+.45*np.clip(n*.8+(yy+1)*.18,0,1);p=np.ones((128,128,4));p[...,0]=c;p[...,1]=c*.97;p[...,2]=c*.95;p[...,3]=np.clip(a*1.1,0,.80);return img('fx_fumaca',p)
MS=mat('fx_fumaca',nuvem(21),st=1.)
HB=(0,-.05,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];NP=33;NL=10;NB=14;NS=9
PN=[f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}" for i in range(NP)]
for i in range(NP):add(PN[i],quads(.5,P3),MB2 if i%3==0 else MB1,HB)
def planos(n,p0=.13):
    v=[];f=[];uv=[]
    for a in range(n):
        c,q=np.cos(pi*a/n),np.sin(pi*a/n);b0=len(v)
        for j in range(9):z=j/8;w=.5*(p0+(1-p0)*z**.8);v+=[[-c*w,-q*w,z],[c*w,q*w,z]];uv+=[(.01,z*.98+.01),(.99,z*.98+.01)]
        for j in range(8):f.append((b0+2*j,b0+2*j+1,b0+2*j+3,b0+2*j+2))
    return v,f,uv
for i in range(2):add(f'fx_jato{i}',planos(3),MJ_,HB)
def cham(k):
    v=[];f=[];uv=[]
    for a in range(k):c,q=np.cos(pi*a/k+.4),np.sin(pi*a/k+.4);b=len(v);v+=[[-c*.42,-q*.42,0],[c*.42,q*.42,0],[c*.42,q*.42,1],[-c*.42,-q*.42,1]];f.append((b,b+1,b+2,b+3));uv+=UVQ
    return v,f,uv
CN=[f"fx_cham{'ab'[i%2]}{i:02d}" for i in range(NL)]
for i in range(NL):add(CN[i],cham(2),ML2 if i%2 else ML,HB)
for i in range(2):add(f'fx_brilho{i}',quads(.5,P3),MG,HB)
for i in range(NS):add(f'fx_fumaca{i}',quads(.5,P3),MS,HB)
for i in range(NB):add(f'fx_brasa{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Fogo','fx_fogo',MB1),('FX_Quente','fx_quente',MB2),('FX_Jato','fx_jato',MJ_),('FX_Chamas','fx_chama',ML),('FX_Chamas2','fx_chamb',ML2),('FX_Brilho','fx_brilho',MG),('FX_Fumaca','fx_fumaca',MS),('FX_Brasas','fx_brasa',MF)),esc,SHY)
for q in bpy.data.objects:
    if q.name.startswith('FX_'):q.data.shade_smooth()
rot=[R.from_rotvec(rng.normal(size=3)*1.3) for _ in range(300)];rn=rng.uniform(-1,1,(300,3));dirs=rng.normal(size=(NB,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
LG_=[]   # foguinhos do chao: posicao e quadro em que o sopro chega
for i in range(NL):
    k=i/(NL-1);LG_.append((A([(.06+.22*k)*(1 if i%2 else -1)*(.45+.55*abs(rn[i,0])),-1.30-.98*k+.05*rn[i,1],0]),FIRE+9+20*k**.9,.17+.17*k+.07*rn[i,2]))
vo=1.9/8;alvo=lambda f:CL['Attack'][0](f)['mx']
def boca_de(clip,f):
    Q,X=quadro(clip,int(np.clip(round(f),0,CL[clip][1])));q=Q['Head'];return X['Head']+q.apply(GARG-H['Head']),X['Head']+q.apply(BOCA+EIXO*.01-H['Head'])
_mb={};env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));UP=[0,0,1.];SOL=END+9   # quadro do soluco
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);fim=CL[clip][1]
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    if clip in('Damage','Destroy'):   # faiscas curtas da pancada
        for i in range(9):
            q=(f-1-i%2)/10
            if 0<=q<1:v=nz(dirs[i]*A([1,.6,.8])+A([0,-.35,.35]));put(f'fx_brasa{i:02d}',A([0,-.20,.66])+v*(.05+.42*(1-(1-q)**2))+A([0,0,-.22*q*q]),swing(UP,v-A([0,0,.7*q])),(1-q)*1.2)
    if clip=='Attack':
        if f not in _mb:_mb.update({k:boca_de(clip,k) for k in range(fim+1)})
        g0,mb=_mb[f];tg=alvo(f);d=nz(tg-g0);c=env(f,14,FIRE-3,END-1,END+4);fl=1+.10*np.sin(f*2.3)+.07*np.sin(f*5.1);put('fx_brilho0',g0*.45+mb*.55,rot[f%7],c*(.12+.13*env(f,FIRE-8,FIRE,END,END+3))*fl)
        for i in range(NB):   # brasas sugadas para a boca, depois soltas no ar
            if 13<=f<FIRE-2:
                q=((f-13)/12+i/NB)%1;v=dirs[i]*A([1,1,1])-A([0,.55,0]);put(f'fx_brasa{i:02d}',mb+v*.30*(1-q)**1.4,swing(UP,-v),np.sin(pi*np.clip((q-.09)/.82,0,1))*.8*env(f,13,19,FIRE-6,FIRE-2))
            elif FIRE+6<=f<END+16:
                q=((f-FIRE)/18+i/NB)%1;k=(i*7+int((f-FIRE)/18+i/NB))%NL;p0,t0,h=LG_[k]
                if f>t0:put(f'fx_brasa{i:02d}',p0+A([.12*rn[i,0]*q,.1*rn[i,1]*q,.08+.55*q]),rot[i],np.sin(pi*np.clip((q-.09)/.82,0,1))*.85*env(f,FIRE+6,FIRE+12,END+4,END+16))
        for k in range(int((END-FIRE)/.50)):   # bolas de fogo sucessivas, da boca ate onde a cabeca aponta
            t0=FIRE+k*.50;a=f-t0
            if a<0:continue
            g1,m1=_mb[min(int(round(t0)),fim)];g2,m2=_mb[min(f,int(END))];t1=alvo(t0)*.45+alvo(min(f,END))*.55;m1=m1*.45+m2*.55;dd=t1-m1;L=np.linalg.norm(dd);T1=L/vo;vida=T1+6
            if a>vida:continue
            u=min(a/T1,1);p=m1+dd*u;s=.075+.33*u**.8;jit=rn[k%300]*.045*u
            if a>T1:w=(a-T1)/6;p=t1+A([rn[k%300][0]*.36*w,-.25*w+.2*rn[(k+9)%300][1]*w,.06+.32*w]);s=.41*(1-w)**.8+.02
            n_=PN[k%NP];put(n_,p+jit+A([0,0,.02]),rot[k%300]*R.from_rotvec([.12*a,.09*a,0]),s*(1.+.18*rn[k%300][2])*(.85 if 'quente' in n_ else 1.12))
        if FIRE<=f<=END+5:
            L=np.linalg.norm(tg-g0);hd=np.clip((f-FIRE+1)/8,0,1);tl=np.clip((f-END)/5,0,1);q_=swing(UP,d)
            for i in range(2):w=(.34-.09*i)*(1-.8*tl)*(1+.12*np.sin(f*1.9+i*2));put(f'fx_jato{i}',g0+d*L*tl*.8,q_*R.from_rotvec([0,0,f*(.9-1.7*i)]),(w,w,L*max(hd-tl*.8,.01)*1.03))
            if f>=FIRE+6:put('fx_brilho1',tg+A([0,0,.08]),rot[f%9],.62*env(f,FIRE+6,FIRE+12,END+2,END+5)*fl)
        for i,(p,t0,h) in enumerate(LG_):
            a=f-t0
            if a<=0:continue
            e=np.interp(a,[0,5,9],[0,1.15,1.])*np.interp(f,[END+4+i*.4,END+14+i*.4],[1,0]);hh=h*e*(1+.20*np.sin(f*1.1+i*1.7)+.12*np.sin(f*2.3+i));w=h*1.15*e**.6 if e>0 else 0;put(CN[i],p,R.from_rotvec([.10*np.sin(f*.7+i),.12*np.sin(f*.9+i*2),i*1.1+.25*np.sin(f*.5+i)]),(w,w,hh))
        for i in range(NS):   # fumaca: dois fios pelo nariz enquanto carrega e a baforada do soluco
            if i<4:
                a=(f-6-(i//2)*4)/12
                if 0<=a<1:Qh,Xh=quadro(clip,6+(i//2)*4+2);p0=Xh['Head']+Qh['Head'].apply(NARIZ+[.026*(1 if i%2 else -1),0,0]-H['Head']);put(f'fx_fumaca{i}',p0+A([.05*(1 if i%2 else -1),-.10,.02])*a**.7+A([0,0,.13*a*a]),rot[i]*R.from_rotvec([0,.6*a,.3*a]),(.03+.09*a**.7)*np.sin(pi*(a*.88+.1))**.7)
            a=(f-SOL-(i%3))/12
            if 0<=a<1 and f<fim-1:g1,m1=_mb[SOL];e_=nz(m1-g1)*.6+A([0,-.4,.1]);put(f'fx_fumaca{i}',m1+e_*.26*(1-(1-a)**2)*(.6+.5*abs(rn[i,0]))+rn[i+20]*.06*a+A([0,0,.18*a*a]),rot[i+9]*R.from_rotvec([.5*a,.7*a,0]),(.05+.15*a**.6)*(1-a)**.45)
    if f in(0,fim):
        for b in r:
            if b!='fx_shield':r[b]=(r[b][0],r[b][1],(1e-4,)*3)
    return r
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
