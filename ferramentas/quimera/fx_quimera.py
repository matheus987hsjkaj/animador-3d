# efeitos proprios da Quimera: vento. Riscos de ar no salto, rasgos de garra e rajada no alvo, onda e poeira no chao; faiscas curtas no golpe levado; escudo padrao
from scipy.ndimage import gaussian_filter as gf
esc=escudo(SH,SHY);C0,C1=(.10,.62,.66),(.94,1.,.98)
rs=np.random.default_rng(4);vv,uu=np.mgrid[0:128,0:64].astype(float);vv/=127;uu=uu/63*2-1
nz_=gf(rs.normal(size=(128,64)),(16,1.6));nz_/=nz_.std();risco=np.exp(-(uu/.55)**2)*np.clip(.55+.42*nz_,0,1)*np.sin(pi*vv)**.8*np.clip((1-abs(uu))/.25,0,1)
def vert(f,c0,c1,w=8,h=128):u=np.linspace(0,1,h);p=np.ones((h,w,4));p[...,:3]=(A(c0)+(A(c1)-A(c0))*u[:,None])[:,None];p[...,3]=np.clip(f(u),0,1)[:,None];return p
nf=gf(rs.normal(size=(128,128)),8);nf=nf/nf.std();fa=np.clip(np.exp(-(rr/.55)**2)*(1+.30*nf)-.12,0,1)*fd*.60;pf=np.ones((128,128,4));pf[...,:3]=[.62,.56,.48];pf[...,3]=fa
MV=mat('fx_vento',tex('fx_vento',risco*.75,C0,C1),st=1.3);MA=mat('fx_anel',img('fx_anel',vert(lambda u:np.sin(pi*u**2.2)**1.4*.9,(.10,.55,.60),(.90,1.,.98))),st=1.5);MR=mat('fx_rasgo',img('fx_rasgo',vert(lambda u:np.sin(pi*u)**.7*(.35+.65*u),(.06,.60,.68),(.97,1.,1.))),st=2.)
MG,MS=mat('fx_brilho',tex('fx_brilho',BRILHO*.8,C0,C1),st=1.4),mat('fx_clarao',tex('fx_clarao',CLARAO,C0,C1),st=1.8);MP=mat('fx_poeira',img('fx_poeira',pf),st=.55);MF=mat('fx_faisca',None,(.55,.95,.95),2.2)
def anel(k,a,b_):
    v=[];uv=[]
    for i in range(k+1):
        t=2*pi*i/k
        for r,w in((a,.004),(b_,.996)):v.append([np.cos(t)*r,np.sin(t)*r,0]);uv.append((i/k,w))
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)],uv
def lua(k,Rr,ab,larg):   # rasgo de garra: meia-lua fina em pe, de frente para o alvo (plano XZ), afinando nas pontas
    v=[];uv=[]
    for i in range(k+1):
        t=i/k;a=np.radians(-ab/2+ab*t);w=larg*np.sin(pi*t)**.8
        for q,u in((-w,.004),(w*.35,.996)):v.append([(Rr+q)*np.cos(a)-Rr,-.02*np.sin(pi*t),(Rr+q)*np.sin(a)]);uv.append((t,u))
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)],uv
def faixa(larg):   # risco de ar ao longo de Y (0 a 1), duas laminas cruzadas
    v=[];f=[];uv=[]
    for d in((1,0,0),(0,0,1)):k=len(v);d=A(d)*larg;v+=[-d,d,d+[0,1,0],-d+[0,1,0]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
HB=(0,-.1,.5);NV,NR,NP,NF=8,6,6,14;P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
for i in range(NV):add(f'fx_vento{i}',faixa(.035),MV,HB)
for i in range(NR):add(f'fx_rasgo{i}',lua(14,.34,96,.030),MR,HB)
for i in range(3):add(f'fx_anel{i}',anel(36,.72,1.),MA,(0,0,.015))
for s in 'LR':add('fx_garra'+s,quads(.13,P3),MG,HB)
add('fx_clarao',quads(.30,P3),MS,HB);add('fx_halo',quads(.30,P3),MG,HB)
for i in range(NP):add(f'fx_poeira{i}',quads(.17,P3),MP,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
H0=monta_fx((('FX_Vento','fx_vento',MV),('FX_Rasgo','fx_rasgo',MR),('FX_Anel','fx_anel',MA),('FX_Garra','fx_garra',MG),('FX_Halo','fx_halo',MG),('FX_Clarao','fx_clarao',MS),('FX_Poeira','fx_poeira',MP),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
rng=np.random.default_rng(12);az=rng.uniform(0,2*pi,NF);sp1=rng.uniform(.5,1.2,NF);up1=rng.uniform(.7,1.7,NF);UP=[0,0,1.];MIRA=A(ALVO_);env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]))
VT=[(-.30,.62,0,.80),(.34,.70,1,.9),(-.42,.36,3,.7),(.42,.34,2,.75),(-.12,.86,4,.65),(.14,.20,1,.7),(-.22,.16,5,.6),(.24,.90,3,.7)]   # (x, z em relacao ao corpo, atraso, comprimento)
RG=[(-.11,.06,-20,0),(0,.02,-14,1),(.11,-.02,-8,2),(.12,.06,200,3),(.01,.02,194,4),(-.10,-.02,188,5)]   # tres rasgos por pata, cruzados
def fx(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    def ondan(n,t0,d,R1,p=(0,0,0),z=.015):
        k=(f-t0)/d
        if 0<=k<=1:e=1-(1-k)**2.4;put(n,A(p)*[1,1,0]+[0,0,z],I,(R1*e,R1*e,1))
    def faiscas(t0,p,vel=1.,ids=range(NF),life=20):
        for i in ids:
            q=(f-t0-(i%3))/30;L=(life+(i%4)*3)/30
            if 0<=q<L:v=A([np.cos(az[i])*sp1[i],np.sin(az[i])*sp1[i],up1[i]])*vel;gv=A([0,0,-2.6]);put(f'fx_faisca{i:02d}',A(p)+v*q+gv*q*q/2,swing(UP,v+gv*q),(1-q/L)*1.1)
    if clip=='Attack':
        h=X['Chest']
        for i,(x,z,dl,cp) in enumerate(VT):   # riscos de ar que ficam para tras do corpo, na ida e na volta
            q=(f-SAI-2-dl)/11
            if 0<=q<=1:put(f'fx_vento{i}',[x*1.1,h[1]+.05+.75*q,h[2]-.45+z],I,(1.,cp*np.sin(pi*q)**.8,1.))
            q=(f-VOL-2-dl)/12
            if 0<=q<=1:put(f'fx_vento{i}',[x*1.1,h[1]-.35-.70*q,h[2]-.45+z],rz_(180),(.9,cp*.85*np.sin(pi*q)**.8,.9))
        for s in 'LR':
            e=env(f,SAI+7,HITQ-3,HITQ+1,POUSO+3)
            if e>0:put('fx_garra'+s,X[f'FToe.{s}']+Q[f'FToe.{s}'].apply([0,-.05,-.03]),E3((0,f*11,0)),e*(1+.12*sin(f*2.1)))
        for i,(x,z,g,dl) in enumerate(RG):
            q=(f-HITQ+1-dl*.7)/11
            if 0<=q<=1:e=min(1,q/.18)*(1-max(0,(q-.35)/.65))**.8;put(f'fx_rasgo{i}',MIRA+A([x,-.03-.01*i,z]),ry_(g),(1.05*(.6+.4*min(1,q*4)),1.,1.15)*A(e))
        u=(f-HITQ)/9
        if 0<=u<=1:e=(1-u)**1.2*min(1,(f-HITQ+1)/2);put('fx_clarao',MIRA,E3((f*7,0,f*5)),1.45*e);put('fx_halo',MIRA,E3((0,f*9,0)),1.6*e)
        ondan('fx_anel0',HITQ+1,15,.85,MIRA,.020);ondan('fx_anel1',POUSO+1,17,1.05,MIRA,.014)
        for i in range(NP):
            q=(f-POUSO-(i%3))/22
            if 0<=q<1:a=i*2*pi/NP+.4;put(f'fx_poeira{i}',MIRA*[1,1,0]+[np.cos(a)*(.22+.40*q),np.sin(a)*(.18+.30*q),.10+.16*q],E3((q*30,i*50,q*40)),(.55+1.*q)*np.clip(q/.15,0,1)*np.clip((1-q)/.5,0,1)**.7)
        for i in range(NF):
            q=(f-HITQ)/18
            if 0<=q<1:d=nz([np.cos(az[i]),.30+.4*sp1[i]*np.sin(az[i]),abs(np.sin(az[i]))+.25]);put(f'fx_faisca{i:02d}',MIRA+d*(.05+.70*sp1[i]*q)+A([0,0,-.55*q*q]),swing(UP,d-A([0,0,.8*q])),(1-q)*1.2)
    if clip in('Damage','Destroy'):faiscas(1,(0,-.36,.55),.8,range(8),8)
    if f in(0,CL[clip][1]):
        for k in r:
            if k!='fx_shield':r[k]=(r[k][0],r[k][1],(1e-4,)*3)
    return r
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
