# ataque: esfera de energia negra e violeta. Flute: flauta de osso (peca solida), ondas de som e dois dragoes de energia que saem dela e sobem em espiral. escudo padrao
esc=escudo(SH,SHY)
C0,C1=(.42,.06,.95),(1.,.90,1.);D0_,D1_=(.10,.30,1.),(.90,.97,1.)
IG=tex('fx_brilho',BRILHO,C0,C1);IS=tex('fx_clarao',CLARAO,C0,C1);IO=tex('fx_onda',ONDA,C0,C1);ID=tex('fx_alma',BRILHO,D0_,D1_)
u_=np.linspace(-1,1,32)[None];v_=np.linspace(0,1,128)[:,None]
IR_=tex('fx_rastro',(np.exp(-(u_/.28)**2)+.40*np.exp(-(u_/.6)**2))*np.clip((1-abs(u_))/.2,0,1)*np.clip(v_/.8,0,1)**1.5*np.clip((1-v_)/.05,0,1),C0,C1)
MG,MC,MO,MR,MD=mat('fx_brilho',IG,st=1.2),mat('fx_clarao',IS,st=1.4),mat('fx_onda',IO,st=1.15),mat('fx_rastro',IR_,st=1.3),mat('fx_alma',ID,st=.9)
MF=mat('fx_faisca',None,(.72,.25,1.),2.2);MN=mat('fx_nucleo',None,(.10,.0,.22),1.)
def solido(nme,cor,met,rug,em=None,st=1.6):
    m=bpy.data.materials.new(nme);m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=rug
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=st
    return m
MK=solido('fx_dragao',(.45,.72,1.),0,.45,(.03,.20,.85),1.15)   # brilha, mas a luz ainda desenha a forma
HB=(0,-.05,.45);P3=[(X_,Z_),(X_,Y_),(Y_,Z_)]
def bola(r,n=8,m=6):
    v=[[0,0,r]];f=[]
    for i in range(1,m):
        for j in range(n):a,b=pi*i/m,2*pi*j/n;v.append([r*np.sin(a)*np.cos(b),r*np.sin(a)*np.sin(b),r*np.cos(a)])
    v.append([0,0,-r]);z_=len(v)-1
    for j in range(n):f.append((0,1+j,1+(j+1)%n));f.append((z_,1+(m-2)*n+(j+1)%n,1+(m-2)*n+j))
    for i in range(m-2):
        for j in range(n):a=1+i*n+j;b=1+i*n+(j+1)%n;f.append((a,a+n,b+n,b))
    return v,f,None
def feixe(w,L):  # rastro atras da esfera (v=1 na frente)
    v=[];f=[];uv=[]
    for a in(X_,Z_,nz([1,0,1]),nz([1,0,-1])):
        k=len(v);a=A(a);v+=[-a*w+[0,L,0],a*w+[0,L,0],a*w,-a*w];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
def helice(r0,r1,L,vo,n,larg,fase):
    v=[];f=[];uv=[]
    for i in range(n+1):
        k=i/n;a=2*pi*vo*k+fase;r=r0+(r1-r0)*sin(pi*k);w=larg*sin(pi*min(max(k,.03),.97));c=A([np.cos(a),0,np.sin(a)]);y=L*(k-.5);v+=[c*(r-w*.3)+[0,y+w*.7,0],c*(r+w*.3)+[0,y-w*.7,0]];uv+=[(0,.25+.6*k),(1,.25+.6*k)]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,[uv[j] for j in range(len(v))]
def tubo(sec,n=10,cap=True):  # sec: [(y, raio x, raio z, centro z)]
    v=[];f=[]
    for y,rx,rz_,cz in sec:v+=[[rx*np.cos(2*pi*j/n),y,cz+rz_*np.sin(2*pi*j/n)] for j in range(n)]
    for i in range(len(sec)-1):
        for j in range(n):a=i*n+j;b=i*n+(j+1)%n;f.append((a,b,b+n,a+n))
    if cap:f.append(tuple(range(n))[::-1]);k=(len(sec)-1)*n;f.append(tuple(range(k,k+n)))
    return v,f
def cone(p,q,r,n=5,curva=(0,0,0),m=3):  # chifre/dente: de p a q, com barriga
    p,q=A(p,float),A(q,float);d=nz(q-p);e=nz(cruz3(d,[.31,.2,.93]));g=cruz3(d,e);v=[];f=[]
    for i in range(m):
        u=i/m;c=p+(q-p)*u+A(curva)*sin(pi*u);v+=[c+(e*np.cos(2*pi*j/n)+g*np.sin(2*pi*j/n))*r*(1-u) for j in range(n)]
    v.append(q);k=len(v)-1
    for i in range(m-1):
        for j in range(n):a=i*n+j;b=i*n+(j+1)%n;f.append((a,b,b+n,a+n))
    for j in range(n):f.append(((m-1)*n+j,(m-1)*n+(j+1)%n,k))
    return v,f
