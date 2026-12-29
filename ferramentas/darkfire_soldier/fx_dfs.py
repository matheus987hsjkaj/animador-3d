# fogo vivo: pernas, cintura e espada queimam em todos os clipes com chamas simuladas (sim_fogo.py), tocadas em 8 quadros por ossos que acendem um de cada vez.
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
SIM={k:v/200. for k,v in np.load('/root/w/dfs/fogo.npz').items()}
def quente(k):return np.stack([np.interp(k,[0,.2,.45,.7,.9,1.1],c) for c in([.96,.98,1.,1.,1.,1.],[.18,.25,.40,.67,.88,.96],[.0,.0,.02,.09,.36,.70])],-1)
def fpx(T,al=None):p=np.ones((*T.shape,4));p[...,:3]=quente(T);p[...,3]=np.clip((T-.13)*2.9,0,1) if al is None else al;return p
KF=8;CEL=(128,256)
def celula(T):   # uma chama simulada, com pe e topo que somem sem borda reta
    T=T[:CEL[1]];h,w=T.shape;v=np.arange(h)/(h-1);u=abs(np.arange(w)/(w-1)*2-1);p=fpx(T*np.interp(v,[0,.22,.5],[.62,.92,1.])[:,None]);p[...,3]*=np.clip((v[:,None]-.015-.16*u[None]**1.5)/.20,0,1)**1.2*np.clip((1-v)/.14,0,1)[:,None]*np.clip((1-u)/.10,0,1)[None];return p
ATLAS=np.concatenate([np.concatenate([celula(T) for T in SIM[k]],1) for k in('larga','media','fina')],0);MV=mat('fx_vivo',img('fx_vivo',ATLAS),st=1.15)
def uvc(k,l,esp=False):a,b=(k+.03)/KF,(k+.97)/KF;a,b=(b,a) if esp else (a,b);c,d=(l+.006)/3,(l+.994)/3;return [(a,c),(b,c),(b,d),(a,d)]
LI=[gf(T,(1.6,1.6))[12:] for T in SIM['linha']]
def dobra(T,h,w):yy_,xx_=np.mgrid[0:h,0:w].astype(float);from scipy.ndimage import map_coordinates as mc;return mc(T,[yy_/(h-1)*(T.shape[0]-1),xx_/w*T.shape[1]],order=1,mode='wrap')
def arco(i):   # u: 1 = frente quente, 0 = pontas das chamas que ficam para tras; v ao longo do arco
    T=dobra(LI[i],96,256)[::-1].T;v=np.arange(256)/255;u=np.arange(96)/95;p=fpx(T,np.clip((T-.18)*3.2,0,1));p[...,3]*=np.sin(pi*v)[:,None]**.45*np.clip((1-u)/.06,0,1)*np.clip(u/.25,0,1);return p
def rasto(i):   # u: 1 = ponta da lamina, v: 1 = junto da lamina
    v=np.arange(192)/191;u=np.arange(96)/95;T=np.zeros((192,96))
    for q,(v0,c,g_) in enumerate(((1.02,.42,1.),(.80,.46,.86),(.58,.50,.70),(.36,.42,.52))):   # fileiras de chamas, cada vez mais frias, que a lamina deixa para tras
        L_=dobra(np.roll(LI[(i+q)%4],67*q,1),96,96*2)[:,30*q:30*q+96];y=(v0-v)/c;k=np.clip(y,0,1)*95;T=np.maximum(T,np.where((y>=0)&(y<=1),1.,0.)[:,None]*L_[k.astype(int)]*g_*np.clip(y/.10,0,1)[:,None])
    p=fpx(T*1.12,np.clip((T-.24)*7.,0,1));p[...,3]*=np.clip((1-u)/.10,0,1)*np.clip(u/.30,0,1)*np.clip(v/.10,0,1)[:,None];return p
def bola(i,abre):   # bola de fogo: a linha de chamas enrolada em volta do centro
    from scipy.ndimage import map_coordinates as mc
    a=(np.arctan2(yy,xx)/(2*pi)%1)*256;q=np.clip((rr-.16)/abre,0,1)*150;T=mc(LI[i],[q,a],order=1,mode='wrap');T=np.maximum(T*np.clip(1.25-rr*.5,0,1.1),1.1*np.exp(-(rr/.40)**2));T=gf(T,.8);p=fpx(T);p[...,3]*=np.clip((1-rr)/.16,0,1);return p
