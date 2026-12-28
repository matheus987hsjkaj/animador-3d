# Magia Negra: circulo e coluna na entrada e na saida, leque do cajado, eclipse na joia, selo na frente, esfera negra ate o alvo e implosao
esc=escudo(SH,SHY);VI,CL_=(.42,.08,1.),(1.,.88,1.);RX=(.85,.10,.75);TGT=A([0,-2.3,.50]);ORBL=ORB
IG=tex('fx_brilho',BRILHO,VI,CL_);IS=tex('fx_clarao',CLARAO,VI,CL_);IO=tex('fx_onda',ONDA,VI,CL_)
_th=np.arctan2(-xx,yy);_g=np.zeros_like(rr)
for k_ in(0,1):ph_=(_th+k_*pi)%(2*pi);_g=np.maximum(_g,np.exp(-ph_/.75)*(1 if k_==0 else .6))
IT=tex('fx_giro',_g*(np.exp(-((rr-.86)/.07)**2)+.30*np.clip((rr-.2)/.6,0,1))*np.clip((1-rr)/.06,0,1),VI,CL_)
n_=512;y2,x2=(np.mgrid[0:n_,0:n_]+.5)/n_*2-1;r2=np.hypot(x2,y2);t2=np.arctan2(y2,x2);lin=lambda d,w:np.exp(-(d/w)**2)
al=lin(r2-.94,.011)+lin(r2-.76,.009)+lin(r2-.44,.009)+.30*np.clip(1-abs(r2-.94)/.05,0,1)
for k_ in range(6):   # hexagrama
    a_=pi/2+k_*pi/3;d_=x2*np.cos(a_)+y2*np.sin(a_)-.38;al+=lin(d_,.008)*(r2<.765)
rn_=np.random.default_rng(4)
for k_ in range(18):   # runas entre os dois aneis
    a_=2*pi*k_/18;u_=(x2*np.cos(a_)+y2*np.sin(a_)-.85)/.06;w_=(-x2*np.sin(a_)+y2*np.cos(a_))/.06;q_=(abs(u_)<1)&(abs(w_)<.75)&(x2*np.cos(a_)+y2*np.sin(a_)>0);c_=rn_.uniform(-.6,.6,3);al+=q_*np.clip(lin(w_-c_[0],.16)+lin(u_-c_[1],.16)+lin(u_*.7+w_-c_[2],.16),0,1)*.9
