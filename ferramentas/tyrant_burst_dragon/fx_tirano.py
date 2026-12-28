# luz dourada das asas (carta), joia azul da testa, tres rajadas de luz pela boca, circulo, coluna, ondas, frestas de luz, faiscas e escudo padrao
from scipy.ndimage import gaussian_filter as gf
from scipy.interpolate import griddata
esc=escudo(SH,SHY)
O0,O1=(1.,.70,.20),(1.,1.,.90);Z0,Z1=(.12,.42,1.),(.85,.98,1.)   # dourado da carta e azul da joia
# --- texturas
n_=512;Y2,X2=np.mgrid[0:n_,0:n_];X2=(X2+.5)/n_*2-1;Y2=(Y2+.5)/n_*2-1;r_=np.hypot(X2,Y2);th_=np.arctan2(Y2,X2);li=lambda d,w:np.exp(-(d/w)**2)
al=li(r_-.93,.013)+li(r_-.85,.006)+li(r_-.50,.009)+li(r_-.22,.009)+.35*np.clip(1-abs(r_-.93)/.07,0,1)+((r_>.865)&(r_<.905)&(np.cos(th_*27)>.35))*.7
for k in range(3):   # tres triangulos cruzados: as tres rajadas
    a0=k*2*pi/9+pi/2;d=np.max([X2*np.cos(a0+j*2*pi/3+pi/3)+Y2*np.sin(a0+j*2*pi/3+pi/3) for j in range(3)],0);al+=li(d-.425,.009)*(r_<.86)
for k in range(9):a0=k*2*pi/9+pi/2;al+=li(np.hypot(X2-.675*np.cos(a0),Y2-.675*np.sin(a0))-.030,.008)*.8
al=np.clip(al+.15*np.clip(1-r_,0,1),0,1);px=np.ones((n_,n_,4));px[...,1]=.55+.42*al;px[...,2]=.10+.68*al**2;px[...,3]=al*(r_<1);iC=img('fx_circulo',px)
def vert(f,c0,c1,w=8,h=128):u=np.linspace(0,1,h);p=np.ones((h,w,4));p[...,:3]=(A(c0)+(A(c1)-A(c0))*u[:,None])[:,None];p[...,3]=np.clip(f(u),0,1)[:,None];return p
iK=img('fx_coluna',vert(lambda u:.46*(1-u)**1.3,(1.,.93,.62),(1.,.55,.10)));iA=img('fx_anel',vert(lambda u:np.sin(pi*u**2.2)**1.4*.95,(1.,.55,.10),(1.,.96,.80)))
w_=np.abs(np.linspace(-1,1,32));fp=np.linspace(0,1,128)[:,None];pf=np.ones((128,32,4));q_=np.clip(.52*np.exp(-(w_/.42)**2)*np.clip((1-w_)/.4,0,1)*np.sin(pi*np.clip(fp*.96+.02,0,1))**.7*(1-.45*fp),0,1);pf[...,1]=.80;pf[...,2]=.42;pf[...,3]=q_;iF=img('fx_fresta',pf)
rs=np.random.default_rng(4);vv,uu=np.mgrid[0:128,0:64].astype(float);vv/=127;uu=uu/63*2-1;lg=.16+.62*vv**.75;co_=np.exp(-(uu/(.42*lg))**2)+.45*np.exp(-(uu/lg)**2)*(.6+.4*np.sin(uu*21+vv*9+rs.random()*6));co_+=.8*np.exp(-(uu/(.22*lg))**2);co_*=vv**1.2*np.clip((1-abs(uu))/.2,0,1)*np.clip((1-vv)/.05,0,1);IT=tex('fx_cauda',co_,O0,O1)   # cometa: cabeca em v=1
IG,IS,IO=tex('fx_brilho',BRILHO,O0,O1),tex('fx_clarao',CLARAO,O0,O1),tex('fx_onda',ONDA,O0,O1);IJ,IE=tex('fx_joia',BRILHO,Z0,Z1),tex('fx_joiaraio',CLARAO,Z0,Z1)
MC,MK,MA,MFR=mat('fx_circulo',iC,st=1.6),mat('fx_coluna',iK,st=1.3),mat('fx_anel',iA,st=1.6),mat('fx_fresta',iF,st=1.2);MT,MG,MS,MO=mat('fx_cauda',IT,st=1.9),mat('fx_brilho',IG,st=1.5),mat('fx_clarao',IS,st=1.7),mat('fx_onda',IO,st=1.4);MJ,ME=mat('fx_joia',IJ,st=1.7),mat('fx_joiaraio',IE,st=1.9);MF=mat('fx_faisca',None,(1.,.62,.16),2.5)
# --- pecas
HB=(0,-.05,.5);HC=(0,0,.008);NF=18;rng=np.random.default_rng(29)
def tubo(k,r0,r1):
    v=[];f=[];uv=[]
    for j in(0,1):
        for i in range(k+1):a=2*pi*i/k;v.append([np.cos(a)*(r0,r1)[j],np.sin(a)*(r0,r1)[j],j]);uv.append((i/k,.004+.992*j))
    for i in range(k):f.append((i,i+1,i+k+2,i+k+1))
    return v,f,[tuple(x) for x in uv]
