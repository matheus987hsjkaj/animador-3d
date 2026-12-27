# sopro de chamas do La Jinn ("Masei Kaen"): brasas entram na boca, jato de fogo que alarga ate o alvo e fumaca verde do genio em volta
from scipy.ndimage import gaussian_filter as gf
esc=escudo(SH,SHY);rng=np.random.default_rng(7)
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
def fum(seed):
    n=fbm(128,128,(15,7,3),seed);a=np.clip(1.02-rr*1.35+(n-.5)*1.5,0,1)*np.clip((1-rr)/.25,0,1);p=np.ones((128,128,4));k=np.clip(a*.7+n*.45,0,1);p[...,:3]=np.stack([np.interp(k,[0,.5,1],c) for c in([.03,.13,.42],[.14,.34,.66],[.08,.19,.40])],-1);p[...,3]=np.clip(a*.80,0,1);return img('fx_fumaca',p)
MS=mat('fx_fumaca',fum(11),st=.80)
HB=(0,-.05,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
NP=30;NL=8;NB=14;NF=12
for i in range(NP):add(f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}",quads(.5,P3),MB2 if i%3==0 else MB1,HB)
def planos(n,p0=.16):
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
for i in range(NF):add(f'fx_fumaca{i:02d}',quads(.5,P3),MS,HB)
add('fx_brilho0',quads(.5,P3),MG,HB);add('fx_brilho1',quads(.5,P3),MG,HB)
for i in range(NB):add(f'fx_brasa{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Fogo','fx_fogo',MB1),('FX_Quente','fx_quente',MB2),('FX_Fumaca','fx_fumaca',MS),('FX_Jato','fx_jato',MJ_),('FX_Chamas','fx_chama',ML),('FX_Chamas2','fx_chamb',ML2),('FX_Brilho','fx_brilho',MG),('FX_Brasas','fx_brasa',MF)),esc,SHY)
for q in bpy.data.objects:
    if q.name.startswith('FX_'):q.data.shade_smooth()
PN=[f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}" for i in range(NP)];rot=[R.from_rotvec(rng.normal(size=3)*1.3) for _ in range(300)];rv=rng.uniform(-1,1,(300,3));dirs=rng.normal(size=(NB,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
# chamas do chao: posicao e quadro em que o sopro passa por elas
LG_=[];
for i in range(NL):
    k=i/(NL-1);q=2*pi*i/NL;LG_.append((A([.24*np.cos(q)*(.6+.4*abs(rv[i,0])),-2.08+.20*np.sin(q)+.05*rv[i,1],0]),FIRE+13+9*k,.24+.08*abs(rv[i,2])))
vo=1.8/8
def boca_de(f):
    Q,X=quadro('Attack',int(np.clip(round(f),0,CL['Attack'][1])));q=Q['Head'];return X['Head']+q.apply(GARG-H['Head']),X['Head']+q.apply(BOCA+EIXO*.004-H['Head'])
_mb={}
def fumaca(put,f,mb,tg):
    # antes: fios de fumaca sobem em espiral da cauda ate a boca; no sopro: saem pelas bordas do fogo
    for i in range(NF):
        if 8<=f<FIRE:
            q=((f-8)/18+i/NF)%1;a=2*pi*(q*1.4+i/3);w=(1-q)**.9;b0=A([.05,.10,.10]);c=b0+(mb-b0)*q**1.1;rai=.40*np.sin(pi*min(q*.9+.12,1))**.8*w**.35
            put(f'fx_fumaca{i:02d}',c+A([rai*np.cos(a),rai*np.sin(a)*.8,0]),rot[i]*R.from_rotvec([0,.06*f,.05*f]),(.05+.17*np.sin(pi*q))*env(f,8,16,FIRE-4,FIRE))
        elif FIRE+2<=f<END+16:
            q=((f-FIRE)/15+i/NF)%1;k=min(1.,max(0.,(f-FIRE)/9));d_=tg-mb;p=mb+d_*(.12+.85*q)*k;a=2.4*i+f*.12;rai=.05+.20*q
            put(f'fx_fumaca{i:02d}',p+A([rai*np.cos(a),0,rai*abs(np.sin(a))+.10*q]),rot[i]*R.from_rotvec([0,.05*f,.07*f]),(.08+.24*q)*np.sin(pi*q)**.6*env(f,FIRE+2,FIRE+8,END,END+16))
