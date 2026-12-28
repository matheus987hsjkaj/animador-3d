# fogo pelas narinas: brasas e ar sugados, dois jatos que saem separados e se juntam no alvo, estouro, chamas no chao e fiapos de fumaca no fim
from scipy.ndimage import gaussian_filter as gf
esc=escudo(SH,SHY);rng=np.random.default_rng(11);ALVO_=A([0,-2.3,.42])
def cor(a):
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
def jato(seed):
    v,u=np.mgrid[0:256,0:64].astype(float);v/=255;u=u/31.5-1;n=fbm(256,64,(8,4,2),seed,(4,1));a=np.clip(1.05-abs(u)*1.2-.30*v+(n-.5)*1.4,0,1)*np.clip((1-abs(u))/.15,0,1);return a*np.clip(v/.01,0,1)*np.clip((1-v)/.12,0,1)
MB1=mat('fx_fogo1',ftex('fx_fogo1',bola(3,1.02)*.80),st=1.25);MB2=mat('fx_fogo2',ftex('fx_fogo2',bola(8,1.22)),st=1.5);ML=mat('fx_chama',ftex('fx_chama',lingua(2)),st=1.4);MJ_=mat('fx_jato',ftex('fx_jato',jato(5)),st=1.7)
g_=(np.exp(-(rr/.25)**2)+.45*np.exp(-(rr/.55)**2))*np.clip((1-rr)/.25,0,1);MG=mat('fx_brilho',ftex('fx_brilho',g_*.95,g_*.9),st=1.5);MF=mat('fx_brasa',None,(1.,.42,.06),2.6);MO=mat('fx_onda',ftex('fx_onda',np.clip(ONDA,0,1)*.8,np.clip(ONDA,0,1)*.8),st=1.4)
f_=bola(21,.85);p_=np.ones((128,128,4));p_[...,:3]=.34;p_[...,3]=f_*.75;MS_=mat('fx_fumo',img('fx_fumo',p_),st=.8)
HB=(0,-.05,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];NP=36;NL=10;NB=16;NC=6;LAD=(('L',1),('R',-1))
for i in range(NP):add(f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}",quads(.5,P3),MB2 if i%3==0 else MB1,HB)
ARCO=.085   # quanto cada jato abre para o lado no meio do caminho
def tubo_jato(q,n=3,p0=.10):   # ao longo de Z (0 a 1), curvo para o lado da narina; vira para o alvo sem girar em torno de si
    v=[];f=[];uv=[]
    for a in range(n):
        c,s=np.cos(pi*a/n+.5),np.sin(pi*a/n+.5);b0=len(v)
        for j in range(13):z=j/12;w=.115*(p0+(1-p0)*z**.75);x0=q*ARCO*np.sin(pi*z)**.9;v+=[[x0-c*w,-s*w,z],[x0+c*w,s*w,z]];uv+=[(.01,z*.98+.01),(.99,z*.98+.01)]
        for j in range(12):f.append((b0+2*j,b0+2*j+1,b0+2*j+3,b0+2*j+2))
    return v,f,uv
for s,q in LAD:add('fx_jato'+s,tubo_jato(q),MJ_,HB);add('fx_nucleo'+s,tubo_jato(q),MJ_,HB)
def cham(k):
    v=[];f=[];uv=[]
    for a in range(k):c,q=np.cos(pi*a/k+.4),np.sin(pi*a/k+.4);b=len(v);v+=[[-c*.42,-q*.42,0],[c*.42,q*.42,0],[c*.42,q*.42,1],[-c*.42,-q*.42,1]];f.append((b,b+1,b+2,b+3));uv+=UVQ
    return v,f,uv
for i in range(NL):add(f'fx_chama{i:02d}',cham(2),ML,HB)
for s,_ in LAD:add('fx_brilho'+s,quads(.5,P3),MG,HB)
add('fx_brilhoA',quads(.5,P3),MG,HB);add('fx_onda0',quads(.5,[(X_,Z_)]),MO,HB);add('fx_ondac',quads(.5,[(X_,Y_)]),MO,HB)
for i in range(NB):add(f'fx_brasa{i:02d}',FAI,MF,HB)
for i in range(NC):add(f'fx_fumo{i}',quads(.5,P3),MS_,HB)
H0=monta_fx((('FX_Fogo','fx_fogo',MB1),('FX_Quente','fx_quente',MB2),('FX_Jato','fx_jato',MJ_),('FX_Nucleo','fx_nucleo',MJ_),('FX_Chamas','fx_chama',ML),('FX_Brilho','fx_brilho',MG),('FX_Onda','fx_onda',MO),('FX_Brasas','fx_brasa',MF),('FX_Fumo','fx_fumo',MS_)),esc,SHY)
for q in bpy.data.objects:
    if q.name.startswith('FX_'):q.data.shade_smooth()
