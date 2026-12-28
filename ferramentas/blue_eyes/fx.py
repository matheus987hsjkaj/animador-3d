# efeitos proprios: circulo no chao, coluna de luz, ondas, esferas, feixes, raios, faiscas e o escudo padrao
bpy.ops.import_scene.gltf(filepath='/home/user/animador-3d/blade_knight/1_Normal_Blade_Knight.glb')
src=[k for k in bpy.data.objects if k.name.startswith('Shield_FX')][0];sv=[A(src.matrix_world@v.co) for v in src.data.vertices];sf=[(tuple(p.vertices),p.material_index) for p in src.data.polygons];smt=list(src.data.materials)
for m in smt:m.use_fake_user=True
for k in list(bpy.data.objects):
    if k not in(rg,o,to):bpy.data.objects.remove(k)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
bpy.ops.outliner.orphans_purge(do_recursive=True)
SHY=-.34   # escudo mais a frente por causa dos focinhos
def img(nme,px):
    h,w=px.shape[:2];im=bpy.data.images.new(nme,w,h,alpha=True);im.pixels.foreach_set(px.astype(np.float32).ravel());im.pack();return im
def mat(nme,im=None,colr=(1,1,1),st=1.):
    m=bpy.data.materials.new(nme);m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=1;b.inputs['Emission Color'].default_value=(*colr,1);b.inputs['Emission Strength'].default_value=st;m.use_backface_culling=False
    if im:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;l=m.node_tree.links;l.new(t.outputs[0],b.inputs['Emission Color']);l.new(t.outputs[1],b.inputs['Alpha']);m.surface_render_method='BLENDED'
    return m
# circulo: aneis, tracos e tres petalas
n_=512;yy,xx=np.mgrid[0:n_,0:n_];xx=(xx+.5)/n_*2-1;yy=(yy+.5)/n_*2-1;r_=np.hypot(xx,yy);th_=np.arctan2(yy,xx);ln=lambda d,w:np.exp(-(d/w)**2)
al=ln(r_-.93,.012)+ln(r_-.86,.006)+ln(r_-.55,.01)+ln(r_-.24,.008)+.35*np.clip(1-abs(r_-.93)/.07,0,1)
al+=((r_>.80)&(r_<.85)&(np.cos(th_*36)>.55))*.8+((r_>.58)&(r_<.61)&(np.cos(th_*60)>.2))*.6
for k in range(4):  # estrela de quatro pontas: dois quadrados e raios
    c,q=np.cos(k*pi/4),np.sin(k*pi/4);al+=ln(xx*q-yy*c,.007)*(r_<.86)*(r_>.24)*.8
for k in(0,pi/4):
    u_=np.maximum(abs(xx*np.cos(k)+yy*np.sin(k)),abs(-xx*np.sin(k)+yy*np.cos(k)));al+=ln(u_-.605,.009)*(r_<.87)
al=np.clip(al+.16*np.clip(1-r_,0,1),0,1);px=np.ones((n_,n_,4));px[...,0]=.35+.55*al;px[...,1]=.72+.26*al;px[...,3]=al*(r_<1);iC=img('fx_circulo',px)
def vert(f,cor,w=8,h=128):
    u=np.linspace(0,1,h);p=np.ones((h,w,4));p[...,:3]=cor(u)[:,None];p[...,3]=f(u)[:,None];return p
