# eletricidade no chifre (choque eletrico da familia Feral Imp), raio para a frente, faiscas e escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.16,.34,1.),(.92,.98,1.)
ru=np.abs(np.linspace(-1,1,32));fita=np.exp(-(ru/.16)**2)+.42*np.exp(-(ru/.5)**2)*np.clip((1-ru)/.3,0,1);IF=tex('fx_raio',np.tile(fita,(8,1)),C0,C1)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
MR,MG,MC,MO=mat('fx_raio',IF,st=1.6),mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.1);MF=mat('fx_faisca',None,(.55,.8,1),2.6)
rng=np.random.default_rng(11)
def zig(p0,p1,n,amp,w0,w1,rg_=rng):
    """raio: fita quebrada em dois planos"""
    p0,p1=A(p0,float),A(p1,float);L=np.linalg.norm(p1-p0);d=(p1-p0)/L;a=nz(np.cross(d,[.3,.1,1]));b=np.cross(d,a);k=np.linspace(0,1,n+1);off=rg_.uniform(-1,1,(n+1,2))*amp*L*np.sin(pi*np.clip(k*1.05,0,1))[:,None]**.5;pts=p0+np.outer(k,p1-p0)+off[:,:1]*a+off[:,1:]*b;return pts,np.linspace(w0,w1,n+1)
def fitas(lst):
    v=[];f=[];uv=[]
    for pts,w in lst:
        d=np.gradient(pts,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]
        for ref in([0,0,1.],[1.,0,0]):
            s=np.cross(d,ref);s/=np.maximum(np.linalg.norm(s,axis=1),1e-6)[:,None];k=len(v)
            for p,q,l in zip(pts,s,w):v+=[p-q*l,p+q*l]
            for i in range(len(pts)-1):f.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2));uv+=[(0,.1),(1,.1),(1,.9),(0,.9)]
    return v,f,uv
def fitas_uv(lst):
    v,f,uv=fitas(lst);U=[None]*len(v)
    for i in range(len(v)):U[i]=(i%2,.5)
    return v,f,U
HB=(0,-.05,.5);LB=2.3
for k in range(4):
    main,w=zig((0,0,0),(0,-LB,0),15,.035,.030,.016);l=[(main,w)]
    for j in(3,7,11):
        e=main[j]+A([rng.uniform(-.22,.22),-rng.uniform(.18,.34),rng.uniform(-.2,.2)]);l.append(zig(main[j],e,4,.09,.014,.003))
    add(f'fx_raio{k}',fitas_uv(l),MR,HB)
for k in range(6):
    a=rng.normal(size=3);a=nz(a);l=[zig((0,0,0),a*.13,5,.16,.008,.002),zig((0,0,0),nz(np.cross(a,rng.normal(size=3)))*.11,5,.16,.007,.002)];add(f'fx_arco{k}',fitas_uv(l),MR,HB)
for k in range(3):  # arcos que sobem pelo chifre
    l=[zig((0,0,0),(0,0,1),7,.10,.05,.02),zig((0,0,0),(0,0,1),7,.12,.04,.02)];add(f'fx_sobe{k}',fitas_uv(l),MR,HB)
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
add('fx_carga',quads(.17,P3),MG,HB);add('fx_clarao',quads(.27,P3),MC,HB);add('fx_onda',quads(.24,[(X_,Z_)]),MO,HB)
for i in range(14):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Raio','fx_raio',MR),('FX_Arcos','fx_arco',MR),('FX_Sobe','fx_sobe',MR),('FX_Carga','fx_carga',MG),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,14);rot=[R.from_rotvec(rng.normal(size=3)*1.4) for _ in range(200)]
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        g=lambda p:X['Head']+Q['Head'].apply(p-H['Head']);tp,bs=g(TIP),g(HBASE);hd=tp-bs;L=np.linalg.norm(hd)
        if 15<=f<FIRE:
            k=((f-14)/(FIRE-14))**.8;r['fx_carga']=(tp,rot[f],(max(k*(1+.15*sin(f*2.6)),.02),)*3)
            for j in range(3):
                if (f//2+j)%3!=0:r[f'fx_sobe{j}']=(bs,swing([0,0,1],hd)*R.from_rotvec([0,0,f*1.7+j*2.1]),(.5*k+.25,.5*k+.25,L*min(1,k*1.5)))
            for j in range(6):
                if (f//2*7+j*5)%4<1+2*k:r[f'fx_arco{j}']=(bs+hd*[.95,.7,.5,.85,.3,1.][j],rot[(f//2*6+j)%200],((.35+.85*k),)*3)
        if FIRE<=f<=FIRE+13:
            d=nz(A([-.0,-2.3,.42])-tp);t=f-FIRE;e=1 if t<9 else (14-t)/5;gr=min(1,(t+1)/2);v=(f*3+f//2)%4;br=1+.25*sin(f*2.9)
            r[f'fx_raio{v}']=(tp,swing([0,-1,0],d)*R.from_rotvec([0,f*2.1,0]),(1.1*e*br,gr,1.1*e*br))
            if t%3!=2 and t<11:r[f'fx_raio{(v+1)%4}']=(tp,swing([0,-1,0],d)*R.from_rotvec([0,f*2.9+1,0]),(.6*e,gr,.6*e))
            r['fx_clarao']=(tp+d*.03,rot[f],((1.5-.09*t)*e*(1+.2*sin(f*3.1)),)*3);r['fx_carga']=(tp,rot[f+1],(.8*e+.01,)*3)
            for j in range(6):
                if (f*5+j)%3==0:r[f'fx_arco{j}']=(tp-hd*.12*j,rot[(f*6+j)%200],(e*1.1,)*3)
            if t<=8:u=t/8;r['fx_onda']=(tp+d*(.05+.3*u),swing([0,-1,0],d),((.35+1.4*u)*(1 if u<.55 else (1-u)/.45+.0001),)*3)
        if FIRE+14<=f<=FIRE+22 and f%3==0:
            for j in(0,3):r[f'fx_arco{j}']=(tp-hd*.2*j/3,rot[f+j],(.5*(FIRE+23-f)/9+.05,)*3)
    ev=[(1,(.0,-.26,.66),1.,(0,1.2))] if clip in('Damage','Destroy') else []
    for f0,c,gf,(up,gr) in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*gf;r[f'fx_faisca{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