def anel(k,a,b_):
    v=[];f=[];uv=[]
    for i in range(k+1):
        t=2*pi*i/k
        for r,w in((a,.004),(b_,.996)):v.append([np.cos(t)*r,np.sin(t)*r,0]);uv.append((i/k,w))
    return v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)],uv
def porv(g):v,f,uv=g;return v,f,[uv[j] for q in f for j in q] if 0 else uv
def lamina(n,larg):   # laminas cruzadas ao longo de -Y (0 a 1), v da textura cresce para a frente
    v=[];f=[];uv=[]
    for a in range(n):
        c,s=np.cos(pi*a/n),np.sin(pi*a/n);k=len(v);v+=[[-c*larg,0,-s*larg],[c*larg,0,s*larg],[c*larg,-1,s*larg],[-c*larg,-1,-s*larg]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
add('fx_circulo',([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],[(0,1,2,3)],UVQ),MC,HC);add('fx_coluna',tubo(28,.80,.86),MK,(0,0,0))
for i in range(3):add(f'fx_anel{i}',anel(36,.72,1.),MA,(0,0,.015))
FR=[(-.62,.30,-9,1.25),(.70,.42,11,1.35),(-.30,.70,-4,1.6),(.28,.62,6,1.5),(-.95,-.10,-15,1.05),(1.0,.02,16,1.1)]
for i in range(len(FR)):add(f'fx_fresta{i}',([[-.13,0,0],[.13,0,0],[.09,0,1],[-.09,0,1],[0,-.13,0],[0,.13,0],[0,.09,1],[0,-.09,1]],[(0,1,2,3),(4,5,6,7)],UVQ*2),MFR,(FR[i][0],FR[i][1],0))
add('fx_joia',quads(.080,P3),MJ,HB);add('fx_joiaraio',quads(.125,[(X_,Z_),(Y_,Z_)]),ME,HB);add('fx_carga',quads(.17,P3),MG,HB);add('fx_boca',quads(.27,P3),MS,HB)
add('fx_cometa',lamina(3,1.),MT,HB);add('fx_bola',quads(.17,P3),MG,HB)
for i in range(2):add(f'fx_estouro{i}',quads(.17,P3),MG,HB);add(f'fx_clarao{i}',quads(.27,P3),MS,HB);add(f'fx_onda{i}',quads(.24,[(X_,Z_)]),MO,HB)
for i in range(2):add(f'fx_puxa{i}',quads(.24,[(X_,Z_)]),MO,HB)
for i in range(NF):add(f'fx_faisca{i:02d}',FAI,MF,HB)
for s in 'LR':
    for k in(2,3,4,5):add(f'fx_asa{k}.{s}',([],[],None),None,H[f'Wing{k}.{s}'])
H0=monta_fx((('FX_Circulo','fx_circulo',MC),('FX_Coluna','fx_coluna',MK),('FX_Anel','fx_anel',MA),('FX_Fresta','fx_fresta',MFR),('FX_JoiaRaio','fx_joiaraio',ME),('FX_Carga','fx_carga',MG),('FX_Boca','fx_boca',MS),('FX_Cometa','fx_cometa',MT),('FX_Bola','fx_bola',MG),('FX_Estouro','fx_estouro',MG),('FX_Clarao','fx_clarao',MS),('FX_Onda','fx_onda',MO),('FX_Puxa','fx_puxa',MO),('FX_Faiscas','fx_faisca',MF)),esc,SHY)
def malha(name,V,F,U,G,m):   # G: lista de [(osso,peso)] por vertice
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],F);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);l=me.uv_layers.new(name='UVMap')
    for i,j in enumerate([j for q in F for j in q]):l.data[i].uv=U[j]
    for i,g in enumerate(G):
        for b,w in g:(ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i],w,'REPLACE')
    me.materials.append(m);ob.parent=rg;ob.modifiers.new('Armature','ARMATURE').object=rg