def anel_():   # onda de fogo no chao: linha de chamas aberta em roda
    from scipy.ndimage import map_coordinates as mc
    y,x=np.mgrid[0:256,0:256]/127.5-1;q=np.hypot(x,y);T=mc(LI[2],[np.clip((q-.60)/.38,0,1)*110,(np.arctan2(y,x)/(2*pi)%1)*256],order=1,mode='wrap')*np.clip((q-.50)/.13,0,1);p=fpx(T,np.clip((T-.16)*3,0,1));p[...,3]*=np.clip((1-q)/.10,0,1);return p
MB1=mat('fx_fogo1',img('fx_fogo1',bola(1,1.25)),st=1.2);MB2=mat('fx_fogo2',img('fx_fogo2',bola(2,1.05)),st=1.3)
MA=mat('fx_arco',img('fx_arco',arco(0)),st=1.3);MR=mat('fx_rastro',img('fx_rastro',rasto(3)),st=1.3);g_=(np.exp(-(rr/.25)**2)+.45*np.exp(-(rr/.55)**2))*np.clip((1-rr)/.25,0,1);MG=mat('fx_brilho',ftex('fx_brilho',g_*.95,g_*.9),st=1.5)
MO=mat('fx_onda',img('fx_onda',anel_()),st=1.2);MF=mat('fx_brasa',None,(1.,.42,.06),2.6)
def nuvem(seed):n=fbm(128,128,(16,8,4),seed);a=np.clip(1.05-rr*1.25+(n-.5)*.9,0,1)*np.clip((1-rr)/.2,0,1);c=.22+.24*np.clip(n*.8+(yy+1)*.18,0,1);p=np.ones((128,128,4));p[...,0]=c*1.15;p[...,1]=c*.95;p[...,2]=c*.88;p[...,3]=np.clip(a*.8,0,.45);return img('fx_fumaca',p)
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
    for w_,(p0,p1) in(((0,-1.,0),(.36,.0)),((*E2,),(.15,.12))):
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
NL,NP,NB,NS=6,15,18,5   # chamas no chao, bolas de fogo, brasas, fumaca
CN=[f"fx_chama{i:02d}" for i in range(NL)];PN=[f"fx_{'quente' if i%3==0 else 'fogo'}{i:02d}" for i in range(NP)]
def chao(i):
    v,f,_=cham(3);uv=[]
    for a in range(3):uv+=uvc((i*3+a*2)%KF,(0,1,0)[a],a%2==1)
    return v,f,uv