mix=lambda a,b:(lambda u:A(a)+(A(b)-A(a))*u[:,None])
iK=img('fx_coluna',vert(lambda u:.62*(1-u)**1.5,mix((.85,.97,1),(.25,.55,1))))
iO=img('fx_onda',vert(lambda u:np.sin(pi*u**2.2)**1.4*.95,mix((.35,.6,1),(.95,1,1))))
rg2=np.random.default_rng(5)
def feixe_tex(w,h,sig,cores,fil,seed):
    r=np.random.default_rng(seed);u=np.linspace(-1,1,w)[None,:];v=np.linspace(0,1,h)[:,None];I_=np.exp(-(u/sig)**2)
    for _ in range(fil):  # filamentos ondulados
        c=r.uniform(-.45,.45)+.10*np.sin(2*pi*(v*r.integers(1,4)+r.random()))+.04*np.sin(2*pi*(v*r.integers(5,9)+r.random()));am=(.5+.5*np.sin(2*pi*(v*r.integers(1,5)+r.random())))**1.5;I_=I_+.55*am*np.exp(-((u-c)/.035)**2)*np.exp(-(u/.62)**2)
    I_=np.clip(I_*np.clip((1-abs(u))/.25,0,1),0,1);k=np.clip(I_,0,1)[...,None];c0,c1,c2=[A(x) for x in cores];C=np.where(k<.5,c0+(c1-c0)*k*2,c1+(c2-c1)*(k*2-1));P=np.ones((h,w,4));P[...,:3]=C;P[...,3]=I_;return P
pB=feixe_tex(128,256,.30,((.05,.16,.85),(.15,.55,1),(.8,.97,1)),9,3);pB[...,3]*=.62;iB=img('fx_rajada',pB)
pN=feixe_tex(64,64,.36,((.25,.65,1),(.75,.95,1),(1,1,1)),0,1);iN=img('fx_nucleo',pN)
yy2,xx2=np.mgrid[0:128,0:128]/63.5-1;rr2=np.hypot(xx2,yy2);g_=np.exp(-(rr2/.20)**2)+.45*np.exp(-(rr2/.45)**2);g_=np.clip(g_*np.clip((1-rr2)/.3,0,1),0,1);pG=np.ones((128,128,4));pG[...,0]=.12+.88*g_**1.3;pG[...,1]=.45+.55*g_;pG[...,3]=g_*.8;iG=img('fx_brilho',pG)
s_=np.exp(-abs(yy2)/.018-abs(xx2)/.33)+np.exp(-abs(xx2)/.018-abs(yy2)/.33)+.45*np.exp(-(abs(xx2-yy2)/.03)-(abs(xx2+yy2)/.3))+.45*np.exp(-(abs(xx2+yy2)/.03)-(abs(xx2-yy2)/.3));s_=np.clip(s_*np.clip((1-rr2)/.3,0,1),0,1);pS=np.ones((128,128,4));pS[...,0]=.35+.65*s_;pS[...,1]=.7+.3*s_;pS[...,3]=s_;iS=img('fx_estrela',pS)
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
def veu_tex(h,w,seed,torc,pot,forca):  # fumaca de energia: fiapos esticados, torcidos e continuos na volta
    r=np.random.default_rng(seed);t=0
    for sg,am in(((26,5),1.),((14,2.2),.7),((6,1.1),.35)):
        q=gf(r.normal(size=(h,w)),sg,mode='wrap');t=t+am*q/q.std()
    vv,uu=np.mgrid[0:h,0:w].astype(float);warp=9*np.sin(2*pi*vv/h*2)+5*np.sin(2*pi*vv/h*5+1);t=mc(t,[vv,uu+torc*vv/h*w+warp],order=1,mode='grid-wrap')
    t=(t-t.min())/(t.max()-t.min());al=np.clip((t-.42)/.5,0,1)**pot*forca;z=np.linspace(0,1,h)[:,None];al=al*np.clip(z/.10,0,1)*np.clip((1-z)/.22,0,1);P=np.ones((h,w,4));P[...,0]=.22+.6*al;P[...,1]=.62+.36*al;P[...,3]=al;return P