jv,jf,ju=quads(.080,P3);malha('FX_Joia',[A(v)+HB for v in jv],jf,ju,[[('fx_joia',1)]]*len(jv),MJ)
# --- luz das asas: folha fina dos dois lados da membrana, recortada pela silhueta da propria asa
SC_=MED['SC'];TO=lambda p:(A(p)-[MED['OX'],MED['OY'],0])*SC_;ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1));TS=[.0,.24,.48,.74];FCS=A([p.vertices[:] for p in o.data.polygons])
def luz_asa(s):
    w,fd,sp_,LS,md=MED['EIX'][s];w=A([TO(v) for v in w]);md=TO(md);LS=LS*SC_;LF=np.linalg.norm(w[2]-w[1]);nn=np.cross(fd,sp_);m=A([d.startswith('Wing') and d.endswith(s) and d[4]!='1' for d in dm])
    c=co-md;u=c@sp_/LS;h=(co-w[1])@fd/LF;k=c@nn;u0,u1,h0,h1=-.02,1.03,-.42,1.10;TU,TV=128,96
    im=np.zeros((TV,TU));gx,gy=np.meshgrid((np.arange(TU)+.5)/TU*(u1-u0)+u0,(np.arange(TV)+.5)/TV*(h1-h0)+h0)
    for t in FCS[m[FCS].all(1)]:
        a,b,d=[A([u[i],h[i]]) for i in t];D_=(b-a)[0]*(d-a)[1]-(b-a)[1]*(d-a)[0]
        if abs(D_)<1e-9:continue
        x0,x1=[int(np.clip((v-u0)/(u1-u0)*TU,0,TU-1)) for v in(min(a[0],b[0],d[0]),max(a[0],b[0],d[0]))];y0,y1=[int(np.clip((v-h0)/(h1-h0)*TV,0,TV-1)) for v in(min(a[1],b[1],d[1]),max(a[1],b[1],d[1]))]
        X,Y=gx[y0:y1+1,x0:x1+1]-a[0],gy[y0:y1+1,x0:x1+1]-a[1];p=(X*(d-a)[1]-Y*(d-a)[0])/D_;q=(Y*(b-a)[0]-X*(b-a)[1])/D_;im[y0:y1+1,x0:x1+1]=np.maximum(im[y0:y1+1,x0:x1+1],(p>=-.02)&(q>=-.02)&(p+q<=1.02))
    mk_=np.clip(gf(im,1.1)*1.15,0,1);an=np.arctan2(gy-1.,gx*LS/LF);raio=.5+.5*np.sin(an*26+1.3*np.sin(an*9));a_=mk_*(.42+.34*raio+.20*np.exp(-gx/.35));P=np.ones((TV,TU,4));P[...,:3]=A(O0)*[1,1.12,1.4]+(A(O1)-A(O0)*[1,1.12,1.4])*np.clip(a_*1.05,0,1)[...,None]**1.6;P[...,3]=np.clip(a_,0,.80);MW=mat('fx_asa'+s,img('fx_asa'+s,P),st=1.35)
    NU,NV=10,8;U=np.linspace(u0,u1,NU+1);Vv=np.linspace(h0,h1,NV+1);V=[];F=[];UVv=[];G=[];mi=np.where(m)[0]
    for lado in(1,-1):
        b0=len(V)
        for y in Vv:
            for x in U:
                d=np.hypot((u[mi]-x)*LS,(h[mi]-y)*LF);pr=mi[np.argsort(d)[:14]];pr=pr[d[np.argsort(d)[:14]]<d.min()+.06];z=(k[pr]*lado).max()*lado+lado*.007
                V.append(md+sp_*x*LS+fd*(y-.5)*LF+nn*z);UVv.append(((x-u0)/(u1-u0),(y-h0)/(h1-h0)));ws=[1.]
                for j in(1,2,3):a=float(ss(A(x),TS[j]-.03-[.10,.11,.11][j-1],TS[j]-.03+[.10,.11,.11][j-1]));ws.append(ws[-1]*a);ws[-2]*=1-a
                G.append([(f'fx_asa{j+2}.{s}',float(v)) for j,v in enumerate(ws) if v>.01])
        for j in range(NV):
            for i in range(NU):
                a=b0+j*(NU+1)+i;q=(a,a+1,a+NU+2,a+NU+1);cx,cy=int((i+.5)/NU*TU),int((j+.5)/NV*TV)
                if im[max(int(j/NV*TV)-1,0):int((j+1)/NV*TV)+1,max(int(i/NU*TU)-1,0):int((i+1)/NU*TU)+1].any():F.append(q)
    ks=sorted({i for q in F for i in q});re_={a:i for i,a in enumerate(ks)};malha('FX_Asa_'+s,[V[i] for i in ks],[tuple(re_[i] for i in q) for q in F],[UVv[i] for i in ks],[G[i] for i in ks],MW)