for i in range(NL):add(CN[i],chao(i),MV,HB)
# emissores do fogo vivo: (osso, ponto no repouso, raio da perna, altura da chama, tipo). cada um tem KF ossos filhos, um por quadro da chama
def eixo(a,b,t):return H[a]+(H[b]-H[a])*t
EMI=[('Hips',A([0,.0,.500]),.110,.20,'anel'),('Hips',A([0,.0,.440]),.118,.20,'anel')]
for s in 'LR':EMI+=[('Thigh.'+s,eixo('Thigh.'+s,'Shin.'+s,.42),.066,.20,'perna'),('Shin.'+s,eixo('Shin.'+s,'Foot.'+s,.02),.058,.19,'perna'),('Shin.'+s,eixo('Shin.'+s,'Foot.'+s,.50),.056,.18,'perna'),('Foot.'+s,(H['Foot.'+s]+H['Toes.'+s])/2*A([1,1,0])+A([0,0,.028]),.060,.15,'perna')]
NCORPO=len(EMI);EMI+=[('Sword',p,.0,h,'espada') for p,h in zip(FIO,(.15,.19,.21,.20,.15))];NE=len(EMI);rv=np.random.default_rng(77)
def moita(e,k):   # um tufo de chamas no quadro k: planos cruzados que passam pelo meio da perna e linguas soltas por fora dela
    _,_,r0,h,tp=EMI[e];v=[];f=[];uv=[];rg_=np.random.default_rng(900+e);des=int(rg_.integers(KF))
    def folha(c,ang,w,hh,l,q,esp,inc=0.):
        d=A([cos(ang),sin(ang),0]);n_=A([-sin(ang),cos(ang),0]);b=len(v);c=A(c,float);t_=A([0,0,hh])+n_*inc*hh;v.extend([c-d*w/2,c+d*w/2,c+d*w/2+t_,c-d*w/2+t_]);f.append((b,b+1,b+2,b+3));uv.extend(uvc((k+des+q)%KF,l,esp))
    if tp=='espada':
        for a in range(3):folha((0,0,-.016),pi*a/3+rg_.uniform(-.2,.2),h*(1.12,.80,1.12)[a],h*(1,1.1,.92)[a],(0,1,0)[a],a*3,a%2==1)
        return v,f,uv
    n3=3
    for a in range(n3):folha((0,0,-.030),pi*a/n3+.35*(e%2)+rg_.uniform(-.15,.15),2*r0+.095,h*rg_.uniform(.9,1.15),0,a*3,a%2==1)
    nl=6 if tp=='anel' else 4
    for a in range(nl):th=2*pi*(a+.5*(e%2))/nl+rg_.uniform(-.25,.25);n_=A([cos(th),sin(th),0]);folha(n_*(r0*.93)+A([0,0,rg_.uniform(-.045,.03)]),th+pi/2,.085*rg_.uniform(.85,1.2),h*rg_.uniform(.62,.92),1 if a%2 else 2,a*3+1,a%2==0,-.16)
    return v,f,uv
VE=[f'fx_emi{e:02d}' for e in range(NE)];VK=[[f'fx_vivo{e:02d}_{k}' for k in range(KF)] for e in range(NE)]
for e in range(NE):
    for k in range(KF):add(VK[e][k],moita(e,k),MV,HB)
for i in range(NP):add(PN[i],quads(.5,P3),MB2 if i%3==0 else MB1,HB)
for i in range(3):add(f'fx_brilho{i}',quads(.5,P3),MG,HB)
add('fx_onda0',quads(.5,[(X_,Y_)]),MO,HB);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,HB)
for i in range(NS):add(f'fx_fumaca{i}',quads(.5,P3),MS,HB)
for i in range(NB):add(f'fx_brasa{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Rastro','fx_rastro',MR),('FX_Arco','fx_arco',MA),('FX_Fogo','fx_fogo',MB1),('FX_Quente','fx_quente',MB2),('FX_Chamas','fx_chama',MV),('FX_Vivo','fx_vivo',MV),('FX_Brilho','fx_brilho',MG),('FX_Onda','fx_onda',MO),('FX_Fumaca','fx_fumaca',MS),('FX_Brasas','fx_brasa',MF)),esc,SHY)
# cada emissor vira o pai dos seus KF quadros
bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT');eb=rg.data.edit_bones
for e in range(NE):
    b=eb.new(VE[e]);b.head=HB;b.tail=Vector(HB)+Vector((0,0,.05));b.parent=eb['Root']
    for q in VK[e]:eb[q].parent=b
bpy.ops.object.mode_set(mode='OBJECT')
RRI=R.from_matrix(A(rg.data.bones['Root'].matrix_local.to_3x3())@A(rg.data.bones[VE[0]].matrix_local.to_3x3()).T)
for q in bpy.data.objects:
    if q.name.startswith('FX_'):q.data.shade_smooth()
rot=[R.from_rotvec(rng.normal(size=3)*1.3) for _ in range(120)];rn=rng.uniform(-1,1,(200,3));dirs=rng.normal(size=(NB,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];UP=[0,0,1.]
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));LG_=[(A([.40*np.cos(i*2.4+.5)*(.45+.55*abs(rn[i,0])),CEN[1]+.36*np.sin(i*2.4+.5)*(.5+.5*abs(rn[i,1])),0]),IMP+1+i*.35,.17+.09*abs(rn[i,2])) for i in range(NL)]
VOLTAS=dict(Idle=7,Defense_Idle=4,Attack=5,Defense=2,Damage=2,Destroy=5,Summon=5)
def ponto(e):
    b,p,*_=EMI[e]
    def g(clip,f):q=quadro(clip,int(np.clip(f,0,CL[clip][1])));return q[1][b]+q[0][b].apply(p-H[b])
    return g