iV=img('fx_veu',veu_tex(256,128,4,1.0,1.25,.62));iA=img('fx_anel',veu_tex(64,256,9,.35,1.0,.95));MV,MA=mat('fx_veu',iV,st=1.35),mat('fx_anel',iA,st=1.6)
MB,MU,MG,MS=mat('fx_rajada',iB,st=1.7),mat('fx_nucleo',iN,st=2.),mat('fx_brilho',iG,st=1.6),mat('fx_estrela',iS,st=2.)
MC,MK,MO_=mat('fx_circulo',iC,st=1.6),mat('fx_coluna',iK,st=1.3),mat('fx_onda',iO,st=1.6);MF=mat('fx_faisca',None,(.6,.86,1),2.4)
bn=[]
def add(nme,v,f,uv,m,hd=(0,0,.5),ax=(0,0,1)):bn.append((nme,A(hd,float),[A(x,float) for x in v],f,uv,m,A(ax,float)))
def tube(k,r0,r1,z0=0.,z1=1.,rows=1,prof=None):
    v=[];f=[];uv=[]
    for j in range(rows+1):
        t=j/rows;rr=prof(t) if prof else r0+(r1-r0)*t
        for i in range(k+1):a=2*pi*i/k;v.append([np.cos(a)*rr,np.sin(a)*rr,z0+(z1-z0)*t]);uv.append((i/k,.004+.992*t))
    for j in range(rows):
        for i in range(k):b=j*(k+1)+i;f.append((b,b+1,b+k+2,b+k+1))
    return v,f,uv
def ico(r,sub=1):
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=r);b.verts.ensure_lookup_table();v=[list(x.co) for x in b.verts];f=[tuple(q.index for q in p.verts) for p in b.faces];b.free();return v,f
def ring(k,a,b_):
    v=[];f=[];uv=[]
    for i in range(k+1):
        t=2*pi*i/k
        for r,w in((a,.004),(b_,.996)):v.append([np.cos(t)*r,np.sin(t)*r,0]);uv.append((i/k,w))
    for i in range(k):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