PN=[f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}" for i in range(NP)];rot=[R.from_rotvec(rng.normal(size=3)*1.3) for _ in range(300)];rv=rng.uniform(-1,1,(300,3));dirs=rng.normal(size=(NB,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));VO=7.
_n={}
def nar(clip,f):
    f=int(np.clip(round(f),0,CL[clip][1]))
    if (clip,f) not in _n:Q,X=quadro(clip,f);_n[clip,f]={s:X['Head']+Q['Head'].apply(NAR[s]-H['Head']) for s,_ in LAD},Q['Head'].apply(EIXO)
    return _n[clip,f]
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    if clip in('Damage','Destroy') and 1<=f<=12:
        for i in range(8):v=dirs[i]*A([1,.7,.8])+A([0,-.2,.35]);k=(f-1)/11;put(f'fx_brasa{i:02d}',A([0,-.20,.60])+v*.42*k-A([0,0,.25*k*k]),swing([0,0,1],v),(1-k)*1.1)
    if clip!='Attack' or f in(0,CL[clip][1]):return r
    nr,d0=nar(clip,f);fl=1+.10*np.sin(f*2.3)+.07*np.sin(f*5.1);c=env(f,14,FIRE-2,END-1,END+8)
    for s,q in LAD:put('fx_brilho'+s,nr[s]+d0*.004,rot[f%7],c*(.055+.075*env(f,FIRE-5,FIRE,END-1,END+4))*fl)
    if 13<=f<FIRE-1:   # puxa ar e brasas pelas duas narinas
        for i in range(NB):s,q=LAD[i%2];u=((f-13)/13+i/NB)%1;v=dirs[i]*A([.9,1,1]);v=v-d0*min(0,v@d0)*1.6+d0*.35;put(f'fx_brasa{i:02d}',nr[s]+v*.36*(1-u)**1.4,swing([0,0,1],-v),np.sin(pi*np.clip((u-.08)/.84,0,1))*.75*env(f,13,19,FIRE-5,FIRE-1))
    mt=(nr['L']+nr['R'])/2;V=ALVO_-mt;L=np.linalg.norm(V);dn=V/L;qd=swing([0,0,1],dn);lx=qd.apply([1,0,0])
    # bolas de fogo dentro de cada jato
    for k in range(int((END-FIRE)/.5)):
        t0=FIRE+k*.5;a=f-t0;s,q=LAD[k%2]
        if a<0:continue
        fim_=VO+5
        if a>fim_:continue
        m1=nar(clip,t0)[0][s]*.4+nr[s]*.6;u=min(a/VO,1);dd=ALVO_-m1;p=m1+dd*u+lx*q*ARCO*np.sin(pi*u)**.9;sz=.035+.24*u**.9;j=rv[k%300]*.035*u
        if a>VO:w=(a-VO)/5;p=ALVO_+rv[k%300]*A([.34,.20,.26])*w+A([0,.05*w,.12*w]);sz=.36*(1-w)**.8+.01
        n_=PN[k%NP];put(n_,p+j,rot[k%300]*R.from_rotvec([.12*a,.09*a,0]),sz*(1+.18*rv[k%300][2])*(.8 if 'quente' in n_ else 1.1))
    if FIRE<=f<=END+4:
        hd=np.clip((f-FIRE+1)/6,0,1);tl=np.clip((f-END)/4,0,1)
        for s,q in LAD:
            D_=ALVO_-nr[s];Lq=np.linalg.norm(D_);w=(1-.85*tl)*(1+.10*np.sin(f*1.9+q));base=nr[s]+D_*tl*.7;comp=Lq*max(hd-tl*.7,.01)
            put('fx_jato'+s,base,swing([0,0,1],nz(D_)),(1.05*w,1.35*w,comp));put('fx_nucleo'+s,base,swing([0,0,1],nz(D_)),(1.,.62*w*(1+.1*np.sin(f*3.1)),comp))
    if f>=FIRE+5:put('fx_brilhoA',ALVO_,rot[f%9],.95*env(f,FIRE+5,FIRE+9,END+2,END+7)*fl*(1+.5*max(0,1-abs(f-FIRE-9)/3)))
    for n,t0,dur,R1,q in(('fx_onda0',FIRE+7,11,1.5,I),('fx_ondac',FIRE+8,14,1.6,I)):
        k=(f-t0)/dur
        if 0<=k<=1:e=(.15+R1*(1-(1-k)**2.2))*(1 if k<.6 else (1-k)/.4);put(n,ALVO_*[1,1,1 if n=='fx_onda0' else 0]+[0,0,0 if n=='fx_onda0' else .015],q,e)
    for i in range(NL):   # chamas no chao em volta do alvo
        an=i*2.399;ra=.10+.26*(i/NL)**.5;p=A([np.cos(an)*ra,-2.3+np.sin(an)*ra*.8,0]);t0=FIRE+9+i*1.1;a=f-t0;h=.20+.16*(1-i/NL)+.05*rv[i,2]
        if a>0:e=np.interp(a,[0,5,9],[0,1.15,1.])*np.interp(f,[END+2+i*.3,END+16+i*.3],[1,0]);put(f'fx_chama{i:02d}',p,R.from_rotvec([.10*np.sin(f*.7+i),.12*np.sin(f*.9+i*2),i*1.1]),(h*1.1*e**.6,h*1.1*e**.6,h*e*(1+.20*np.sin(f*1.1+i*1.7))))
    if FIRE+7<=f<END+14:
        for i in range(NB):u=((f-FIRE-7)/16+i/NB)%1;v=A([rv[i,0]*.55,rv[i,1]*.4,.25+.55*abs(rv[i,2])]);put(f'fx_brasa{i:02d}',ALVO_+v*u*A([1,1,1.1])-A([0,0,.18*u*u+.12]),rot[i],np.sin(pi*np.clip((u-.08)/.84,0,1))*.95*env(f,FIRE+7,FIRE+11,END+4,END+14))
    for i in range(NC):   # fumaca que sobra nas narinas
        s,q=LAD[i%2];a=f-(END+3+i*1.6);T1=9
        if 0<=a<=T1:u=a/T1;p0,dd=nar(clip,END+3+i*1.6);put(f'fx_fumo{i}',p0[s]+dd*.10*u**.6+A([q*.02*u,0,.10*u*u]),rot[i]*R.from_rotvec([0,0,.1*a]),(.03+.09*u)*np.sin(pi*min(u*.9+.1,1))**.6)
    return r
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
