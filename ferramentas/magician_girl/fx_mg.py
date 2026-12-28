# ataque (criacao nossa): uma bola rosa com rachaduras pretas cresce na ponta do cajado, com arcos pretos estalando em volta; voa com duas fitas, uma rosa e uma preta, e estoura de leve no alvo
esc=escudo(SH,SHY)
L0,L1=(.86,.06,.52),(1.,.80,.95);K0,K1=(.010,.002,.014),(.055,.010,.060)   # rosa forte e preto arroxeado
u_=np.linspace(-1,1,64)[None]
FAIXA=np.clip(np.exp(-(u_/.16)**2)+.45*np.exp(-(u_/.42)**2),0,1)*np.clip((1-abs(u_))/.25,0,1)*np.ones((8,1));FAIXAK=np.clip((1-abs(u_)/.55)/.25,0,1)*np.ones((8,1))
rng=np.random.default_rng(8)
def pele(h=128,w=256):   # textura da bola: miolo rosa claro, veios pretos (bordas de celulas) e uma sombra roxa em volta deles
    la=(np.arange(h)+.5)/h*pi;lo=(np.arange(w)+.5)/w*2*pi;d=np.stack([np.sin(la)[:,None]*np.cos(lo),np.sin(la)[:,None]*np.sin(lo),np.cos(la)[:,None]*np.ones(w)],-1)
    s=rng.normal(size=(15,3));s/=np.linalg.norm(s,axis=1)[:,None];e=np.arccos(np.clip(d@s.T,-1,1));e.sort(-1);b=e[...,1]-e[...,0]+.035*np.sin(d[...,0]*19+3*d[...,2])*np.sin(d[...,1]*17)
    k=np.clip((.085-b)/.045,0,1);m=np.clip((.30-b)/.25,0,1);p=np.ones((h,w,4));q=A([1.,.62,.88])*(1-m[...,None])+A([.80,.05,.46])*m[...,None];p[...,:3]=q*(1-k[...,None])+A([.012,.002,.016])*k[...,None];return img('fx_bola',p)
def raios(n=9,sd=4):   # coroa de espinhos tortos
    r_=np.random.default_rng(sd);o_=np.zeros_like(xx)
    for i in range(n):
        a=i*2*pi/n+r_.uniform(-.2,.2);tm=r_.uniform(.62,.95);x_=xx*cos(a)+yy*sin(a);y_=-xx*sin(a)+yy*cos(a)+.050*np.interp((x_*9+i)%2,[0,1,2],[-1,1,-1]);o_=np.maximum(o_,np.clip((.055*(1-x_/tm)-abs(y_))/.018,0,1)*(x_>.30)*(x_<tm))
    return o_