PV=[ponto(e) for e in range(NE)];ip=lambda f,*k:float(PC([a for a,_ in k],[b for _,b in k])(np.clip(f,k[0][0],k[-1][0])))
def forca(clip,f,e):   # altura e largura do fogo; 1 no Idle, para as trocas fecharem
    esp=e>=NCORPO
    if clip=='Attack':return (ip(f,(0,1),(8,1.05),(27,1.62),(34,1.75),(37,1.25),(48,1.),(88,1)) if esp else ip(f,(0,1),(10,1.12),(28,1.22),(36,1.30),(52,1.05),(80,1),(88,1)),)*2
    if clip=='Defense' and esp:k=ip(f,(0,1),(12,.74),(30,.70));return k,k
    if clip=='Defense_Idle' and esp:return .70,.70
    if clip=='Damage':return ip(f,(0,1),(3,.62),(8,.70),(18,1.14),(27,1.04),(36,1)),ip(f,(0,1),(4,.88),(18,1.04),(36,1))
    if clip=='Destroy':k=(e*7%NE)/NE*8;return ip(f,(0,1),(3,.62),(10,.85),(18,.70),(31,.72),(44,.62),(50,.78),(58,.66),(68+k,.55),(82+k,.12),(92,0)),ip(f,(0,1),(4,.88),(31,.90),(58,.80),(70+k,.75),(82+k,.40),(92,.10))
    if clip=='Summon':return ip(f,(0,1.),(40,1.05),(52,1.10),(59,1.38),(66,1.22),(82,1),(92,1)),1.
    return 1.,1.
def vivo_(r,clip,f,Q,X):
    N=CL[clip][1];fase=lambda g:VOLTAS[clip]*KF*g/N;k0=int(np.floor(fase(f)+1e-6))%KF;k1=int(np.floor(fase(f-1)+1e-6))%KF;rq=RRI
    jan_=min(f,N-f,6)/6 if clip!='Destroy' else min(f,6)/6;jan_=jan_*jan_*(3-2*jan_);wt=2*pi*f/N
    for e in range(NE):
        p=PV[e](clip,f);v=(p-PV[e](clip,f-1))*.5+(PV[e](clip,f-1)-PV[e](clip,f-2))*.3+(PV[e](clip,f-2)-PV[e](clip,f-3))*.2 if f>0 else A([0,0,0.])
        h,w=forca(clip,f,e);esp=e>=NCORPO;d=A([0,0,.075])-v*jan_*(1.5 if esp else 1.8);d[2]=max(d[2],.012) if not esp else d[2];c_=max(1,round(N/40));d=nz(d+A([.007*sin(c_*wt+e*1.9),.007*sin((c_+1)*wt+e*2.7),0])-A([.007*sin(e*1.9),.007*sin(e*2.7),0])*0)
        nivel=float(np.clip((p[2]+.022)/.048,0,1)) if clip in('Summon','Destroy') else 1.   # dentro da carta nao ha fogo
        est=1+min(float(np.linalg.norm(v))*3.2,.55)*jan_;s=(w*nivel**.7,w*nivel**.7,h*nivel*est);s=tuple(max(x,1e-4) for x in s) if h*nivel>.02 else (nada,)*3
        r[VE[e]]=(p,swing([0,0,1.],d)*R.from_rotvec([0,0,.35*sin(wt+e)]),s)
        for k in range(KF):r[VK[e][k]]=(X['Root'],Q['Root']*rq,(1.,)*3 if k in(k0,k1) else (nada,)*3)