al+=sum(lin(np.hypot(x2-.44*np.cos(pi/6+k_*pi/3),y2-.44*np.sin(pi/6+k_*pi/3))-.055,.008) for k_ in range(6));al=np.clip(al+.12*np.clip(1-r2,0,1),0,1)*(r2<1);IC=tex('fx_circulo',al,(.50,.10,1.),(1.,.80,1.))
IK=tex('fx_coluna',np.repeat((.36*(1-np.linspace(0,1,128))**1.4)[:,None],8,1),(.40,.08,1.),(.95,.75,1.))
MG,MS,MO,MT,MC,MK=mat('fx_brilho',IG,st=1.25),mat('fx_clarao',IS,st=1.6),mat('fx_onda',IO,st=1.4),mat('fx_giro',IT,st=1.4),mat('fx_circulo',IC,st=1.6),mat('fx_coluna',IK,st=1.2)
# esfera da carta: nucleo ciano, iris azul rachada, corpo roxo e magenta, contorno claro e brilho azul em volta
def misto(nme,p,st):m=mat(nme,img(nme,p),st=st);m.use_backface_culling=True;return m
_n=lambda s_,g:(lambda a:(a-a.min())/(a.max()-a.min()))(sum(gf_(np.random.default_rng(s_+q).normal(size=(128,256)),g/2**q,mode='wrap')*g/2**q*.6**q for q in range(3)))
from scipy.ndimage import gaussian_filter as gf_
from scipy.spatial import cKDTree
_la,_lo=np.meshgrid(np.linspace(-pi/2,pi/2,128),np.linspace(-pi,pi,256),indexing='ij');_d3=np.stack([np.cos(_la)*np.cos(_lo),np.cos(_la)*np.sin(_lo),np.sin(_la)],-1)
_pt=np.random.default_rng(3).normal(size=(46,3));_pt/=np.linalg.norm(_pt,axis=1)[:,None];_dd=cKDTree(_pt).query(_d3+.10*(np.stack([_n(k_,9) for k_ in(1,11,21)],-1)-.5),k=2)[0];_ra=np.exp(-((_dd[...,1]-_dd[...,0])/.032)**2)[...,None]*np.clip((_n(61,8)-.28)*3,0,1)[...,None]
_m=_n(5,14)[...,None];IP=np.ones((128,256,4));IP[...,:3]=(A([.01,.16,.70])*(1-_m)+A([.08,.55,1.])*_m)*(1-_ra)+A([.0,.02,.22])*_ra;IP[...,3]=(.52+.42*_ra)[...,0]
_m=np.clip((_n(31,16)-.35)*2.2,0,1)[...,None];_k=np.clip((_n(47,12)-.62)*4,0,1)[...,None];AP=np.ones((128,256,4));AP[...,:3]=A([.035,.0,.13])*(1-_m)+A([.30,.015,.42])*_m;AP[...,:3]=AP[...,:3]*(1-_k)+A([.62,.40,1.])*_k;AP[...,3]=(.68+.10*_m+.05*_k)[...,0]
MI,MU=misto('fx_iris',IP,1.3),misto('fx_aura',AP,1.2)
MA=mat('fx_casca',None,(.62,.90,1.),2.2);MA.use_backface_culling=True;MH=mat('fx_halo',None,(.10,.32,1.),1.7);MH.use_backface_culling=True;MH.surface_render_method='BLENDED';[n for n in MH.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Alpha'].default_value=.13;MN=mat('fx_nucleo',None,(.42,.90,1.),1.9);MN.use_backface_culling=True;MN.surface_render_method='BLENDED';[n for n in MN.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Alpha'].default_value=.50;MF=mat('fx_faisca',None,(.80,.45,1.),2.4);MR=mat('fx_raio',None,(.55,.90,1.),2.6)
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)];HB=(0,-.05,.5)
def esfera(r,k=2):
    import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=k,radius=r);b.verts.ensure_lookup_table();v=[list(q.co) for q in b.verts];f=[tuple(q.index for q in p.verts) for p in b.faces];b.free();return v,f,None
def globo(k=3):   # esfera com desenho em volta
    v,f,_=esfera(1,k);nv=[];nf=[];uv=[]
    for t in f:
        P_=A([v[q] for q in t]);u=np.arctan2(P_[:,1],P_[:,0])/(2*pi)+.5
        if u.max()-u.min()>.5:u=np.where(u<.5,u+1,u)
        nf.append(tuple(range(len(nv),len(nv)+3)));nv+=[list(q) for q in P_];uv+=[(float(a),float(np.arcsin(np.clip(z,-1,1))/pi+.5)) for a,z in zip(u,P_[:,2])]
    return nv,nf,uv
def nucleo():   # cascas de fora para dentro: miolo aceso, borda macia
    v=[];f=[]
    for q in(1.75,1.45,1.2,1.,.8,.6):a,b,_=esfera(q,3);f+=[tuple(i+len(v) for i in t) for t in b];v+=a
    return v,f,None
def casca(r,k):   # casca virada para dentro: so aparece o contorno, de qualquer lado
    v,f,_=esfera(r,k);return v,[q[::-1] for q in f],None
def halo():   # cascas uma dentro da outra: brilho redondo de qualquer lado, sem plano cortando a esfera
    v=[];f=[]
    for q in(1.10,1.22,1.36,1.53,1.74,2.0):a,b,_=casca(q/2.3,3);f+=[tuple(i+len(v) for i in t) for t in b];v+=a
    return v,f,None
def tubo(k,r0,r1):
    v=[];f=[];uv=[]
    for i in range(k+1):a=2*pi*i/k;v+=[[cos(a)*r0,sin(a)*r0,0],[cos(a)*r1,sin(a)*r1,1]];uv+=[(i/k,.004),(i/k,.996)]
    for i in range(k):f.append((2*i,2*i+2,2*i+3,2*i+1))
    return v,f,uv