IG=tex('fx_brilho',BRILHO,L0,L1);IF=tex('fx_faixa',FAIXA,L0,L1);IK=tex('fx_faixak',FAIXAK,K0,K1);IR=tex('fx_raio',raios(),K0,K1);IO=tex('fx_onda',ONDA,L0,L1);IS=tex('fx_clarao',CLARAO,L0,(1.,.93,.98));_g=np.linspace(0,1,64)[:,None,None];_p=np.ones((64,8,4));_p[...,:3]=A([.42,.04,.30])*(1-_g)**1.3+A([.020,.003,.024])*(1-(1-_g)**1.3);IU=img('fx_fumo',_p);IP=pele()
MG,MF,MK,MR,MO,MS,MU=mat('fx_brilho',IG,st=1.5),mat('fx_faixa',IF,st=1.8),mat('fx_faixak',IK,st=1.),mat('fx_raio',IR,st=1.),mat('fx_onda',IO,st=1.4),mat('fx_clarao',IS,st=1.8),mat('fx_fumo',IU,st=1.)
MB=mat('fx_bola',IP,st=1.35);_n=MB.node_tree;[_n.links.remove(l) for l in list(_n.links) if l.to_socket.name=='Alpha'];MB.surface_render_method='DITHERED';_n=MU.node_tree;[_n.links.remove(l) for l in list(_n.links) if l.to_socket.name=='Alpha'];MU.surface_render_method='DITHERED'
MA=mat('fx_floco',None,(1.,.30,.64),2.);MD=mat('fx_caco',None,(.016,.003,.020),1.);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
ALVO=A([0,-2.30,.42]);CHN=ALVO*[1,1,0];VOO=10.;CRG=17;NH=9;NG=22;NU=6;NA_=6
def ponta(f):q=solve(CL['Attack'][0](f),f,NA);return q[1]['Staff']+q[0]['Staff'].apply(CAB-H['Staff'])
SAI=ponta(FIRE)+A([0,-.13,.02]);print('sai de',SAI.round(3))
CAM=lambda k:SAI+(ALVO-SAI)*k+A([0,0,.05*sin(pi*k)])
def esfera(r,n=14,m=9):
    v=[[r*sin(pi*j/m)*cos(2*pi*i/n),r*sin(pi*j/m)*sin(2*pi*i/n),r*cos(pi*j/m)] for j in range(m+1) for i in range(n+1)];w=n+1
    f_=[(j*w+i,(j+1)*w+i,(j+1)*w+i+1,j*w+i+1) for j in range(m) for i in range(n)];return v,f_,[(i/n,j/m) for j in range(m+1) for i in range(n+1)]
def tira(pts,w):   # fita de um trecho, com duas laminas cruzadas; devolve centro e malha
    P=A(pts);c=P.mean(0);v=[];f=[];uv=[]
    for modo in(0,1):
        k=len(v)
        for i,p in enumerate(P):
            t=nz(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);n_=cruz3(t,[0,1.,0]);n_=nz(n_) if np.linalg.norm(n_)>.2 else A([1.,0,0]);n_=n_ if modo==0 else nz(cruz3(t,n_));v+=[p-c-n_*w,p-c+n_*w];uv+=[(0,.5),(1,.5)]
        f+=[(k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(len(P)-1)]
    return c,(v,f,uv)
def helice(k,j):a=k*2*pi*1.5+pi*j;r=.03+.07*k;return CAM(k)+A([cos(a)*r,0,sin(a)*r])
for j,(nm_,m_,l_) in enumerate((('fx_fitar',MF,.050),('fx_fitak',MK,.034))):
    for i in range(NH):c,g_=tira([helice((i+q)/NH*.97,j) for q in(-.03,.25,.5,.75,1.03)],l_);add(f'{nm_}{i}',g_,m_,c)
def arco(i):   # raio preto em zigue-zague que sai da bola, dobra e volta para perto dela
    r_=np.random.default_rng(40+i);p=[A([.075,0,0])]
    for k in range(1,6):u=k/5;p.append(A([.085+.105*sin(pi*u*.8)+(-1)**k*.014,(-1)**k*.024+r_.uniform(-.008,.008),-.02+.16*u]))
    v=[];f_=[]
    for m_ in(0,1):
        k=len(v)
        for j,q in enumerate(p):w=.0085*(1-j/5.6);d=A([0,w,0]) if m_ else A([w,0,w*.4]);v+=[q-d,q+d]
        f_+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(5)]
    return v,f_,None
R_=.095
add('fx_bola0',esfera(R_),MB,SAI);add('fx_bola1',esfera(R_),MB,SAI)
add('fx_brilho0',quads(.27,P3),MG,SAI);add('fx_brilho1',quads(.40,P3),MG,ALVO);add('fx_brilho2',quads(.27,P3),MG,SAI);add('fx_raio0',quads(.25,P3),MR,SAI);add('fx_raio1',quads(.42,P3),MR,ALVO);add('fx_raio2',quads(.25,P3),MR,SAI)
add('fx_clarao0',quads(.30,P3),MS,SAI);add('fx_clarao1',quads(.38,P3),MS,ALVO);add('fx_onda0',quads(.5,[(X_,Z_)]),MO,SAI);add('fx_onda1',quads(.5,[(X_,Y_)]),MO,CHN);add('fx_onda2',quads(.5,[(X_,Z_)]),MO,ALVO)
def fofo(i):   # bolota de fumaca: esfera com calombos, clara em cima e preta embaixo
    v,f_,uv=esfera(.105,9,6);v=A(v);u=v/.105;v=v*(1+.13*np.sin(u[:,0]*4+i)*np.cos(u[:,2]*5+i*2)+.08*np.sin(u[:,1]*6+i*3))[:,None];w=10
    for j in range(7):v[j*w+9]=v[j*w]
    return v.tolist(),f_,uv
