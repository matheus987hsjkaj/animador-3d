# sopro de trovao: arcos entre os chifres e esfera na boca, raio que chicoteia ate o alvo, estouro com arcos no chao, faiscas e escudo padrao
esc=escudo(SH,SHY)
C0,C1=(1.,.40,.08),(1.,.95,.80)   # laranja dos raios da carta
ru=np.abs(np.linspace(-1,1,32));fita=np.exp(-(ru/.16)**2)+.42*np.exp(-(ru/.5)**2)*np.clip((1-ru)/.3,0,1);IF=tex('fx_raio',np.tile(fita,(8,1)),C0,C1)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
MR,MG,MC,MO=mat('fx_raio',IF,st=1.7),mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.2);MF=mat('fx_faisca',None,(1.,.42,.09),2.6)
rng=np.random.default_rng(23);TGT=A([0,-2.3,.34]);CHAO=A([0,-2.3,.012])
def zig(p0,p1,n,amp,w0,w1,rg_=rng):
    """raio: fita quebrada em dois planos"""
    p0,p1=A(p0,float),A(p1,float);L=np.linalg.norm(p1-p0);d=(p1-p0)/L;a=nz(np.cross(d,[.3,.1,1]));b=np.cross(d,a);k=np.linspace(0,1,n+1);off=rg_.uniform(-1,1,(n+1,2))*amp*L*np.sin(pi*k)[:,None]**.5;pts=p0+np.outer(k,p1-p0)+off[:,:1]*a+off[:,1:]*b;return pts,np.linspace(w0,w1,n+1)
def fitas(lst):
    v=[];f=[]
    for pts,w in lst:
        d=np.gradient(pts,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]
        for ref in([0,0,1.],[1.,0,0]):
            s=np.cross(d,ref);s/=np.maximum(np.linalg.norm(s,axis=1),1e-6)[:,None];k=len(v)
            for p,q,l in zip(pts,s,w):v+=[p-q*l,p+q*l]
            for i in range(len(pts)-1):f.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2))
    return v,f,[(i%2,.5) for i in range(len(v))]
HB=(0,-.05,.5);NR=5
for k in range(NR):   # raio de comprimento 1 (escala leva ate o alvo), com galhos
    main,w=zig((0,0,0),(0,-1,0),17,.030,.023,.015);l=[(main,w)]
    for j in(3,7,10,13):
        e=main[j]+A([rng.uniform(-.13,.13),-rng.uniform(.07,.14),rng.uniform(-.11,.11)]);l.append(zig(main[j],e,4,.10,.007,.002))
    add(f'fx_raio{k}',fitas(l),MR,HB)
for k in range(8):
    a=nz(rng.normal(size=3));l=[zig((0,0,0),a*.13,5,.16,.008,.002),zig((0,0,0),nz(np.cross(a,rng.normal(size=3)))*.11,5,.16,.007,.002)];add(f'fx_arco{k}',fitas(l),MR,HB)
