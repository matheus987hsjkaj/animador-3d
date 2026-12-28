# estocada: energia de luz na lanca, espiral de agua luminosa que dispara da ponta, onda, gotas e o escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.05,.55,.95),(.93,1.,1.)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IL=tex('fx_luz',(np.exp(-(u_/.30)**2)+.35*np.exp(-(u_/.62)**2))*np.clip((1-abs(u_))/.2,0,1)*np.clip(v_/.65,0,1)**1.3*np.clip((1-v_)/.05,0,1),C0,C1)
IA=tex('fx_agua',(.85*np.exp(-((u_-.45)/.22)**2)+.5*np.exp(-((u_+.2)/.35)**2)*(.7+.3*np.sin(v_*40+u_*3)))*np.clip((1-abs(u_))/.12,0,1)*np.clip(v_/.5,0,1)*np.clip((1-v_)/.06,0,1),(.02,.35,.85),(.85,1.,1.))
MG,MC,MO,ML,MW=mat('fx_brilho',IG,st=1.15),mat('fx_clarao',IS,st=1.35),mat('fx_onda',IO,st=1.1),mat('fx_luz',IL,st=1.35),mat('fx_agua',IA,st=1.15);MF=mat('fx_gota',None,(.45,.9,1),2.0)
HB=(0,-.05,.45);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def feixe(w,L0,L1):  # -y = frente (v=1)
    v=[];f=[];uv=[]
    for a in(X_,Z_,nz([1,0,1]),nz([1,0,-1])):
        k=len(v);a=A(a);v+=[-a*w+[0,L0,0],a*w+[0,L0,0],a*w+[0,-L1,0],-a*w+[0,-L1,0]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
def helice(r0,r1,L,vo,n,larg,fase):
    v=[];f=[];uv=[]
    for i in range(n+1):
        k=i/n;a=2*pi*vo*k+fase;r=r0+(r1-r0)*k**.7*(1 if k<.8 else 1-((k-.8)/.2)**2*.75);w=larg*(.35+.65*np.sin(pi*min(k*1.05,1))**.6);c=A([np.cos(a),0,np.sin(a)]);y=-L*k
        v+=[c*(r-w*.25)+[0,y+w,0],c*(r+w*.25)+[0,y-w,0]];uv+=[(0,k),(1,k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,[uv[j] for j in range(len(v))]
add('fx_feixe',feixe(.075,.85,.12),ML,HB)
for i in range(3):add(f'fx_agua{i}',helice(.045,.115,.95,1.6,30,.055,2*pi*i/3),MW,HB)
for i in range(2):add(f'fx_giro{i}',helice(.030,.050,.50,2.2,26,.030,pi*i),MW,HB)
add('fx_carga',quads(.15,P3),MG,HB);add('fx_clarao',quads(.27,P3),MC,HB)
for i in range(3):add(f'fx_onda{i}',quads(.24,[(X_,Z_)]),MO,HB)
for i in range(14):add(f'fx_gota{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Feixe','fx_feixe',ML),('FX_Agua','fx_agua',MW),('FX_Giro','fx_giro',MW),('FX_Carga','fx_carga',MG),('FX_Clarao','fx_clarao',MC),('FX_Onda','fx_onda',MO),('FX_Gotas','fx_gota',MF)),esc,SHY)
rng=np.random.default_rng(5);dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,14);ENT=TIP-D0*.60
TV=.25
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.45]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip=='Attack':
        g=lambda p:X['Lance']+Q['Lance'].apply(p-H['Lance']);tp=g(TIP);d=nz(tp-g(TOPO))
        if 10<=f<FIRE+2:
            k=min(1,(f-9)/12);e=1 if f<FIRE else .5
            for i in range(2):r[f'fx_giro{i}']=(tp-d*(.42*k+.02),swing([0,-1,0],d)*R.from_rotvec([0,f*.55,0]),(1.15*k*e,.90*k+.02,1.15*k*e))
            r['fx_carga']=(tp,swing([0,-1,0],d)*R.from_rotvec([0,f*.4,0]),((.25+.75*k)*(1+.12*sin(f*2.3)),)*3)
        if f>=FIRE-1 and f<=FIRE+15:
            Qf,Xf=FQ;gf=lambda p:Xf['Lance']+Qf['Lance'].apply(p-H['Lance']);t0=gf(TIP);d0=nz(A([0,-2.4,.45])-t0);t=f-FIRE+1;p=t0+d0*TV*t*1.0;e=min(1,(17-t)/6);gr=min(1,t*TV/.85)
            r['fx_feixe']=(p,swing([0,-1,0],d0),(1.25*e,gr,1.25*e))
            for i in range(3):r[f'fx_agua{i}']=(p-d0*.80*gr,swing([0,-1,0],d0)*R.from_rotvec([0,-f*.75,0]),((.75+.045*t)*e,gr,(.75+.045*t)*e))
            if t<=7:r['fx_clarao']=(tp+d*.03,R.from_rotvec([0,.35*t,0]),([0,1.3,1.45,1.15,.8,.5,.28,.12][t],)*3)
            for i in range(3):
                u=(t-1-i*2.5)/8
                if 0<=u<1:r[f'fx_onda{i}']=(t0+d0*(.05+.12*i+.45*u),swing([0,-1,0],d0),((.30+1.25*u)*(1 if u<.5 else (1-u)/.5+.0001),)*3)
            for i in range(14):
                q=(f-FIRE)/FPS;life=.30+.16*(i%4)/3
                if 0<=q<life:w=dirs[i]*spd[i]*[1,1.2,1];r[f'fx_gota{i:02d}']=(t0+w*q*(1-q*.6)+A([0,0,-1.6])*q*q,swing([0,0,1],w+A([0,0,-3.2])*q),(1.15*(1-q/life),)*3)
    ev=[(1,(.02,-.17,.70),1.,(0,1.2))] if clip in('Damage','Destroy') else []
    for f0,c,gf,(up,gr) in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*gf;r[f'fx_gota{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
FQ=solve(ATK(FIRE))[:2]