for i in range(NU):add(f'fx_fumo{i}',fofo(i),MU,ALVO)
for i in range(NA_):add(f'fx_caco_arco{i}',arco(i),MD,SAI)
FL=([[.013,0,0],[-.013,0,0],[0,.004,0],[0,-.004,0],[0,0,.020],[0,0,-.012]],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],None)
FN=[('fx_floco%02d' if i%2 else 'fx_caco%02d')%i for i in range(NG)]
for i in range(NG):add(FN[i],FL,MA if i%2 else MD)
H0=monta_fx((('FX_Bola','fx_bola',MB),('FX_FitaRosa','fx_fitar',MF),('FX_FitaPreta','fx_fitak',MK),('FX_Brilho','fx_brilho',MG),('FX_Raio','fx_raio',MR),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Fumo','fx_fumo',MU),('FX_Caco','fx_caco',MD),('FX_Floco','fx_floco',MA)),esc,SHY)
for q in('FX_Fumo','FX_Bola'):bpy.data.objects[q].data.polygons.foreach_set('use_smooth',[True]*len(bpy.data.objects[q].data.polygons))
dirs=rng.normal(size=(NG,3));dirs[:,1]=-abs(dirs[:,1]);dirs[:,2]=abs(dirs[:,2])*.9+.2;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,NG);FF=rng.uniform(0,6.28,NG)
dz=rng.normal(size=(NG,3));dz/=np.linalg.norm(dz,axis=1)[:,None];ROT=[R.from_rotvec(v) for v in rng.normal(size=(NA_*12,3))*2.]
gira=lambda f,i:R.from_rotvec([f*.30+FF[i],0,0])*R.from_rotvec([0,0,f*.22+FF[i]*2])
def fx_cru(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f);t3=lambda e:(max(e,.0001),)*3
    if clip=='Attack':
        c=X['Staff']+Q['Staff'].apply(CAB-H['Staff']);t=f-FIRE;h=t/VOO
        def arcos(p,e,n):   # cada arco estala por 3 quadros e reaparece noutro angulo
            for i in range(n):
                g=(f+i*2)//3;w=(f+i*2)%3
                if w<2 or i%3==0:r[f'fx_caco_arco{i}']=(p,ROT[(g*5+i*7)%len(ROT)],t3(e*(1.,1.12,.8)[w]))
        if CRG<=f<FIRE:   # a bola cresce logo acima da ponta do cajado e treme um pouco
            k=sm((f-CRG)/13.);d=nz(Q['Staff'].apply(D0))*(.050+.075*k);p=c+d;p=p+(SAI-p)*sm((f-FIRE+3)/3.)*.6;e=k*(1+.045*sin(f*2.3))
            if k>0:
                r['fx_bola1']=(p,R.from_rotvec([0,f*.16,0])*R.from_rotvec([f*.11,0,0]),t3(e));r['fx_brilho2']=(p,I,t3(.95*e));r['fx_raio2']=(p,R.from_rotvec([0,-f*.20,0]),t3(.85*e*(1+.10*sin(f*3.1))))
                if k>.25:arcos(p,.95*e,4)
            for i in range(NG):   # cacos pretos e flocos rosa sao puxados para dentro da bola
                u=(f-CRG-i*.62)/8.
                if 0<u<1:s_=(1-u)**1.4;r[FN[i]]=(p+R.from_rotvec([0,0,u*1.8]).apply(dz[i])*(.07+.25*s_),gira(f,i),t3(1.05*min(1,u*5,(1-u)*5)))
        if t>=0:
            if h<1:
                p=CAM(h);e=1.+.30*h;r['fx_bola0']=(p,R.from_rotvec([t*.55,0,0])*R.from_rotvec([0,t*.25,0]),t3(e));r['fx_brilho0']=(p+A([0,.03,0]),I,t3(1.05*e));r['fx_raio0']=(p,R.from_rotvec([0,-t*.45,0]),t3(e*(1+.10*sin(t*3.1))));arcos(p,1.1*e,NA_)
            for i in range(NH):
                q=t-(i+.6)/NH*VOO
                if 0<q<6:
                    for nm in('fx_fitar','fx_fitak'):r[f'{nm}{i}']=(H0[f'{nm}{i}'],I,(lambda e:(max(e,.0001),max(min(q*1.3,1)*(1. if q<5 else .0001),.0001),max(e,.0001)))(min(q*1.3,1)*(1-q/6)**.45))
            if t<=5:r['fx_clarao0']=(SAI,R.from_rotvec([0,.18*t,0]),t3([1.,1.2,.9,.55,.28,.1][t]))
            for nm,p,t0,g,d,pl in(('fx_onda0',SAI,0,.60,8,0),('fx_onda1',CHN+A([0,0,.012]),11,1.25,13,1),('fx_onda2',ALVO,10,.95,9,0)):
                u=(t-t0)/d
                if 0<=u<1:s_=g*(.15+.85*(1-(1-u)**2));s_*=1 if u<.6 else max((1-u)/.4,.001);r[nm]=(p,I,(s_,s_,1) if pl else (s_,1,s_))
            q=t-VOO
            if 0<=q<=7:r['fx_clarao1']=(ALVO,R.from_rotvec([0,.16*q,0]),t3([1.1,1.45,1.2,.85,.52,.28,.12,.04][int(q)]))
            if 0<=q<=9:r['fx_brilho1']=(ALVO,I,t3([.8,1.15,1.2,1.05,.85,.64,.45,.28,.14,.05][int(q)]))
            if 0<=q<8:u=q/8;r['fx_raio1']=(ALVO,R.from_rotvec([0,.09*q,0]),t3((.55+.75*(1-(1-u)**2))*(1-u**3)))
            for i in range(NU):   # fumaca escura: abre, sobe um pouco e some encolhendo
                w=(q-1-(i%3)*.7)/18.
                if 0<w<1:a=i*2*pi/NU+.3;k=1-(1-w)**2.4;r[f'fx_fumo{i}']=(ALVO+A([cos(a)*.24*k,sin(a)*.20*k,(-.10+.11*(i%3))*k+.20*w]),R.from_rotvec([0,0,a+w*.8]),t3((1.25-.18*(i%3))*min(1,w*7)*(.55+.55*k)*min(1,(1-w)/.55)))
            if q>=0:
                for i in range(NG):   # cacos pretos e flocos rosa saltam e caem
                    w=(q-.3)/(13.+5*(i%4)/3);z=q/FPS
                    if 0<w<1:v=dz[i]*[1,1,.7]*spd[i]*1.15+A([0,0,.75]);p=ALVO+v*z*(1-z*.5)+A([0,0,-1.6])*z*z;p[2]=max(p[2],.012);r[FN[i]]=(p,gira(f*1.5,i),t3((1.9 if i%2==0 else 1.4)*min(1,(1-w)*2.2)))
    if clip in('Damage','Destroy'):
        c=A([.02,-.15,.56])
        for i in range(12):
            q=(f-1)/FPS;life=.22+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*[1,1,.6]*spd[i]*.85;r[FN[i]]=(c+w*q*(1-q*.6)+A([0,0,-1.1])*q*q,gira(f*1.6,i),t3(.95*(1-q/life)))
    return r
FXC={}
def fx(clip,f,Q,X):
    """efeito escondido espera na posicao do quadro visivel mais perto, para nao atravessar a cena no quadro intermediario"""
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