# ---- flauta: tubo de osso com aneis dourados e boca em cabeca de dragao (desenho proprio). bocal na origem, corre para -y, z = cima
FLP=[]   # (verts, faces, material 0 osso 1 ouro 2 escuro 3 olho)
def pc(g,m):FLP.append((*g,m))
pc(tubo([(-.000,.0040,.0032,0),(-.012,.0062,.0052,0),(-.026,.0088,.0088,0),(-.040,.0098,.0098,0),(-.208,.0108,.0108,0)],12),0)
for y,r_,l_ in((-.034,.0128,.006),(-.118,.0126,.005),(-.196,.0142,.008)):pc(tubo([(y,r_*.86,r_*.86,0),(y-l_*.3,r_,r_,0),(y-l_*.7,r_,r_,0),(y-l_,r_*.86,r_*.86,0)],12),1)
for y in(-.056,-.070,-.084,-.098,-.134,-.148,-.162,-.176):pc(tubo([(y+.0030,.0001,.0001,.0096),(y+.0028,.0030,.0022,.0092),(y-.0028,.0030,.0022,.0092),(y-.0030,.0001,.0001,.0096)],6,False),2)
pc(tubo([(-.200,.0125,.0120,0),(-.214,.0205,.0185,.003),(-.230,.0225,.0190,.006),(-.246,.0165,.0125,.008),(-.268,.0125,.0085,.006),(-.280,.0085,.0055,.003)],10),0)   # cranio e focinho
pc(tubo([(-.208,.0130,.0070,-.010),(-.226,.0150,.0055,-.0165),(-.248,.0105,.0040,-.0195),(-.266,.0060,.0030,-.0190)],8),0)                                           # mandibula aberta
pc(tubo([(-.224,.0135,.0060,-.0060),(-.246,.0105,.0050,-.0065),(-.262,.0060,.0035,-.0070)],8),2)                                                                        # goela
for s in(1,-1):
    pc(cone([.013*s,-.214,.016],[.034*s,-.172,.040],.0062,6,(0,-.004,.006),4),1);pc(cone([.019*s,-.220,.002],[.040*s,-.194,.004],.0045,5,(0,0,-.003)),1)
    for y,x_ in((-.274,.0065),(-.262,.0100),(-.250,.0125)):pc(cone([x_*s,y,.002],[x_*s*.95,y-.001,-.0085],.0022,4,(0,0,0),1),0)
    pc(tubo([(-.2325,.0001,.0001,.0165),(-.2345,.0034,.0026,.0160),(-.2385,.0034,.0026,.0155),(-.2405,.0001,.0001,.0150)],6,False),3);FLP[-1][0][:]=[[v[0]+.0150*s,v[1],v[2]] for v in FLP[-1][0]]
def flauta_malha():
    v=[];f=[];m=[]
    for a,b,c in FLP:k=len(v);v+=[A(q,float) for q in a];f+=[tuple(j+k for j in q) for q in b];m+=[c]*len(b)
    return (v,f,None),m
FG,FMI=flauta_malha()
FM=[solido('fl_osso',(.50,.41,.27),0,.42),solido('fl_ouro',(.72,.46,.10),.75,.32),solido('fl_escuro',(.02,.015,.03),0,.8),solido('fl_olho',(.1,.3,1.),0,.3,(.25,.55,1.))]
add('fx_flauta',FG,None,HB)
# ---- ataque
add('fx_orbe',quads(.17,P3),MG,HB);add('fx_nucleo',bola(.036),MN,HB);add('fx_clarao',quads(.26,P3),MC,HB);add('fx_rastro',feixe(.085,.9),MR,HB)
for i in range(2):add(f'fx_giro{i}',helice(.030,.080,.10,1.3,18,.030,pi*i),MR,HB)
for i in range(3):add(f'fx_onda{i}',quads(.24,[(X_,Z_)]),MO,HB)
for i in range(14):add(f'fx_faisca{i:02d}',FAI,MF,HB)
# ---- dragoes de energia: cabeca solida + NS gomos de corpo + brilho em cada gomo
NS=9;ND=2
def dcab():
    v=[];f=[]
    for a,b in(tubo([(.030,.012,.012,0),(.012,.021,.019,.003),(-.010,.022,.018,.005),(-.030,.015,.011,.005),(-.056,.011,.007,.003),(-.066,.006,.004,.001)],8),tubo([(.014,.013,.006,-.012),(-.012,.013,.005,-.020),(-.050,.006,.003,-.026)],6),
        cone([.012,.010,.016],[.028,.062,.040],.007,5,(0,0,.008)),cone([-.012,.010,.016],[-.028,.062,.040],.007,5,(0,0,.008)),cone([.020,.012,0],[.046,.046,.004],.005,4),cone([-.020,.012,0],[-.046,.046,.004],.005,4)):k=len(v);v+=[A(q,float) for q in a];f+=[tuple(j+k for j in q) for q in b]
    return v,f,None