def alvo(f):return CL['Attack'][0](f)['mx']
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]))
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    if clip!='Attack':return r
    if f not in _mb:_mb.update({k:boca_de(k) for k in range(CL['Attack'][1]+1)})
    g0,mb=_mb[f];tg=alvo(f);d=nz(tg-g0)
    c=env(f,15,FIRE-3,END-2,END+4);fl=1+.10*np.sin(f*2.3)+.07*np.sin(f*5.1);put('fx_brilho0',g0*.35+mb*.65,rot[f%7],c*(.035+.09*env(f,FIRE-2,FIRE+1,END,END+3))*fl)
    fumaca(put,f,mb,tg)
    # brasas sugadas para a boca, depois soltas no ar
    for i in range(NB):
        if 14<=f<FIRE-2:
            q=((f-14)/14+i/NB)%1;v=dirs[i]*A([1,1,1])-A([0,.55,0]);p=mb+v*.34*(1-q)**1.4;put(f'fx_brasa{i:02d}',p,swing([0,0,1],-v),np.sin(pi*q)*.8*env(f,14,20,FIRE-6,FIRE-2))
        elif FIRE+4<=f<END+20:
            q=((f-FIRE)/20+i/NB)%1;k=(i*7+int((f-FIRE)/20+i/NB))%NL;p0,t0,h=LG_[k]
            if f>t0:put(f'fx_brasa{i:02d}',p0+A([.12*rv[i,0]*q,.1*rv[i,1]*q,.10+.75*q]),rot[i],np.sin(pi*q)*.9*env(f,FIRE+4,FIRE+10,END+6,END+20))
    # sopro: bolas de fogo sucessivas, da boca ate onde a cabeca aponta
    fim=CL['Attack'][1]
    for k in range(int((END-FIRE)/.52)):
        t0=FIRE+k*.52;a=f-t0
        if a<0:continue
        g1,m1=_mb[min(int(round(t0)),fim)];g2,m2=_mb[min(f,int(END))];t1=alvo(t0)*.45+alvo(min(f,END))*.55;m1=m1*.45+m2*.55;dd=t1-m1;L=np.linalg.norm(dd);T1=L/vo;vida=T1+7
        if a>vida:continue
        u=min(a/T1,1);p=m1+dd*u;s=.065+.30*u**.8;jit=rv[k%300]*.040*u
        if a>T1:w=(a-T1)/7;p=t1+A([rv[k%300][0]*.42*w,-.30*w+.2*rv[(k+9)%300][1]*w,.10+.38*w]);s=.40*(1-w)**.8+.02
        n_=PN[k%NP];put(n_,p+jit+A([0,0,.02]),rot[k%300]*R.from_rotvec([.12*a,.09*a,0]),s*(1.+.18*rv[k%300][2])*(.85 if 'quente' in n_ else 1.12))
    if FIRE<=f<=END+5:
        L=np.linalg.norm(tg-g0);hd=np.clip((f-FIRE+1)/9,0,1);tl=np.clip((f-END)/5,0,1);q_=swing([0,0,1],d)
        for i in range(2):w=(.27-.07*i)*(1-.8*tl)*(1+.12*np.sin(f*1.9+i*2));put(f'fx_jato{i}',g0+d*L*tl*.8,q_*R.from_rotvec([0,0,f*(.9-1.7*i)]),(w,w,L*max(hd-tl*.8,.01)*1.04))
        if f>=FIRE+6:put('fx_brilho1',tg+A([0,0,.10]),rot[f%9],  .55*env(f,FIRE+6,FIRE+12,END+2,END+5)*fl)
    fim=CL['Attack'][1]
    for i,(p,t0,h) in enumerate(LG_):
        a=f-t0
        if a<=0:continue
        e=np.interp(a,[0,5,9],[0,1.15,1.])*np.interp(f,[END+4+i*.35,min(END+20+i*.25,fim-1)],[1,0]);hh=h*e*(1+.20*np.sin(f*1.1+i*1.7)+.12*np.sin(f*2.3+i));put(CN[i],p,R.from_rotvec([.10*np.sin(f*.7+i),.12*np.sin(f*.9+i*2),i*1.1+.25*np.sin(f*.5+i)]),(h*1.15*e**.6 if e>0 else 0,h*1.15*e**.6 if e>0 else 0,hh))
    return r