def fx_cru(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A(HB,float),I,(.001 if q=='fx_shield' else nada,)*3) for q in H0 if not q.startswith('fx_vivo')};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),nada) for v in s))
    if clip=='Destroy':   # o fogo apaga em fumaca
        for i in range(NS):
            q=(f-60-i*3)/20
            if 0<q<1:e=(1,2,6,4,8)[i];put(f'fx_fumaca{i}',PV[e](clip,60+i*3)+A([.05*rn[i,0],.05*rn[i,1],.05+.34*q]),rot[i+50]*R.from_rotvec([.5*q,.6*q,0]),(.18+.30*q**.7)*np.sin(pi*(q*.92+.06))**.8*(1-q)**.3)
    if clip in('Damage','Destroy'):   # brasas curtas da pancada no peito
        for i in range(12):
            q=(f-1-i%2)/(8+i%4)
            if 0<=q<1:v=nz(dirs[i]*A([1,.6,.8])+A([0,-.45,.25]));put(f'fx_brasa{i:02d}',A([.02,-.12,.70])+v*(.05+.40*(1-(1-q)**2))+A([0,0,-.24*q*q]),swing(UP,v-A([0,0,.7*q])),(1-q)*1.25)
    vivo_(r,clip,f,Q,X)
    if clip in('Idle','Defense_Idle'):   # fagulhas que sobem do fogo; nascem e morrem dentro do clipe
        N=CL[clip][1]
        for i in range(NB):
            d_=22+i%7;t0=2+(i*37)%(N-d_-4);q=(f-t0)/d_
            if i<(14 if N>60 else 7) and 0<q<1:e=(i*5)%NCORPO if i%3 else NCORPO+i%5;b=PV[e](clip,t0);put(f'fx_brasa{i:02d}',b+A([.07*rn[i,0]+.03*np.sin(q*5+i),.07*rn[i,1]+.03*np.cos(q*4+i),.06+.30*q]),rot[i],.62*np.sin(pi*q)**.6)
    if clip!='Attack':return r
    P_=[emE(Q,X,p) for p in FIO];ant=quadro(clip,max(f-1,0));V_=[p-emE(ant[0],ant[1],b) for p,b in zip(P_,FIO)]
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
        u=min((a+.6)/9,1);s=1.55*(.2+.8*(1-(1-u)**2.2));e=1 if u<.55 else max((1-u)/.45,.01)**.6;put('fx_onda0',CEN*[1,1,0]+A([0,0,.014]),I,(s,s,1.) if u<1 else nada);put('fx_onda1',CEN*[1,1,0]+A([0,0,.030]),R.from_rotvec([0,0,2.1]),(s*.70*e,s*.70*e,1.) if u<1 else nada)
    for i in range(NB):
        q=(f-IMP-(i%3)*.4)/(11+i%6)
        if 0<=q<1:v=nz(dirs[i]*A([1,.8,.8])+A([0,.05,.55]));put(f'fx_brasa{i:02d}',CEN+v*(.10+(.55+.35*abs(rn[i,1]))*(1-(1-q)**1.8))+A([0,0,-.55*q*q]),swing(UP,v-A([0,0,1.1*q])),(1-q)**.6*1.7)
    for i,(p,t0,h) in enumerate(LG_):   # foguinhos que sobram no chao
        a=f-t0
        if a<=0:continue
        e=np.interp(a,[0,4,7],[0,1.15,1.])*np.interp(f,[IMP+16+i*.7,IMP+29+i*.7],[1,0]);hh=h*e*(1+.20*np.sin(f*1.1+i*1.7)+.12*np.sin(f*2.3+i));w=h*1.1*e**.6 if e>0 else 0;put(CN[i],p,R.from_rotvec([.10*np.sin(f*.7+i),.12*np.sin(f*.9+i*2),i*1.1+.25*np.sin(f*.5+i)]),(w*1.9,w*1.9,hh*1.7))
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
                if b!='fx_shield' and not b.startswith(('fx_emi','fx_vivo')):L[g][b]=(L[g][b][0],L[g][b][1],(nada,)*3)
        for b in L[0]:
            if b=='fx_shield' or b.startswith('fx_vivo'):continue
            vis=[g for g in range(N+1) if max(L[g][b][2])>.0002]
            for g in range(N+1):
                if vis and max(L[g][b][2])<=.0002:v=L[min(vis,key=lambda k:abs(k-g))][b];L[g][b]=(v[0],v[1],L[g][b][2])
        FXC[clip]=L
    return FXC[clip][f]
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
