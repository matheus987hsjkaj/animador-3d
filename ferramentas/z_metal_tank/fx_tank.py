# efeitos: arcos entre as pontas das hastes, carga no olho, raio continuo do olho, clarao, ondas, faiscas e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.03,.80,.34),(.92,1.,.88)  # verde do olho
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
ru=np.abs(np.linspace(-1,1,32));IR=tex('fx_arco',np.tile(np.exp(-(ru/.16)**2)+.42*np.exp(-(ru/.5)**2)*np.clip((1-ru)/.3,0,1),(8,1)),C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IL=tex('fx_raio',(np.exp(-(u_/.26)**4)+.45*np.exp(-(u_/.60)**2))*np.clip((1-abs(u_))/.2,0,1)*np.clip(v_/.015,0,1)*np.clip((1-v_)/.45,0,1)*(.90+.10*np.sin(v_*90)),C0,C1)
MG,MC,MO,MR,ML=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.1),mat('fx_arco',IR,st=1.5),mat('fx_raio',IL,st=1.45);MF=mat('fx_faisca',None,(1,.8,.45),2.5)
HB=(0,-.05,.35);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];LB=2.3;rng=np.random.default_rng(11)
def zig(n,amp,w):  # arco de comprimento 1 em z
    k=np.linspace(0,1,n+1);off=rng.uniform(-1,1,(n+1,2))*amp*(np.sin(pi*k)[:,None]**.5);return np.c_[off,k],np.full(n+1,w)
def fitas(l):
    v=[];f=[];U=[]
    for pts,w in l:
        d=np.gradient(pts,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]
        for ref in([0,1.,0],[1.,0,0]):
            s=np.cross(d,ref);s/=np.maximum(np.linalg.norm(s,axis=1),1e-6)[:,None];k=len(v)
            for p,q,h in zip(pts,s,w):v+=[p-q*h,p+q*h];U+=[(0,.5),(1,.5)]
            f+=[(k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(len(pts)-1)]
    return v,f,[U[j] for q in f for j in q]
def feixe(w,L):
    v=[];f=[];uv=[]
    for a in(X_,Z_,nz([1,0,1]),nz([1,0,-1])):
        k=len(v);a=A(a);v+=[-a*w,a*w,a*w+[0,-L,0],-a*w+[0,-L,0]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
for k in range(4):add(f'fx_arco{k}',fitas([zig(7,.10,.05),zig(6,.14,.03)]),MR,HB)
for s in'LR':add('fx_ponta.'+s,quads(.075,P3),MG,HB)
add('fx_carga',quads(.13,P3),MG,HB);add('fx_clarao',quads(.20,P3),MC,HB);add('fx_raio',feixe(.055,LB),ML,HB)
for i in range(3):add(f'fx_onda{i}',quads(.14,[(X_,Z_)]),MO,HB)
for i in range(14):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Arcos','fx_arco',MR),('FX_Pontas','fx_ponta',MG),('FX_Carga','fx_carga',MG),('FX_Clarao','fx_clarao',MC),('FX_Raio','fx_raio',ML),('FX_Onda','fx_onda',MO),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,14)
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A(HB,float),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        no=lambda b,p:X[b]+Q[b].apply(p-H[b]);eye=no('Body',EYE);tp={s:no('Gun.'+s,TIP[s]) for s in'LR'};d=A([0,-1.,0])
        def arco(k,a,b,w):v=b-a;L=np.linalg.norm(v);r[f'fx_arco{k}']=(a,swing([0,0,1],v)*R.from_rotvec([0,0,f*1.7+k*2.1]),(w,w,L))
        c0=11
        if c0<=f<=FIRE+1:
            k=min(1,(f-c0+1)/(FIRE-c0))**.8;j=1+.14*sin(f*2.4)
            for s in'LR':r['fx_ponta.'+s]=(tp[s],E3((0,17*f,0)),(max(k*j,.02),)*3)
            if f>=c0+3:
                arco((f//2)%2,tp['L'],tp['R'],.22+.16*k)
            if f>=c0+9:
                q=(f-c0-9)/(FIRE-c0-9)
                if f%3!=2:arco(2,tp['L'],eye,.10+.10*q)
                if f%3!=0:arco(3,tp['R'],eye,.10+.10*q)
                r['fx_carga']=(eye+d*.02,E3((0,-13*f,0)),(max((.15+.95*q)*(1+.15*sin(f*2.9)),.02),)*3)
        if FIRE<f<=FIM+3:
            t=f-FIRE;e=min(1,(FIM+4-f)/5);w=e*(1+.13*sin(f*2.6))*(1.25 if t<4 else 1);r['fx_raio']=(eye,R.from_rotvec([0,f*.9,0]),(w,min(1,t/3),w))
            r['fx_clarao']=(eye+d*.025,E3((0,23*f,0)),(([0,1.35,1.5,1.2][t] if t<4 else .85+.12*sin(f*2.2))*e,)*3);r['fx_carga']=(eye+d*.02,E3((0,-13*f,0)),(.95*e,)*3)
            for s in'LR':r['fx_ponta.'+s]=(tp[s],E3((0,17*f,0)),(.6*e+.01,)*3)
            if f<FIM and f%3!=1:arco((f//2)%2,tp['L'],tp['R'],.22)
        for i in range(3):
            u=(f-FIRE-1-i*5)/9
            if 0<=u<1:r[f'fx_onda{i}']=(eye+d*(.08+1.1*u),I,((.35+1.3*u)*(1 if u<.5 else (1-u)/.5+.0001),)*3)
    ev=[(1,(.02,-.19,.25),1.,(0,1.2))] if clip=='Damage' else [(1,(.02,-.19,.25),1.,(0,1.2)),(15,(-.08,-.03,.36),.8,(0,1.2)),(30,(.12,-.14,.18),.9,(.3,1.2)),(40,(.08,-.03,.33),.6,(.3,1.2))] if clip=='Destroy' else [(FIRE-1,(.33,-.27,.015),.8,(.5,1.2))] if clip=='Attack' else []
    for f0,c,g,(up,gr) in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:
                w=dirs[i].copy();w[2]=abs(w[2])*.8 if up else w[2];w=w*spd[i]*g;c_=A(c,float)
                if clip=='Attack' and i%2:c_=c_*[-1,1,1]  # faisca nas duas garras
                r[f'fx_faisca{i:02d}']=(c_+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