def gomo(k):  # afina para a cauda, com espinho em cima
    r=.0175*(1-.80*k/(NS-1))*(1 if k else .95);r2=.0175*(1-.80*min(k+1,NS)/(NS-1));L_=.052;v,f=tubo([(-L_*.55,r*.80,r*.80,0),(-L_*.1,r*1.08,r*1.08,0),(L_*.55,max(r2,.002)*.8,max(r2,.002)*.8,0)],7);w,g=cone([0,-.006,r*.8],[0,.022,r*.8+r*1.25],r*.45,4,(0,0,0),1);n0=len(v)
    return list(map(A,v))+list(w),f+[tuple(j+n0 for j in q) for q in g],None
for d in range(ND):
    add(f'fx_dcab{d}',dcab(),MK,HB)
    for k in range(NS):add(f'fx_dcorpo{d}{k}',gomo(k),MK,HB)
    for k in range(4):add(f'fx_alma{d}{k}',quads(.075 if k else .11,P3),MD,HB)
H0=monta_fx((('FX_Flauta','fx_flauta',FM[0]),('FX_Orbe','fx_orbe',MG),('FX_Nucleo','fx_nucleo',MN),('FX_Clarao','fx_clarao',MC),('FX_Rastro','fx_rastro',MR),('FX_Giro','fx_giro',MR),('FX_Onda','fx_onda',MO),('FX_Faisca','fx_faisca',MF),('FX_Dragao','fx_d',MK),('FX_Alma','fx_alma',MD)),esc,SHY)
_ob=bpy.data.objects['FX_Flauta'];[_ob.data.materials.append(m) for m in FM[1:]]
for p_,mi in zip(_ob.data.polygons,FMI):p_.material_index=mi;p_.use_smooth=p_.index<len(FLP[0][1])   # so o tubo e liso; a cabeca fica facetada como osso talhado
rng=np.random.default_rng(5);dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,14)
def frente(d,cima=(0,0,1)):  # rotacao que leva -y para d e z para cima
    d=nz(d);c=A(cima,float);c=nz(c-d*(c@d));return R.from_matrix(np.stack([cruz3(-d,c),-d,c],1))
def garra(Q,X):return X['Hand.R']+Q['Hand.R'].apply(MAO['R'][1]+A([.012,-.030,-.018])-H['Hand.R'])
def caminho(d,s,p0):
    """trajeto do dragao d: s = distancia andada; sai da boca da flauta e sobe em espiral em volta do monstro, um para cada lado"""
    q=1 if d==0 else -1;u=max(s,0.);k=min(u/.55,1);k=k*k*(3-2*k);th=-pi/2+q*(u*2.35);r=.40+.05*np.sin(u*3);c=A([r*np.cos(th),r*np.sin(th)*.92,.50+.30*u+.05*np.sin(u*5+d)]);l=p0+A([q*.10*u,-.75*u,.10*u]);return l*(1-k)+c*k