rng=np.random.default_rng(12);NF,NR,NT=18,8,8
def raio(i):
    z=np.linspace(0,1,8);x=np.r_[0,np.cumsum(rng.normal(0,.10,7))];x-=np.linspace(0,x[-1],8);y=rng.normal(0,.05,8);w=.022*(1-.8*z);v=[];f=[]
    for j in range(8):v+=[[x[j]-w[j],y[j],z[j]],[x[j]+w[j],y[j],z[j]],[x[j],y[j]+w[j]*1.4,z[j]]]
    for j in range(7):
        for a,b in((0,1),(1,2),(2,0)):f.append((3*j+a,3*j+b,3*j+3+b,3*j+3+a))
    return v,f,None
add('fx_circulo',quads(1,[(X_,Y_)]),MC,(0,0,.01));add('fx_selo',quads(1,[(X_,Z_)]),MC,HB);add('fx_coluna',tubo(28,.78,.86),MK,(0,0,0));add('fx_giro',quads(1,[(X_,Z_)]),MT,HB)
add('fx_nucleo0',nucleo(),MN,HB);add('fx_nucleo1',nucleo(),MN,HB);add('fx_casca0',casca(1.,3),MA,HB);add('fx_casca1',casca(1.,3),MA,HB);add('fx_halo0',halo(),MH,HB);add('fx_halo1',halo(),MH,HB)
add('fx_brilho0',quads(1,P3),MG,HB);add('fx_brilho1',quads(1,P3),MG,HB)
for i in(0,1):add(f'fx_iris{i}',globo(),MI,HB);add(f'fx_aura{i}',globo(),MU,HB)
for i in range(NT):add(f'fx_brilhorastro{i}',quads(1,P3),MG,HB)
add('fx_clarao0',quads(1,P3),MS,HB);add('fx_clarao1',quads(1,P3),MS,HB)
for i in range(2):add(f'fx_onda{i}',quads(1,[(X_,Y_)]),MO,(0,0,.015))
for i in range(5):add(f'fx_ondaar{i}',quads(1,[(X_,Z_)]),MO,HB)
for i in range(NR):add(f'fx_raio{i}',raio(i),MR,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Circulo','fx_circulo',MC),('FX_Selo','fx_selo',MC),('FX_Coluna','fx_coluna',MK),('FX_Giro','fx_giro',MT),('FX_Nucleo','fx_nucleo',MN),('FX_Iris','fx_iris',MI),('FX_Aura','fx_aura',MU),('FX_Casca','fx_casca',MA),('FX_Halo','fx_halo',MH),('FX_Brilho','fx_brilho',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Raio','fx_raio',MR),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
az=np.arange(NF)*2.39996+rng.uniform(-.2,.2,NF);sp_=rng.uniform(.6,1.2,NF);up_=rng.uniform(.6,1.6,NF);dv=rng.normal(size=(NF,3));dv/=np.linalg.norm(dv,axis=1)[:,None];rd=rng.normal(size=(NR,6,3));rd/=np.linalg.norm(rd,axis=2)[...,None]
env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));sai=lambda u:1-(1-min(1,max(0,u)))**2.4;UP=A([0,0,1.])
def joia(Q,X):return X['Staff']+Q['Staff'].apply(ORBL-H['Staff'])
def fx(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,s=1.,q=I):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    def chao(n,t0,d,R1,p=(0,0,.014)):
        k=(f-t0)/d
        if 0<k<1:put(n,p,R1*(.12+.88*sai(k))*min(1,(1-k)/.18+.02))
    def eclipse(k,p,R_,g=1.):   # esfera da carta Magia Negra
        put(f'fx_nucleo{k}',p,R_*.17*(1+.06*sin(f*1.9)));put(f'fx_iris{k}',p,R_*.60,R.from_rotvec(A([.05,.09,.13])*f));put(f'fx_aura{k}',p,R_*1.0,R.from_rotvec(A([-.04,.03,-.11])*f));put(f'fx_casca{k}',p,R_*1.05+.004);put(f'fx_halo{k}',p,R_*2.3*g,R.from_rotvec(A([.11,.17,.23])*f))
    def solta(t0,p,vel,ids,life,gr=2.2,dirs=None):
        for i in ids:
            q=(f-t0)/FPS;L=(life+(i%4)*3)/FPS
            if 0<=q<L:v=(A([cos(az[i])*sp_[i],sin(az[i])*sp_[i],up_[i]]) if dirs is None else dirs[i]*(.6+.8*sp_[i]))*vel;g=A([0,0,-gr]);put(f'fx_faisca{i:02d}',A(p)+v*q*(1-.4*q)+g*q*q/2,(1-q/L)*1.3,swing(UP,v+g*q))
    def leque(a,b,rai=.50):
        if a<=f<=b:s=Q['Staff'].apply(D0);n=Q['Hand.R'].apply(AXS);put('fx_giro',X['Staff'],rai*env(f,a-1,a+4,b-5,b+1)**.4,alinha((0,1,0),(0,0,1),n,s))
    def raios(a,b,p,R0,L0):
        if a<=f<=b:
            for i in range(NR):
                j,ph=divmod(f-a+i*3,6)
                if ph<3 and f-a>=ph:d=rd[i,j%6];put(f'fx_raio{i}',A(p)+d*R0*.92,(L0*.8,L0*.8,L0*(1.05-.2*ph)),swing(UP,d)*R.from_rotvec([0,0,i*1.3+j]))
    if clip=='Summon':
        s=env(f,0,13,108,126);put('fx_circulo',(0,0,.009),(.95*s,.95*s,1),R.from_rotvec([0,0,f*.022]));s=env(f,8,26,82,98);b=1+.04*sin(f*.7);put('fx_coluna',(0,0,0),(b*env(f,8,22,90,98),b*env(f,8,22,90,98),1.65*s),R.from_rotvec([0,0,f*.03]))
        chao('fx_onda0',75,15,.95);chao('fx_onda1',101,24,1.7);leque(85,99);solta(101,(0,0,.25),1.25,range(NF),17)
        if 18<=f<=92:
            for i in range(NF):q=(f*.021*(1+.3*sp_[i])+i/NF)%1;put(f'fx_faisca{i:02d}',(cos(az[i]+q*2.2)*.70,sin(az[i]+q*2.2)*.70,q*1.35),sin(pi*q)*env(f,17,26,84,93))
        jo=joia(Q,X);c=env(f,97,102,112,124);k=1+.8*max(0,1-abs(f-102)/4)
        if c>0:put('fx_brilho0',jo,.15*c*k*(1+.08*sin(f*1.7)),R.from_rotvec([0,0,f*.1]))
        c=env(f,99,102,105,112)
        if c>0:put('fx_clarao0',jo,.30*c,R.from_rotvec([0,f*.12,0]))
    if clip=='Attack':
        jo=joia(Q,X);QF,XF=quadro('Attack',FIRE);p0=joia(QF,XF);dr=TGT-p0;L=np.linalg.norm(dr);dn=dr/L;qd=swing([0,-1,0],dn)
        s=env(f,25,34,78,90)
        if s>0:put('fx_circulo',(0,0,.009),(.72*s,.72*s,1),R.from_rotvec([0,0,-f*.045]))
        leque(11,26)
        if 28<=f<FIRE:   # a esfera nasce na joia e puxa a luz em volta
            k=sm((f-28)/17);eclipse(0,jo,.115*k*(1+.05*sin(f*2.1)));put('fx_brilho0',jo,.42*k**.7*(1-sm((f-32)/6)),R.from_rotvec([0,0,f*.13]))
            for i in range(NF):
                q=((f-28)/13+i/NF)%1;put(f'fx_faisca{i:02d}',jo+dv[i]*.50*(1-q)**1.4,1.0*sin(pi*q)*env(f,28,33,FIRE-4,FIRE),swing(UP,-dv[i]))
            for i in range(3):
                q=((f-30)/12+i/3)%1
                if f>=30:put(f'fx_ondaar{i}',jo,.42*(1-q)**1.1*min(1,q*5)*env(f,30,33,FIRE-3,FIRE),E3((60*i,40*(i-1),60*i)))
        raios(36,FIRE-2,jo,.115,.17)
        s=env(f,34,43,54,63)
        if s>0:put('fx_selo',p0+dn*.20,(.44*s,1,.44*s),qd*R.from_rotvec([0,f*.07,0]))
        if FIRE<=f<=HITQ:   # voo
            u=(f-FIRE)/(HITQ-FIRE);u=u*(.75+.25*u);p=p0+dr*u;eclipse(0,p,.115+.02*u)
        for i in range(NT):   # rastro: pontos de luz deixados no caminho
            u=(i+.5)/NT;ti=FIRE+(HITQ-FIRE)*u**.85;q=(f-ti)/9
            if 0<=q<1:put(f'fx_brilhorastro{i}',p0+dr*u*.96,.27*(1-q)**1.2,R.from_rotvec(A([.1,.2,.3])*f+i))
        if FIRE<=f<=FIRE+8:t=f-FIRE;put('fx_clarao0',p0,[.30,.42,.34,.25,.17,.11,.06,.03,.012][t],R.from_rotvec([0,.25*t,0]))
        for i in range(2):
            q=(f-FIRE-1-3*i)/10
            if 0<q<1:put(f'fx_ondaar{3+i}',p0+dn*(.12+.25*q),(.12+.42*sai(q))*min(1,(1-q)/.4),qd)
        t=f-HITQ
        if t>=0:   # implosao negra: cresce, treme, some para dentro e solta a onda
            R_=.40*sai(t/6)*(1-sm((t-13)/7))*(1+.03*sin(t*2.7))
            if 0<t<20:eclipse(1,TGT,max(R_,.0002),(1+.25*max(0,1-t/5))*.72);put('fx_brilho1',TGT,1.05*env(t,14,18,19,25)*(1+.06*sin(t*1.9)),R.from_rotvec(A([.05,.08,.1])*t))
            if t<=8:put('fx_clarao1',TGT-dn*.05,[.45,.95,.80,.55,.36,.22,.12,.06,.02][t],R.from_rotvec([0,.2*t,0]))
            if 19<=t<=26:put('fx_clarao1',TGT,[.25,.62,.50,.34,.21,.12,.06,.02][t-19],R.from_rotvec([0,1+.2*t,0]))
            raios(HITQ+3,HITQ+17,TGT,max(R_,.05),.30)
            for i,(a,d,m) in enumerate(((1,13,.75),(5,14,.62),(19,14,.85))):
                q=(t-a)/d
                if 0<q<1:put(f'fx_ondaar{i}',TGT,m*(.2+.8*sai(q))*min(1,(1-q)/.35),qd*E3((0,0,(0,35,-20)[i])))
            chao('fx_onda0',HITQ+1,17,1.05,TGT*A([1,1,0])+A([0,0,.014]));chao('fx_onda1',HITQ+19,18,.95,TGT*A([1,1,0])+A([0,0,.014]))
            solta(HITQ+1,TGT,1.35,range(NF),11,1.5,dv);solta(HITQ+20,TGT,1.0,range(NF),10,1.8,dv)
    if clip in('Damage','Destroy'):solta(1,(0,-.10,.72),.85,range(10),8,2.4)
    if clip=='Destroy':
        chao('fx_onda0',49,18,1.05);s=env(f,54,68,102,115);put('fx_circulo',(0,0,.009),(.92*s,.92*s,1),R.from_rotvec([0,0,-f*.025]));w=env(f,54,68,108,115);put('fx_coluna',(0,0,0),(w,w,.85*env(f,58,76,98,114)),R.from_rotvec([0,0,-f*.03]))
        if 64<=f<=114:
            for i in range(NF):q=((f-64)*.026*(1+.3*sp_[i])+i/NF)%1;put(f'fx_faisca{i:02d}',(cos(az[i])*.62*sp_[i],sin(az[i])*.62*sp_[i],q*1.05),sin(pi*q)*1.1*env(f,64,72,104,115))
    return r
