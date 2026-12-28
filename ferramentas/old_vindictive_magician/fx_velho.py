# maldicao da carta: chamas roxas que sobem em volta dele, redemoinho no chao, esfera na palma, voo com fiapos, garra espectral que se fecha no alvo e estouro. escudo padrao
esc=escudo(SH,SHY);C0,C1=(.42,.06,1.),(1.,.86,1.);TGT=A([0,-2.3,.42]);CHAO=A([0,-2.3,.012])
an_=np.arctan2(yy,xx);tr=lambda c,w:np.exp(-((rr-c)/w)**2)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1)
n_=256;y2,x2=(np.mgrid[0:n_,0:n_]+.5)/n_*2-1;r2=np.hypot(x2,y2);t2=np.arctan2(y2,x2)
g_=np.zeros_like(r2)
for k_,(f_,w_) in enumerate(((3,.9),(5,.5),(2,1.2))):g_+=w_*np.clip(np.cos(f_*(t2+5.2*r2**.7)+k_*1.9),0,1)**(3+2*k_)
al=np.clip(g_*.62*np.clip((r2-.10)/.25,0,1)*np.clip((1-r2)/.35,0,1)+.35*np.exp(-(r2/.22)**2),0,1);p_=np.ones((n_,n_,4));m_=np.clip(np.cos(2*(t2+5.2*r2**.7)+.6)*.5+.5,0,1)[...,None]
p_[...,:3]=(A([.80,.05,.16])*m_+A([.50,.06,1.])*(1-m_))*(1-al[...,None]**2*.45)+A([1.,.8,1.])*al[...,None]**2*.45;p_[...,3]=al;IV=img('fx_giro',p_)   # redemoinho vermelho e roxo do chao da carta
# chama: labareda fina que ondula, clara no miolo e roxa na borda. u ao longo da fita
uu,vv=np.meshgrid(np.linspace(0,1,256),np.linspace(-1,1,64));on_=.16*np.sin(uu*9)+.08*np.sin(uu*21+1);lg=.13+.30*np.sin(np.pi*np.clip(uu,0,1)**.7)**1.1;fl=np.exp(-((vv-on_)/lg)**2)*np.clip(uu/.10,0,1)*np.clip((1-uu)/.45,0,1)**.8*np.clip((1-abs(vv))/.15,0,1)
fl=np.clip(fl*(.80+.2*np.sin(uu*34+vv*4)),0,1);IF=tex('fx_chama',fl*.92,C0,(1.,.84,1.))
MG,MS,MO,MV,MF_=mat('fx_brilho',IG,st=1.25),mat('fx_clarao',IS,st=1.5),mat('fx_onda',IO,st=1.4),mat('fx_giro',IV,st=1.3),mat('fx_chama',IF,st=1.35);MF=mat('fx_faisca',None,(.78,.36,1.),2.4);MA=mat('fx_aura',None,(.30,.03,.95),1.5);MA.surface_render_method='BLENDED';MA.use_backface_culling=True;[q for q in MA.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Alpha'].default_value=.55;MN_=mat('fx_nucleo',None,(1.,.72,1.),2.2)
# garra: roxa na base, quase branca na ponta
gk=np.ones((4,64,4));e_=np.linspace(0,1,64)[None,:,None];gk[...,:3]=A([.22,.02,.75])*(1-e_)+A([.95,.62,1.])*e_**1.5+A([.35,.05,.5])*(e_*(1-e_));gk[...,3]=np.clip(e_[...,0]/.12,0,1)*.88;MC=mat('fx_garra',img('fx_garra',gk),st=1.7);MC.use_backface_culling=True
HB=(0,-.1,.5);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def esfera(r,k=2):
    import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=k,radius=r);b.verts.ensure_lookup_table();v=[list(q.co) for q in b.verts];f=[tuple(q.index for q in p.verts) for p in b.faces];b.free();return v,f,None
def chama(L,w,giro,cur,n=9):   # duas fitas cruzadas que sobem torcendo
    v=[];f=[];uv=[]
    for c in(0,pi/2):
        k=len(v)
        for i in range(n+1):
            u=i/n;a=c+giro*u;ctr=A([cur*sin(u*4.2),cur*.7*sin(u*3.1+1)-cur*.7*sin(1),L*u]);s=A([cos(a),sin(a),0])*w*(.55+.45*sin(pi*u));v+=[ctr-s,ctr+s];uv+=[(min(.995,max(.005,u)),.01),(min(.995,max(.005,u)),.99)]
        for i in range(n):j=k+2*i;f.append((j,j+1,j+3,j+2))
    return v,f,uv