add('fx_circulo',[[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],MC)
add('fx_coluna1',*tube(28,.80,.86),MK);
for i in range(2):add(f'fx_onda{i}',*ring(36,.72,1.),MO_)
KS=['']
def planos(n,off=0.,rows=12,p0=.13,zf=.30):  # feixe: planos cruzados com largura que abre a partir da boca
    v=[];f=[];uv=[]
    for a in range(n):
        c,q=np.cos(pi*a/n+off),np.sin(pi*a/n+off);b0=len(v)
        for j in range(rows+1):
            z=(j/rows)**1.6;w=p0+(1-p0)*np.sin(min(z/zf,1)*pi/2)
            v+=[[-c*w,-q*w,z],[c*w,q*w,z]];uv+=[(.004,z*.99+.005),(.996,z*.99+.005)]
        for j in range(rows):f.append((b0+2*j,b0+2*j+1,b0+2*j+3,b0+2*j+2))
    return v,f,uv
def helice(voltas,seg,ph,larg):
    v=[];f=[];uv=[]
    for i in range(seg+1):
        z=i/seg;an=2*pi*voltas*z**.9+ph;rr=.10+.90*np.sin(min(z/.28,1)*pi/2)*(1-.72*max(0,(z-.28)/.72)**1.4);lw=larg*(.25+.75*np.sin(pi*z)**.6)
        for w_,q in((-lw,.004),(lw,.996)):v.append([np.cos(an)*rr,np.sin(an)*rr,min(max(z+w_,0),1)]);uv.append((q,.5))
    for i in range(seg):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return v,f,uv
def cruz(ns):
    v=[];f=[];uv=[]
    for n in ns:
        n=nz(n);e1=nz(np.cross(n,[.31,.2,.93]));e2=np.cross(n,e1);b0=len(v);v+=[-e1-e2,e1-e2,e1+e2,-e1+e2];uv+=[(.002,.002),(.998,.002),(.998,.998),(.002,.998)];f.append((b0,b0+1,b0+2,b0+3))
    return v,f,uv
ND=[[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,-1,0]];NS_=[[1,0,0],[0,1,0],[0,0,1]]
for k in KS:
    add('fx_feixe'+k,*planos(4),MB)
    add('fx_veu'+k,*tube(20,0,0,rows=12,prof=lambda t:.10+.90*np.sin(min(t/.30,1)*pi/2)*(1-.80*max(0,(t-.30)/.70)**1.2)),MV)
    add('fx_helice'+k,*helice(3.5,64,0,.011),MU)
    add('fx_nucleo'+k,*planos(4,.39),MU)
    for i in range(2):add(f'fx_pulso{k}{i}',*tube(20,0,0,-.5,.5,5,lambda t:.55+.45*np.sin(pi*t)),MA)
    for i in range(2):add(f'fx_carga{k}{i}',*ring(24,.80,1.),MO_)
    add('fx_brilho'+k,*cruz(ND),MG);add('fx_estrela'+k,*cruz(NS_),MS)
add('fx_impacto',*cruz(ND),MG);add('fx_impactoestrela',*cruz(NS_),MS)
rng=np.random.default_rng(11);NR,NF=0,16
for i in range(NR):
    z=np.linspace(0,1,9);x=np.cumsum(rng.normal(0,.055,9));x-=np.linspace(x[0],x[-1],9);y=rng.normal(0,.03,9);w=.009*(1-.8*z);v=[];f=[]
    for j in range(9):v+= [[x[j]-w[j],y[j],z[j]],[x[j]+w[j],y[j],z[j]],[x[j],y[j]+w[j],z[j]]]
    for j in range(8):
        for a,b in((0,1),(1,2),(2,0)):f.append((3*j+a,3*j+b,3*j+3+b,3*j+3+a))
    add(f'fx_raio{i}',v,f,None,MF)
for i in range(NF):add(f'fx_faisca{i:02d}',[[.008,0,0],[-.005,.007,0],[-.005,-.007,0],[0,0,.05],[0,0,-.02]],[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)],None,MF)
shp=A([0,-.4+SHY,.5]);add('fx_shield',[v-A([0,-.4,.5]) for v in sv],[q for q,_ in sf],None,None,shp)
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rg;rg.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for nme,hd,_,_,_,_,ax in bn:b=rg.data.edit_bones.new(nme);b.head=hd;b.tail=Vector(hd+ax*.05);b.parent=rg.data.edit_bones['Root']
bpy.ops.object.mode_set(mode='OBJECT')
def mk(name,items,ms):
    V=[];F=[];U=[];G=[];MI=[]
    for nme,hd,vs,fs,uv,m,_ in items:
        k=len(V);V+=[tuple(x+hd) for x in vs];F+=[tuple(j+k for j in f) for f in fs];G+=[nme]*len(vs);U+=[(uv[j] if uv else (0,0)) for f in fs for j in f];MI+=[ms.index(m) if m in ms else 0]*len(fs)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    if any(q[4] for q in items):me.uv_layers.new(name='UVMap').data.foreach_set('uv',A(U,float).ravel())
    for m in ms:me.materials.append(m)
    me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[name!='Shield_FX']*len(F))
    for g in dict.fromkeys(G):ob.vertex_groups.new(name=g).add([i for i,x in enumerate(G) if x==g],1,'REPLACE')
    ob.parent=rg;ob.modifiers.new('Armature','ARMATURE').object=rg;return ob
