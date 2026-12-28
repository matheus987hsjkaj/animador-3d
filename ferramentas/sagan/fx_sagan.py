# energia das garras na mao, corte em arco do golpe, estouro em um ponto so, faiscas e escudo padrao
esc=escudo(SH,SHY);C0,C1=(.46,.10,1.),(1.,.90,1.);TGT=A([0,-2.3,.40]);CHAO=A([0,-2.3,.012])
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
u_=np.linspace(0,1,128);v_=np.linspace(-1,1,48);lin=sum(a*np.exp(-((v_-c)/.09)**2) for a,c in((.85,-.58),(1.,0.),(.85,.58)))+.28*np.exp(-(v_/.65)**2);lin*=np.clip((1-abs(v_))/.15,0,1)
IC=tex('fx_corte',np.outer(lin,np.clip(u_,0,1)**1.3*np.clip((1-u_)/.05,0,1)),C0,C1)      # 3 riscos das garras, cauda some para tras
rs=np.exp(-(v_/.16)**2)+.4*np.exp(-(v_/.5)**2)*np.clip((1-abs(v_))/.3,0,1);IR=tex('fx_risco',np.outer(rs,np.sin(pi*u_)**.8),C0,C1)
MG,MS,MO,MC,MR=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.1),mat('fx_corte',IC,st=1.5),mat('fx_risco',IR,st=1.6);MF=mat('fx_faisca',None,(.72,.34,1.),2.4)
HB=(0,-.05,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def arco(a0,a1,r0,r1,n=16):
    """fita em arco no plano do golpe (centro no ombro), larga no raio e outra larga para os lados"""
    v=[];f=[];uv=[]
    for md in(0,1):
        k=len(v)
        for i in range(n+1):
            a=np.radians(a0+(a1-a0)*i/n);d=A([0,-np.cos(a),np.sin(a)]);w=.35+.65*i/n
            if md==0:p,q=d*(r1-(r1-r0)*w),d*r1
            else:c=d*(r1-.02);p,q=c-A([.075*w,0,0]),c+A([.075*w,0,0])
            v+=[p,q];uv+=[(i/n,0),(i/n,1)]
        for i in range(n):f.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2))
    return v,f,uv
def risco(L,w):
    v=[];f=[];uv=[]
    for s in([1.,0,0],[0,1.,0]):k=len(v);s=A(s)*w;v+=[A([0,0,-L])-s,A([0,0,-L])+s,A([0,0,L])+s,A([0,0,L])-s];f.append((k,k+1,k+2,k+3));uv+=[(0,0),(0,1),(1,1),(1,0)]
    return v,f,uv
PIV=[]   # osso no meio do arco: some encolhendo no proprio lugar
for i,(a0,a1) in enumerate(((95,48),(95,10),(80,-22),(45,-32))):
    v,f,uv=arco(a0,a1,.27,.44);a=np.radians(a0+(a1-a0)*.7);c=A([0,-np.cos(a),np.sin(a)])*.40;PIV.append(c);add(f'fx_corte{i}',([x-c for x in v],f,uv),MC,HB)
add('fx_brilho',quads(.13,P3),MG,HB);add('fx_estouro',quads(.26,P3),MG,HB);add('fx_clarao',quads(.30,P3),MS,HB);add('fx_onda',quads(.24,[(X_,Z_)]),MO,HB);add('fx_ondachao',quads(.24,[(X_,Y_)]),MO,HB)
for i in range(3):add(f'fx_risco{i}',risco(.34,.05),MR,HB)
for i in range(14):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Corte','fx_corte',MC),('FX_Brilho','fx_brilho',MG),('FX_Estouro','fx_estouro',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Risco','fx_risco',MR),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
rng=np.random.default_rng(5);dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*.8;dirs[:,2]=abs(dirs[:,2])*.9;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.8,1.6,14);rot=[R.from_rotvec([0,0,0])]*0
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.5]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    ev=[(1,A([0,-.26,.45]),.9,1.3)] if clip in('Damage','Destroy') else []
    if clip=='Attack':
        mao=X['Fingers.R']+Q['Fingers.R'].apply(A([-.01,-.01,-.03]))
        if 11<=f<=HITQ+1:
            k=sm((f-10)/10)*(1 if f<HITQ else .5);r['fx_brilho']=(mao,R.from_rotvec([0,0,.35*f]),(k*(1+.14*sin(f*2.6)),)*3)
        om=X['UpperArm.R'].copy();dx=mao[0]-om[0];yw=np.arctan2(dx,-(mao[1]-om[1]))
        g=X['UpperArm.R'] if f>=HITQ else om
        for i,(a,b) in enumerate(((HITQ-2,HITQ-2),(HITQ-1,HITQ-1),(HITQ,HITQ+2),(HITQ+3,HITQ+5))):
            if a<=f<=b:q=(f-a)/3;s=1.02+.05*q;rz_=R.from_rotvec([0,0,.30]);r[f'fx_corte{i}']=(g+rz_.apply(PIV[i])*s,rz_,(s*(1-.25*q),s,s))
        t=f-HITQ
        if 0<=t<=8:e=[.7,1.15,1.,.8,.62,.45,.3,.17,.07][t];r['fx_estouro']=(TGT,I,(e,)*3)
        if 0<=t<=5:e=[.8,1.3,1.05,.7,.4,.15][t];r['fx_clarao']=(TGT+A([0,.03,0]),R.from_rotvec([0,.3*t,0]),(e,)*3)
        if 0<=t<=5:
            for i,(an,s) in enumerate(((-.42,1.),(-.42,.72),(-.42,.72))):e=[.55,1.,1.05,.8,.5,.2][t];r[f'fx_risco{i}']=(TGT+A([(-.11,0,.11)[(1,0,2)[i]],.02,(0,-.02,.02)[i]]),R.from_rotvec([0,an,0]),(s*e*(1-.1*t),s*e,s*(.8+.08*t)*min(1,e+.3)))
        if 1<=t<=11:u=(t-1)/10;r['fx_onda']=(TGT+A([0,.01,0]),I,((.3+1.5*u)*(1 if u<.6 else (1-u)/.4+.0001),)*3)
        if 1<=t<=13:u=(t-1)/12;r['fx_ondachao']=(CHAO,I,((.4+1.9*u)*(1 if u<.6 else (1-u)/.4+.0001),)*3)
        ev=[(HITQ,TGT,1.15,1.5)]
    for f0,c,gf,gr in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*gf*A([1,.6 if clip=='Attack' else 1,1]);r[f'fx_faisca{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
