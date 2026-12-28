# efeitos: carga na boca dos dois canhoes, clarao, onda, tiros de energia, faiscas e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(1,.42,.06),(1,.97,.75)  # energia dourada, cor do tanque
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
v_,u_=np.mgrid[0:256,0:64];v_=v_/255.;u_=u_/31.5-1;wd=.12+.75*v_**1.5*np.clip((1-v_)/.10,0,1)**.5
IT=tex('fx_tiro',np.exp(-(u_/wd)**2*2.2)*v_**1.3*np.clip((1-v_)/.05,0,1)*np.clip((1-abs(u_))/.2,0,1),C0,C1)
MG,MC,MO,MT=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.1),mat('fx_tiro',IT,st=1.3);MN=mat('fx_nucleo',None,(1,.92,.65),1.8);MF=mat('fx_faisca',None,(1,.8,.45),2.5)
def ball(rx,ry,k=8,m=6):
    v=[[0,-ry,0]]
    for j in range(1,m):
        for i in range(k):a=2*np.pi*i/k;b=np.pi*j/m;v.append([rx*np.sin(b)*np.cos(a),-ry*np.cos(b),rx*np.sin(b)*np.sin(a)])
    v.append([0,ry,0]);f=[(0,1+i,1+(i+1)%k) for i in range(k)]
    for j in range(m-2):f+=[(1+j*k+i,1+j*k+(i+1)%k,1+(j+1)*k+(i+1)%k,1+(j+1)*k+i) for i in range(k)]
    e=len(v)-1;f+=[(e,1+(m-2)*k+(i+1)%k,1+(m-2)*k+i) for i in range(k)];return v,f,None
HB=(0,-.05,.35);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
for s in'LR':
    add('fx_carga.'+s,quads(.10,P3),MG,HB);add('fx_nucleo.'+s,ball(.018,.018),MN,HB);add('fx_clarao.'+s,quads(.18,P3),MC,HB);add('fx_onda.'+s,quads(.15,[(X_,Z_)]),MO,HB)
    L_=.62;w_=.075;v=[];f=[];uv=[]
    for a in(X_,Z_,nz([1,0,1]),nz([1,0,-1])):
        k=len(v);a=A(a);v+=[-a*w_+[0,L_,0],a*w_+[0,L_,0],a*w_+[0,-.05,0],-a*w_+[0,-.05,0]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    add('fx_tiro.'+s,(v,f,uv),MT,HB);add('fx_bala.'+s,ball(.014,.05),MN,HB)
for i in range(14):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Carga','fx_carga',MG),('FX_Nucleo','fx_nucleo',MN),('FX_Bala','fx_bala',MN),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Tiro','fx_tiro',MT),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
rng=np.random.default_rng(7);dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,14)
TV=.26  # avanco do tiro por quadro
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A(HB,float),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        def boca(Q,X,s):b='Barrel.'+s;d=Q[b].apply(CZ['L'+s]);return X[b]+d*BOCA[s],d
        for i,s in enumerate('LR'):
            q=1 if s=='L' else -1;b,d=boca(Q,X,s)
            for F,c0 in((FIRE[0],29),(FIRE[1],FIRE[1]-6)):
                if c0<=f<=F:
                    k=((f-c0+1)/(F-c0+1))**.8*(1 if F==FIRE[0] else .8);j=1+.13*sin(f*2.4+q);r['fx_carga.'+s]=(b+d*.012,E3((0,14*f*q,0)),(max(k*j,.02),)*3);r['fx_nucleo.'+s]=(b+d*.012,I,(k*j,)*3)
                if F<f<=F+11:
                    b0,d0=boca(*TIRO[F],s);t=f-F
                    if t<=5:k=[0,1.30,1.15,.75,.40,.14][t];r['fx_clarao.'+s]=(b0*.6+b*.4+d0*.04,E3((0,25*q+9*t,0)),(k,)*3)
                    if t<=9:u=t/9;r['fx_onda.'+s]=(b0+d0*(.05+.14*u),swing([0,-1,0],d0),((.35+1.5*u)*(1 if u<.55 else (1-u)/.45+.0001),)*3)
                    e=1 if t<9 else (12-t)/4;r['fx_tiro.'+s]=(b0+d0*TV*t,swing([0,-1,0],d0),(1.15*e,min(1,t*TV/.62),1.15*e));r['fx_bala.'+s]=(b0+d0*TV*t,swing([0,-1,0],d0),(e,)*3)
    ev=[(1,(.02,-.19,.25),1.,(0,1.2))] if clip=='Damage' else [(1,(.02,-.19,.25),1.,(0,1.2)),(15,(-.08,-.03,.36),.8,(0,1.2)),(30,(.12,-.14,.18),.9,(.3,1.2)),(40,(.08,-.03,.33),.6,(.3,1.2))] if clip=='Destroy' else []
    for f0,c,g,(up,gr) in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:
                w=dirs[i].copy();w[2]=abs(w[2])*.8 if up else w[2];w=w*spd[i]*g
                r[f'fx_faisca{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
TIRO={F:solve(ATK(F))[:2] for F in FIRE}