VD=.036;TD=(46,52)
def fx(clip,f,Q,X):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.45]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in H0};fx_escudo(r,H0,clip,f)
    def solta(f0,c,gf,gr,cor=1.):
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:w=dirs[i]*spd[i]*gf;r[f'fx_faisca{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(cor*(1-q/life),)*3)
    if clip in('Damage','Destroy'):solta(1,(.0,-.13,.70),1.,1.2)
    if clip=='Attack':
        c=garra(Q,X)
        if 9<=f<FIRE:
            k=min(1,(f-8)/16);pu=1+.10*sin(f*2.3);r['fx_orbe']=(c,R.from_rotvec([0,f*.35,0]),((.22+.70*k)*pu,)*3);r['fx_nucleo']=(c,I,(.25+.75*k,)*3)
            for i in range(2):r[f'fx_giro{i}']=(c,R.from_rotvec([.5,0,.9*i])*R.from_rotvec([0,f*(.55 if i else -.45),0]),((.35+.65*k)*pu,)*3)
        if FIRE<=f<=FIRE+13:
            t=f-FIRE;c0=FQ0;d0=nz(A([0,-2.3,.45])-c0);DI=np.linalg.norm(A([0,-2.3,.45])-c0);TI=11;p=c0+d0*DI*min(1,(t+.6)/TI);qf=frente(d0)
            if t<TI:
                r['fx_orbe']=(p,qf*R.from_rotvec([0,f*.5,0]),(1.25+.05*t,)*3);r['fx_nucleo']=(p,I,(1.25,)*3);r['fx_rastro']=(p,qf,(1.15,min(1.,(t+.6)*DI/TI/.9),1.15))
                for i in range(2):r[f'fx_giro{i}']=(p,qf*R.from_rotvec([0,f*.8+pi*i,0]),(1.15,2.2,1.15))
        if FIRE<=f<=FIRE+5:r['fx_clarao']=(FQ0,R.from_rotvec([0,.35*(f-FIRE),0]),((1.15,1.25,.95,.6,.3,.12)[f-FIRE],)*3)
        ti=f-FIRE-11
        if 0<=ti<=9:r['fx_clarao']=(A([0,-2.3,.45]),R.from_rotvec([0,.3*ti,0]),((1.7,2.2,1.9,1.5,1.15,.8,.55,.35,.18,.08)[ti],)*3)
        for i in range(3):
            u=(ti-i*2.)/11
            if 0<=u<1:r[f'fx_onda{i}']=(A([0,-2.3+.08*i,.45]) if i<2 else A([0,-2.3,.012]),I if i<2 else R.from_rotvec([pi/2,0,0]),((.5+(2.0 if i<2 else 2.8)*u**.7)*(1 if u<.5 else (1-u)/.5+.0001),)*3)
        if ti>=0:solta(FIRE+11,(0,-2.28,.45),1.7,1.6,1.7)
    if clip=='Flute':
        P=CL['Flute'][0](f);p0,d0=flauta(Q,X,P);up=nz(Q['Head'].apply([0,0,1.]))*float(P['fl'][0])+A([0,0,1.])*(1-float(P['fl'][0]));qf=frente(d0,up);boca=p0+d0*.272;meio=p0+d0*.14
        e=np.interp(f,[11,13,16,18,133,136,139],[0,.35,1.10,1,1,1.06,0])
        if e>0:r['fx_flauta']=(p0+d0*.14*(1-e),qf,(e,)*3)
        for a,b in((9,10),(131,10)):   # clarao onde a flauta surge e some
            u=(f-a)/b
            if 0<u<1:r['fx_clarao']=(meio,R.from_rotvec([0,2*u,0]),(.75*sin(pi*u),)*3);r['fx_orbe']=(meio,I,(1.1*sin(pi*u),)*3)
        solta(134,meio,.45,.2,.8)
        # ondas de som saindo da boca da flauta
        for i in range(3):
            for f0 in list(range(42+i*8,84,24))+[100+i*5]:
                g=f0>=100;u=(f-f0)/(18 if g else 16)
                if 0<=u<1:r[f'fx_onda{i}']=(boca+d0*(.02+(.55 if g else .30)*u),qf,((.10+(1.9 if g else .85)*u)*min(1,(1-u)/.45)+.0001,)*3)
        k=np.interp(f,[40,44,86,90,99,102,116,122],[0,1,1,0,0,1.9,1.3,0])
        if k>0:r['fx_orbe']=(boca,I,(.42*k*(1+.15*sin(f*1.1)),)*3)
        if 100<=f<=106:r['fx_clarao']=(boca,qf*R.from_rotvec([0,.3*(f-100),0]),((.5,1.1,1.3,1.0,.6,.3,.1)[f-100],)*3)
        for d in range(ND):
            t=f-TD[d]
            if t<0:continue
            s=VD*t;fim=np.interp(f,[126,140],[1,0]);cab=caminho(d,s,FB[min(f,TD[d]+14)-1]) if 0 else None
            fo=lambda x:caminho(d,x,FBOCA[d]);dr=lambda x:fo(x+.012)-fo(x-.012)
            nas=lambda x:np.clip(x/.09,0,1)
            if fim>0:
                z=1.25*fim;r[f'fx_dcab{d}']=(fo(s),frente(dr(s)),(z*nas(s)+.0001,)*3)
                for k in range(NS):
                    x=s-.050*z-.050*1.25*k
                    if x>0:r[f'fx_dcorpo{d}{k}']=(fo(x),frente(dr(x)),(z*nas(x),1.25*nas(x)*max(fim,.05),z*nas(x)))
                for k in range(4):
                    x=s-.13*k
                    if x>0:r[f'fx_alma{d}{k}']=(fo(x),I,((1.25-.18*k)*fim*nas(x)*(1+.1*sin(f*.9+k)),)*3)
    return r
FQ0=garra(*solve(ATK(FIRE))[:2]);FBOCA=[]
for t_ in TD:qz=solve(FLT(t_),t_,NF);pz,dz=flauta(qz[0],qz[1],FLT(t_));FBOCA.append(pz+dz*.272)