def garra(L,w,n=10,m=6):   # unha curva: nasce no chao (0,0,0), sobe em +Z e dobra para -Y local
    v=[];f=[];uv=[];c=A([0.,0,0]);R0=[]
    for i in range(n+1):
        u=i/n;a=np.radians(-28+128*u**1.25);d=A([0,-sin(a),cos(a)]);R0.append((c.copy(),d,w*(1-u)**.75*(1+.25*sin(u*14)*(1-u))+.0008));c=c+d*L/n
    for c,d,r in R0:
        s=nz(cruz3(d,[1.,0,0]))
        for j in range(m):b=2*pi*j/m;v.append(c+A([1.,0,0])*cos(b)*r+s*sin(b)*r);uv.append((min(.99,max(.01,len(v)//m/(n+1))),.5))
    for i in range(n):
        for j in range(m):q=(j+1)%m;f.append((i*m+j,i*m+q,(i+1)*m+q,(i+1)*m+j))
    c=v[0]*0;vol=sum(float(cruz3(A(v[a])-A(v[b]),A(v[d])-A(v[b]))@(A(v[b])-R0[a//m][0])) for a,b,d,_ in f)
    if vol<0:f=[q[::-1] for q in f]
    return v,f,uv
NCH,NF,NV,NG,NCF=9,14,6,5,7
for i in range(NCH):add(f'fx_chama{i}',chama(.62+.10*(i%3),.050+.008*(i%2),1.6*(1 if i%2 else -1),.050),MF_,HB)
for i in range(NCF):add(f'fx_chamafim{i}',chama(.72,.075,1.8*(1 if i%2 else -1),.060),MF_,HB)
for i in range(NV):add(f'fx_chamavoo{i}',chama(.46,.050,2.2*(1 if i%2 else -1),.045),MF_,HB)
add('fx_giro0',quads(1,[(X_,Y_)]),MV,HB);add('fx_giro1',quads(1,[(X_,Y_)]),MV,HB)
for k in(0,1):add(f'fx_nucleo{k}',esfera(1.),MN_,HB);add(f'fx_aura{k}',esfera(1.,3),MA,HB)
add('fx_brilho0',quads(1,P3),MG,HB);add('fx_brilho1',quads(1,P3),MG,HB);add('fx_brilhojoia',quads(1,P3),MG,HB);add('fx_brilhofim',quads(1,P3),MG,HB)
add('fx_clarao0',quads(1,P3),MS,HB);add('fx_clarao1',quads(1,P3),MS,HB)
add('fx_ondabase',quads(1,[(X_,Y_)]),MO,HB);add('fx_onda',quads(1,[(X_,Z_)]),MO,HB);add('fx_ondachao',quads(1,[(X_,Y_)]),MO,HB)
for i in range(NG):add(f'fx_garra{i}',garra(.78 if i else .62,.050),MC,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
for i in range(9):add(f'fx_carga{i}',FAI,MF,HB)
H0=monta_fx((('FX_Chama','fx_chama',MF_),('FX_Giro','fx_giro',MV),('FX_Nucleo','fx_nucleo',MN_),('FX_Aura','fx_aura',MA),('FX_Brilho','fx_brilho',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Garra','fx_garra',MC),('FX_Faiscas','fx_faisca',MF),('FX_Carga','fx_carga',MF)),esc,SHY)
rng=np.random.default_rng(5);dirs=rng.normal(size=(NF,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];dimp=dirs.copy();dimp[:,1]=abs(dimp[:,1])*.6;dimp[:,2]=abs(dimp[:,2]);dimp/=np.linalg.norm(dimp,axis=1)[:,None];spd=rng.uniform(.8,1.5,NF);UP_=A([0,0,1.])
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));sai=lambda u:1-(1-min(1,max(0,u)))**2.4;P0=[None]
AG=np.radians([180,252,324,36,108]);GP=[CHAO+A([sin(a),-cos(a),0])*.30 for a in AG]   # polegar atras, dedos em volta
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A(HB),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    if clip!='Attack':return r
    def put(n,p,s=1.,q=I):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    def palma(Q,X):return X['Hand.L']+Q['Hand.L'].apply(PALMA+PN*.055-H['Hand.L'])
    M=palma(Q,X);jo=X['Staff']+Q['Staff'].apply(GEMA-H['Staff'])
    if P0[0] is None:P0[0]=palma(*quadro('Attack',FIRE))
    p0=P0[0];dr=TGT-p0
    # o cajado bate no chao (13): onda, redemoinho e chamas em volta dele
    t=f-13
    if 0<=t<=14:put('fx_ondabase',(TIP0[0],TIP0[1],.012),(.06+.50*sai(t/13))*min(1,(14-t)/6))
    s=env(f,13,25,FIRE+6,FIRE+26)
    if s>0:put('fx_giro0',(0,-.02,.010),(.62*sm(s),.62*sm(s),1),R.from_rotvec([0,0,-f*.10]))
    for i in range(NCH):
        t0=14+2.6*i;D=20
        for v in range(2):
            q=(f-t0-v*23)/D
            if 0<=q<1 and t0+v*23<FIRE+3:a=i*2.39996+v+f*.035;ra=.40-.06*sin(q*3);e=sin(pi*min(1,q*1.05))**.7;put(f'fx_chama{i}',(sin(a)*ra,-.0-cos(a)*ra*.95,.02+.26*q),(e*(1.05-.3*q),)*2+(e*(.75+.45*q),),R.from_rotvec([0,0,a+f*.06]))
    c=env(f,12,16,FIRE,FIRE+14)
    if c>0:put('fx_brilhojoia',jo,(.12+.06*max(0,1-abs(f-14)/4))*c*(1+.12*sin(f*1.7)),R.from_rotvec([0,0,f*.1]))
    # esfera na palma
    if 18<=f<=FIRE:
        k=sm((f-17)/17)*(1+.05*sin(f*2.3));put('fx_nucleo0',M,.024*k);put('fx_aura0',M,.050*k,R.from_rotvec([.1*f,.2*f,0]));put('fx_brilho0',M,.17*k,R.from_rotvec([0,0,.13*f]))
    for i in range(18):
        t0=17+i*1.0;q=(f-t0)/9
        if 0<=q<1 and f<FIRE-2:d=R.from_rotvec([0,0,2.2*q]).apply(dirs[i%NF]);p=M+d*.26*(1-q)**1.2;put(f'fx_carga{i%9}',p,.95*min(1,q*4)*(1-q*.5),swing(UP_,M-p))
    if FIRE<=f<=FIRE+7:put('fx_clarao0',p0,[.18,.34,.27,.18,.11,.06,.03,.012][f-FIRE],R.from_rotvec([0,.25*(f-FIRE),0]))
    # voo
    if FIRE<f<=CHEGA:
        u=(f-FIRE)/(CHEGA-FIRE);u=.75*u+.25*u*u;p=p0+dr*u+A([0,0,.10*4*u*(1-u)]);R_=.055+.03*u;put('fx_nucleo1',p,.5*R_);put('fx_aura1',p,R_,R.from_rotvec([.3*f,.2*f,0]));put('fx_brilho1',p,3.2*R_,R.from_rotvec([0,0,.2*f]))
        qd=swing(UP_,-nz(dr));g=min(1,(f-FIRE)/4)
        if f<CHEGA:
            for i in range(NV):a=2*pi*i/NV+f*.75;put(f'fx_chamavoo{i}',p+qd.apply([cos(a)*.035,sin(a)*.035,-.02]),(.9,.9,g*(.8+.25*sin(f+i*2))),qd*R.from_rotvec([0,0,a]))
    # no alvo: redemoinho, chamas e a garra espectral, que se fecha junto com a mao dele
    t=f-CHEGA
    if 0<=t<=5:put('fx_clarao1',TGT,[.22,.40,.30,.18,.09,.03][t],R.from_rotvec([0,.3*t,0]))
    s=env(f,CHEGA-1,CHEGA+7,ESM+3,ESM+15)
    if s>0:put('fx_giro1',CHAO,(.60*sm(s),.60*sm(s),1),R.from_rotvec([0,0,-f*.14]))
    s=env(f,CHEGA,CHEGA+7,ESM,ESM+4)
    if s>0:put('fx_brilhofim',TGT,.40*s*(1+.08*sin(f*1.9))+.25*sm((f-ESM+4)/5)*s,R.from_rotvec([0,0,f*.07]))
    fe=sm((f-(ESM-5))/6);ab=1-sm((f-CHEGA-1)/8)
    for i in range(NG):
        s=sm((f-CHEGA-i*.7)/7)*(1-sm((f-ESM-1)/4))
        if s>0:rad_=nz((GP[i]-CHAO)*[1,1,0]);tomba=np.radians(-16+4*ab+40*fe+1.2*sin(f*2.1+i));put(f'fx_garra{i}',GP[i]+rad_*(.05-.13*fe),(s,s,s),R.from_rotvec(cruz3(UP_,-rad_)*tomba)*swing([0,1,0],rad_))
    for i in range(NCF):
        q=(f-CHEGA-1-1.9*i)/19
        if 0<=q<1:a=i*2.39996+f*.06;ra=.22*(1-.45*fe);e=sin(pi*min(1,q*1.05))**.7;put(f'fx_chamafim{i}',CHAO+A([sin(a)*ra,cos(a)*ra,.01+.22*q]),(e*(1.1-.3*q),)*2+(e*(.8+.4*q),),R.from_rotvec([0,0,a]))
    t=f-ESM
    if 0<=t<=8:put('fx_clarao1',TGT,[.30,.62,.55,.40,.27,.17,.10,.05,.02][t],R.from_rotvec([0,.25*t,0]))
    if 1<=t<=12:u=(t-1)/11;put('fx_onda',TGT,(.12+.55*sai(u))*min(1,(1-u)/.4+.001))
    if 1<=t<=15:u=(t-1)/14;put('fx_ondachao',CHAO,(.15+.75*sai(u))*min(1,(1-u)/.4+.001))
    for i in range(NF):
        q=t/FPS;life=.32+.18*(i%4)/3
        if 0<=q<life:w=dimp[i]*spd[i]*1.25;put(f'fx_faisca{i:02d}',TGT+w*q*(1-q*.6)+A([0,0,-1.2])*q*q,1.25*(1-q/life),swing(UP_,w+A([0,0,-2.4])*q))
    return r