mk('FX_Luz',[q for q in bn if q[5] in(MC,MK,MO_,MB,MU,MG,MS,MV,MA)],[MC,MK,MO_,MV,MA,MB,MU,MG,MS]);mk('FX_Nucleo',[q for q in bn if q[5] in(MF,)],[MF])
so=mk('Shield_FX',[bn[-1]],smt)
for p,(_,mi) in zip(so.data.polygons,sf):p.material_index=mi
for x in(o,to):print(x.name,len(x.data.polygons))
print('fx tris',sum(len(p.vertices)-2 for x in bpy.data.objects if x.name.startswith(('FX_','Shield')) for p in x.data.polygons))
FXN=[q[0] for q in bn];H0={q[0]:q[1] for q in bn}
shT=[0,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,24];shS=[.001,.001,.004,.036,.107,.21,.34,.485,.634,.778,.904,1.002,1.064,1.081,1.068,1.052,1.035,1.016,1,1]
az=rng.uniform(0,2*pi,NF);sp_=rng.uniform(.5,1.2,NF);up_=rng.uniform(.7,1.7,NF);
k0='';UP=[0,0,1.];env=lambda f,a,b,c,d:float(np.interp(f,[a,b,c,d],[0,1,1,0]));CEN=A([0,0,0])
def fx(clip,f,N,Q,X):
    r={q:(H0[q],I,(.001 if q=='fx_shield' else .0001,)*3) for q in FXN};e=1e-4
    def put(n,p,q=I,s=1.):
        s=(s,)*3 if np.isscalar(s) else s;r[n]=(A(p,float),q,tuple(max(float(v),e) for v in s))
    def onda(n,t0,d,R1,p=CEN,q=I,z=.015):
        k=(f-t0)/d
        if 0<=k<=1:g=1-(1-k)**2.4;put(n,A(p)+A([0,0,z]),q,(R1*g*(1),R1*g,1) if k<.93 else (R1*g,R1*g,1))
    def faiscas(t0,p,vel=1.,ids=range(NF),life=20):
        for i in ids:
            q=(f-t0-(i%5))/30;L=(life+(i%4)*4)/30
            if 0<=q<L:
                v=A([np.cos(az[i])*sp_[i],np.sin(az[i])*sp_[i],up_[i]])*vel;g=A([0,0,-2.6]);put(f'fx_faisca{i:02d}',A(p)+v*q+g*q*q/2,swing(UP,v+g*q),(1-q/L)*1.2)
    def raios(a,b,cx,rad,h0,h1):
        if a<=f<=b:
            for i in range(NR):
                j=(f+i*2)//4;ph=(f+i*2)%4
                if (i+j)%3!=0 or ph==3:continue
                an,rr=aR[i,j%8],rR[i,j%8]*rad;p=A(cx)+A([np.cos(an)*rr,np.sin(an)*rr,h0]);put(f'fx_raio{i}',p,swing(UP,[np.cos(an)*.35,np.sin(an)*.35,1])*R.from_rotvec([0,0,an*3]),(1.2-.25*ph,1.2-.25*ph,(h1-h0)*(.7+.3*((i*j)%3)/2)))
    if clip=='Defense':put('fx_shield',shp,I,np.interp(f,shT,shS))
    if clip=='Defense_Idle':put('fx_shield',shp,I,1+.02*np.sin(2*pi*f/N))
    if clip=='Summon':
        s=env(f,0,12,100,118);put('fx_circulo',CEN+A([0,0,.008]),E3((0,0,f*1.1)),(.92*s,.92*s,1))
        s=env(f,8,24,72,86);pu=1+.05*np.sin(f*.7);s=env(f,8,24,86,87);put('fx_coluna1',CEN,E3((0,0,f*2)),(s*pu,s*pu,1.7*env(f,8,30,70,85)))
        onda('fx_onda0',84,20,1.6);onda('fx_onda1',62,14,.95);faiscas(83,CEN+A([0,0,.35]),1.3,life=20)
        if 18<=f<78:
            for i in range(NF):
                q=((f*.022*(1+.4*sp_[i])+i/NF)%1);put(f'fx_faisca{i:02d}',CEN+A([np.cos(az[i]+q*2)*.68,np.sin(az[i]+q*2)*.68,q*1.2]),I,np.sin(pi*q)*.9*env(f,18,26,70,78))
    if clip=='Attack':  # Burst Stream: esfera branca na boca e um unico feixe
        FIRE=46;END=74;op=OPN[k0];g0_=boca(k0,Q,X,op,.55);mb=boca(k0,Q,X,op,1.0);dr=TGT-g0_;L=np.linalg.norm(dr);dn=dr/L;st=16;tip=None
        c=env(f,st,FIRE-2,END-4,END+5);fl=1+.12*np.sin(f*2.3)+.07*np.sin(f*5.1);kick=1+.8*max(0,1-abs(f-FIRE-1)/3)
        put('fx_brilho',mb,E3((f*9,f*7,0)),(.150 if f<FIRE else .165)*c**.8*fl*kick);put('fx_estrela',mb,swing(UP,dn)*E3((0,0,f*6)),(.13+.10*(f>=FIRE))*c**2*fl*kick)
        for i in range(2):
            q=((f-st)/11+i/2)%1
            if st<=f<FIRE:put(f'fx_carga{i}',mb+dn*.02,swing(UP,dn)*E3((28*(1-2*i),18*(2*i-1),f*14)),.21*(1-q)**1.2*np.sin(pi*min(q*1.6+.15,1))**.5*env(f,st,st+6,FIRE-3,FIRE))
        if FIRE<=f<=END+6:
            hd_=np.clip((f-FIRE+1)/7,0,1);tl_=np.clip((f-END)/6,0,1)**1.5;a_=g0_+dr*tl_;ln_=L*max(hd_-tl_,1e-3);w=(1-.75*tl_)*(1+.35*max(0,1-abs(f-FIRE-3)/5));q_=swing(UP,dn)
            put('fx_feixe',a_,q_*E3((0,0,f*31)),(.112*w*fl,.112*w*fl,ln_));put('fx_nucleo',a_,q_*E3((0,0,-f*19)),(.050*w*(2-fl),.050*w*(2-fl),ln_))
            put('fx_veu',a_,q_*E3((0,0,f*13)),(.195*w,.195*w,ln_));put('fx_helice',a_,q_*E3((0,0,-f*24)),(.175*w,.175*w,ln_))
            for i in range(2):
                q=((f-FIRE)/14+i/2)%1
                if tl_+.10<q<hd_:z2=np.sin(pi*np.clip((q-.05)/.95,0,1))**.5;put(f'fx_pulso{i}',g0_+dr*q,q_*E3((10,6,f*17)),(.20*w*z2,.20*w*z2,.20*z2))
            if hd_<1:tip=g0_+dr*hd_
        if 14<=f<FIRE:
            for i in range(NF):
                q=((f-14)/15+i/NF)%1;d=A([np.cos(az[i]),-abs(np.sin(az[i]))*.8,up_[i]-1.1]);put(f'fx_faisca{i:02d}',mb+d*.42*(1-q)**1.3,swing(UP,-d),np.sin(pi*q)*.65*env(f,14,20,FIRE-4,FIRE))
        c=env(f,FIRE+4,FIRE+8,END+2,END+11);kk=1+.9*max(0,1-abs(f-FIRE-7)/4);z_=1+.13*np.sin(f*1.9);fly=tip is not None and f<FIRE+8;pc=tip if fly else TGT
        put('fx_impacto',pc,E3((f*4,f*3,0)),(.20 if fly else .36*c*kk)*z_);put('fx_impactoestrela',pc,E3((f*3,0,f*5)),(.32 if fly else .46*c*kk)*z_)
        qf=E3((90,0,0));onda('fx_onda0',FIRE+5,14,.42,TGT,qf,0);onda('fx_onda1',FIRE+6,24,.9,TGT*A([1,1,0]),I,.012)
        if FIRE+7<=f<=END+4:
            for i in range(NF):
                q=((f-FIRE-7)/13+i/NF)%1;d=A([np.cos(az[i]),.35+.5*sp_[i],np.sin(az[i])]);p=TGT+d*(.08+.55*sp_[i]*q)+A([0,0,-.18*q*q]);put(f'fx_faisca{i:02d}',p,swing(UP,d)*E3((f*20*sp_[i],0,f*31)),1-q)
    if clip=='Damage':faiscas(1,A([.0,-.22,.52]),.9,range(9),10)
    if clip=='Destroy':
        faiscas(1,A([.0,-.22,.52]),1.,range(9),12);onda('fx_onda0',50,18,1.05)
        s=env(f,56,70,98,111);put('fx_circulo',CEN+A([0,0,.008]),E3((0,0,-f*1.2)),(.9*s,.9*s,1));s=env(f,56,70,110,111);put('fx_coluna1',CEN,E3((0,0,-f*2)),(s,s,.7*env(f,62,78,94,109)))
        if 64<=f<=111:
            for i in range(NF):
                q=((f-64)*.026*(1+.3*sp_[i])+i/NF)%1;put(f'fx_faisca{i:02d}',CEN+A([np.cos(az[i])*.6*sp_[i],np.sin(az[i])*.6*sp_[i],q*1.0]),I,np.sin(pi*q)*env(f,64,72,101,111))
    return r