for s in 'LR':luz_asa(s)
# --- animacao
az=rng.uniform(0,2*pi,NF);sp1=rng.uniform(.5,1.2,NF);up1=rng.uniform(.7,1.7,NF);dirs=rng.normal(size=(NF,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None];env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));UP=[0,0,1.];VOO=6;vida=lambda q:np.sin(pi*np.clip((q-.09)/.82,0,1))   # some por 2 quadros antes de recomecar o caminho
def fx(clip,f,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def put(n,p,q=I,s=1.):s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),1e-4) for v in s))
    g=lambda b,p:X[b]+Q[b].apply(p-H[b]);joia=g('Head',JOIA);frente=Q['Head'].apply(nz([0,-.93,.37]))
    boca=(g('Head',U(-.036,-.300,.372))+g('Jaw',U(-.036,-.268,.372)))/2
    for s in 'LR':   # a luz acompanha os ossos da asa mesmo apagada
        for k in(2,3,4,5):r[f'fx_asa{k}.{s}']=(X[f'Wing{k}.{s}'],Q[f'Wing{k}.{s}'],(1e-4,)*3)
    def asas(a,b,passo=2,volta=2,pisca=None):   # acende da raiz para a ponta e apaga da ponta para a raiz
        for s in 'LR':
            for k in(2,3,4,5):
                e=min(np.clip((f-a-(k-2)*passo)/3,0,1),np.clip((b+(5-k)*volta-f)/3,0,1))
                if pisca and pisca(f):e=0
                put(f'fx_asa{k}.{s}',X[f'Wing{k}.{s}'],Q[f'Wing{k}.{s}'],e)
    def brilho_joia(e,kk=1.):
        if e>.01:put('fx_joia',joia+frente*.02,Q['Head'],e*(1+.12*sin(f*2.1)));put('fx_joiaraio',joia+frente*.03,Q['Head']*E3((0,f*5.,0)),e**1.5*kk*(.85+.2*sin(f*2.7)))
    def ondan(n,t0,d,R1,p=(0,0,0),z=.015):
        k=(f-t0)/d
        if 0<=k<=1:e=1-(1-k)**2.4;put(n,A(p)*[1,1,0]+[0,0,z],I,(R1*e,R1*e,1))
    def faiscas(t0,p,vel=1.,ids=range(NF),life=20):
        for i in ids:
            q=(f-t0-(i%5))/30;L=(life+(i%4)*4)/30
            if 0<=q<L:v=A([np.cos(az[i])*sp1[i],np.sin(az[i])*sp1[i],up1[i]])*vel;gv=A([0,0,-2.6]);put(f'fx_faisca{i:02d}',A(p)+v*q+gv*q*q/2,swing(UP,v+gv*q),(1-q/L)*1.15)
    def frestas(a,b,ids=range(len(FR)),alt=1.):   # raios de luz que descem das nuvens, como no fundo da carta
        for i in ids:
            e=env(f,a+i*2,a+8+i*2,b-8-i,b-i)
            if e>0:put(f'fx_fresta{i}',(FR[i][0],FR[i][1],0),E3((0,FR[i][2],0)),(e*(1+.15*sin(f*.33+i*2)),e*(1+.15*sin(f*.33+i*2)),FR[i][3]*alt*(.35+.65*e)))
    if clip=='Summon':
        s=env(f,0,12,108,126);put('fx_circulo',(0,0,.008),E3((0,0,f*1.1)),(.95*s,.95*s,1));s=env(f,8,24,90,93);pu=1+.05*sin(f*.7);put('fx_coluna',(0,0,0),E3((0,0,f*2)),(s*pu,s*pu,1.75*env(f,8,30,74,91)))
        ondan('fx_anel0',93,22,1.65);ondan('fx_anel1',69,14,.95);ondan('fx_anel2',113,20,1.25);faiscas(92,(0,0,.35),1.3);frestas(84,136);asas(89,124,1,2);brilho_joia(env(f,76,91,116,134)*(1+.8*max(0,1-abs(f-93)/4)),1.2)
        if 18<=f<84:
            for i in range(NF):q=(f*.022*(1+.4*sp1[i])+i/NF)%1;put(f'fx_faisca{i:02d}',A([np.cos(az[i]+q*2)*.70,np.sin(az[i]+q*2)*.70,q*1.2]),I,vida(q)*.9*env(f,18,26,76,84))
    if clip=='Attack':
        T0=TIRO[0][0];TF=TIRO[-1][0];asas(20,TF+8,1.5,2);brilho_joia(env(f,12,34,TF+4,TF+18)*(.75+.55*env(f,12,42,TF,TF+10)),1.)
        d0=nz(Q['Head'].apply(EIXO));ab=env(f,16,T0-3,TF+1,TF+9);bat=max(max(0,1-abs(f-t-.5)/2.6) for t,_ in TIRO)
        carr=1. if f<T0 else max(.35,max(np.clip((f-t+9)/8,0,1)*(f<t) for t,_ in TIRO))   # recarrega entre uma rajada e outra
        if ab>0:put('fx_carga',boca+d0*.02,E3((f*9,f*7,0)),ab**.8*(.80*carr+.75*bat)*(1+.12*sin(f*2.3)))
        if bat>0:put('fx_boca',boca+d0*.05,swing(UP,d0)*E3((0,0,f*17)),1.15*bat)
        for i in range(2):   # aneis de luz puxados para a boca
            q=((f-16)/10+i/2)%1
            if 16<=f<T0-1:put(f'fx_puxa{i}',boca+d0*.03,swing([0,-1,0],d0)*E3((14*(1-2*i),0,12*(2*i-1))),1.15*(1-q)**1.1*np.sin(pi*min(q*1.6+.15,1))**.5*env(f,16,21,T0-4,T0-1))
        if 14<=f<T0:
            for i in range(NF):q=((f-14)/14+i/NF)%1;d=dirs[i]*A([1,-.6*np.sign(dirs[i][1])*-1 if dirs[i][1]>0 else 1,1]);put(f'fx_faisca{i:02d}',boca+d*.40*(1-q)**1.3,swing(UP,-d),vida(q)*.65*env(f,14,20,T0-4,T0))
        for j,(t0,mx) in enumerate(TIRO):
            t=f-t0;mx=A(mx);gr=1.35 if j==2 else 1.;ida=j%2
            if t0<=f<=t0+VOO:   # voo
                _,_,p0=0,0,_boca(clip,t0);k=min((t+.6)/VOO,1);v=mx-p0;L=np.linalg.norm(v);dn=v/L;p=p0+v*k;cp=min(L*k,.95*gr);put('fx_cometa',p-dn*cp*.96+dn*.05,swing([0,-1,0],dn)*R.from_rotvec([0,f*.9,0]),(.135*gr,cp,.135*gr))
                if t<VOO:put('fx_bola',p,E3((f*40,f*31,0)),(.82+.15*sin(f*2.))*gr)
            u=(t-VOO)/11
            if 0<=u<=1:   # estouro
                e=(1-u)**.8*(min(1,(t-VOO+1)/2));put(f'fx_estouro{ida}',mx,E3((f*9,f*5,0)),2.0*gr*e);put(f'fx_clarao{ida}',mx,E3((f*13,0,f*7)),1.7*gr*(1-u)**1.4*min(1,(t-VOO+1)/2));put(f'fx_onda{ida}',mx,E3((8*(1-j),0,0)),(.5+2.0*gr*(1-(1-u)**2))*(1 if u<.6 else (1-u)/.4))
            ondan(f'fx_anel{j}',t0+VOO+1,18 if j==2 else 13,.95 if j==2 else .60,mx,.012+.004*j)
            ids=range(j*5,j*5+5) if j<2 else range(10,NF)
            for i in ids:
                q=(t-VOO)/16
                if 0<=q<1:d=nz([np.cos(az[i]),.5+.4*sp1[i],abs(np.sin(az[i]))+.25]);put(f'fx_faisca{i:02d}',mx+d*(.06+.62*sp1[i]*gr*q)+A([0,0,-.42*q*q]),swing(UP,d-A([0,0,.8*q])),(1-q)*1.25)
    if clip=='Damage':faiscas(1,(0,-.24,.55),.9,range(9),10)
    if clip=='Destroy':
        faiscas(1,(0,-.24,.55),1.,range(9),12);ondan('fx_anel0',52,18,1.05);ondan('fx_anel1',100,16,1.0);asas(27,42,1,2,lambda q:q in(33,36,37,41));brilho_joia(env(f,24,31,42,56)*(.55 if f%3==0 and f>38 else 1),1.)
        s=env(f,60,74,104,117);put('fx_circulo',(0,0,.008),E3((0,0,-f*1.2)),(.92*s,.92*s,1));s=env(f,60,74,116,117);put('fx_coluna',(0,0,0),E3((0,0,-f*2)),(s,s,.8*env(f,66,82,100,115)))
        if 68<=f<=116:
            for i in range(NF):q=((f-68)*.026*(1+.3*sp1[i])+i/NF)%1;put(f'fx_faisca{i:02d}',A([np.cos(az[i])*.6*sp1[i],np.sin(az[i])*.6*sp1[i],q*1.05]),I,vida(q)*env(f,68,76,106,116))
    if f in(0,CL[clip][1]):
        for b in r:
            if b!='fx_shield':r[b]=(r[b][0],r[b][1],(1e-4,)*3)
    return r
def _boca(clip,f):Q,X=quadro(clip,f);g=lambda b,p:X[b]+Q[b].apply(p-H[b]);return (g('Head',U(-.036,-.300,.372))+g('Jaw',U(-.036,-.268,.372)))/2
print('tris fx',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith('FX_') for p in x.data.polygons),'corpo',len(o.data.polygons))