for k in range(3):add(f'fx_ponte{k}',fitas([zig((0,0,0),(0,0,1),7,.11,.07,.07)]),MR,HB)   # arco de um chifre ao outro
for k in range(4):   # arcos rasteiros que correm pelo chao a partir do alvo
    l=[]
    for q in range(3):an=2*pi*(q/3+k/12)+rng.uniform(-.25,.25);d=A([cos(an),sin(an),0]);l.append(zig(d*.05,d*rng.uniform(.30,.46),6,.07,.012,.003))
    v,f,uv=fitas(l);add(f'fx_chao{k}',([[p[0],p[1],abs(p[2])] for p in v],f,uv),MR,HB)
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
add('fx_carga',quads(.17,P3),MG,HB);add('fx_estouro',quads(.17,P3),MG,HB);add('fx_clarao0',quads(.27,P3),MC,HB);add('fx_clarao1',quads(.27,P3),MC,HB)
for k in range(2):add(f'fx_onda{k}',quads(.24,[(X_,Z_)]),MO,HB)
add('fx_onda2',quads(.24,[(X_,Y_)]),MO,HB)
NF=16
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Raio','fx_raio',MR),('FX_Arcos','fx_arco',MR),('FX_Ponte','fx_ponte',MR),('FX_Chao','fx_chao',MR),('FX_Carga','fx_carga',MG),('FX_Estouro','fx_estouro',MG),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
dirs=rng.normal(size=(NF,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,NF);rot=[R.from_rotvec(rng.normal(size=3)*1.4) for _ in range(200)]
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]))
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    if clip=='Attack':
        g=lambda p:X['Head']+Q['Head'].apply(p-H['Head']);mb=g(iH(.075,0,-.075));cl,cr=g(CH_L),g(CH_R)
        if 12<=f<FIRE:   # carga: arcos saltam entre os chifres e uma esfera cresce na boca
            k=((f-11)/(FIRE-11))**.8;put('fx_carga',mb,rot[f],max(k*.85*(1+.15*sin(f*2.6)),.02))
            for j in range(3):
                if (f//2+j)%3!=0:
                    up=nz(cl+cr-2*g(iH(-.10,0,.0)))*(.00+.045*j);a,b=cl+up,cr+up;w=.30*k+.12;put(f'fx_ponte{j}',a,swing([0,0,1],b-a)*R.from_rotvec([0,0,f*1.7+j*2.1]),(w*.5,w*.5,np.linalg.norm(b-a)))
            for j in range(8):
                if (f//2*7+j*5)%4<1+2*k:p=[mb,cl,cr,mb,g(iH(.02,0,.03)),mb,cl,cr][j];put(f'fx_arco{j}',p,rot[(f//2*6+j)%200],(.28+.55*k)*(1.15 if j in(0,3,5) else .7))
            for i in range(NF):
                q=((f-12)/12+i/NF)%1;d=dirs[i]*A([1,1,.8]);put(f'fx_faisca{i:02d}',mb+d*.34*(1-q)**1.4,swing([0,0,1],-d),np.sin(pi*q)*.65*env(f,12,18,FIRE-5,FIRE-1))
        if FIRE<=f<=END+4:
            t=f-FIRE;v=TGT-mb;L=np.linalg.norm(v);d=v/L;e=env(f,FIRE-1,FIRE,END,END+5);gr=min(1,(t+1)/3);br=1+.25*sin(f*2.9);qd=swing([0,-1,0],d);pul=1+.9*max(0,1-abs(t-1)/4)+.45*max(0,1-abs(t-18)/3)
            n0=(f//2*3+f//5)%NR;put(f'fx_raio{n0}',mb,qd*R.from_rotvec([0,f//2*2.1,0]),(L*1.25*e**.5,L*gr,L*1.25*e**.5) if 1 else 1)
            n1=(n0+1+f%2)%NR
            if t%5!=4:put(f'fx_raio{n1}',mb,qd*R.from_rotvec([0,f*2.9+1,0]),(L*.8*e**.5*br,L*gr,L*.8*e**.5*br))
            put('fx_clarao0',mb+d*.03,rot[f],.85*e*br*pul);put('fx_carga',mb,rot[f+1],.75*e*pul**.5)
            for j in range(4):
                if (f*5+j)%3==0:put(f'fx_arco{j}',[mb,cl,cr,mb][j],rot[(f*6+j)%200],e*.75)
            for k,t0 in((0,0),(1,16)):
                u=(t-t0)/10
                if 0<=u<=1:put(f'fx_onda{k}',mb+d*(.06+.55*u),qd,(.35+1.5*u)*(1 if u<.55 else (1-u)/.45))
            if t>=3:   # estouro no alvo
                e2=env(f,FIRE+2,FIRE+4,END,END+5);put('fx_estouro',TGT,rot[f+3],2.1*e2*br);put('fx_clarao1',TGT,rot[f+5],1.75*e2*(1+.25*sin(f*3.7))*(1+.6*max(0,1-abs(t-4)/4)))
                for j in(4,5,6,7):
                    if (f*3+j)%4!=0:put(f'fx_arco{j}',TGT+dirs[j]*.06,rot[(f*7+j)%200],2.3*e2)
                put(f'fx_chao{(f//2)%4}',CHAO,R.from_rotvec([0,0,f//2*.9]),1.25*e2)
                if f%2:put(f'fx_chao{(f//2+2)%4}',CHAO,R.from_rotvec([0,0,-f*.7]),.9*e2)
                u=((t-3)%14)/14;put('fx_onda2',CHAO,I,(.4+2.6*u)*(1-u)**.5*e2)
                for i in range(NF):
                    q=((t-3)/14+i/NF)%1;w=dirs[i]*A([1.1,-.55,1])*spd[i];w[2]=abs(w[2])+.35;p=TGT+w*.55*q+A([0,0,-.55*q*q])
                    if t-3>=14*(q if q<1 else 1)*0 and p[2]>.01:put(f'fx_faisca{i:02d}',p,swing([0,0,1],w+A([0,0,-1.6*q])),(1-q)*1.05*e2)
    if clip in('Damage','Destroy'):
        for i in range(NF):
            q=(f-1)/FPS;life=.24+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i];put(f'fx_faisca{i:02d}',A([0,-.20,.62])+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,swing([0,0,1],w+A([0,0,-2.4])*q),(1-q/life))
    return r
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons))
