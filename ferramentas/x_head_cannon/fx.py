# efeitos: carga na boca dos canhoes, clarao, onda, dois tiros de energia, faiscas e o escudo padrao
bpy.ops.import_scene.gltf(filepath=SH)
src=[k for k in bpy.data.objects if k.name.startswith('Shield_FX')][0];sv=[A(src.matrix_world@v.co) for v in src.data.vertices];sf=[(tuple(p.vertices),p.material_index) for p in src.data.polygons];smt=list(src.data.materials)
for m in smt:m.use_fake_user=True
for k in list(bpy.data.objects):
    if k not in(rg,o):bpy.data.objects.remove(k)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
bpy.ops.outliner.orphans_purge(do_recursive=True)
SHY=-.02
def img(nme,px):
    h,w=px.shape[:2];im=bpy.data.images.new(nme,w,h,alpha=True);im.pixels.foreach_set(px.astype(np.float32).ravel());im.pack();return im
def mat(nme,im=None,colr=(1,1,1),st=1.):
    m=bpy.data.materials.new(nme);m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=1;b.inputs['Emission Color'].default_value=(*colr,1);b.inputs['Emission Strength'].default_value=st;m.use_backface_culling=False
    if im:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;l=m.node_tree.links;l.new(t.outputs[0],b.inputs['Emission Color']);l.new(t.outputs[0],b.inputs['Base Color']);l.new(t.outputs[1],b.inputs['Alpha']);m.surface_render_method='BLENDED'
    return m
yy,xx=np.mgrid[0:128,0:128]/63.5-1;rr=np.hypot(xx,yy);fd=np.clip((1-rr)/.25,0,1)
def tex(nme,a):
    a=np.clip(a,0,1);p=np.ones((*a.shape,4));p[...,0]=.30+.70*a**2.4;p[...,1]=.22+.78*a**1.5;p[...,3]=a;return img(nme,p)
iG=tex('fx_brilho',(np.exp(-(rr/.22)**2)+.55*np.exp(-(rr/.5)**2))*fd)
iS=tex("fx_clarao",(np.exp(-(rr/.25)**2)+sum(np.exp(-abs(xx*np.sin(k)-yy*np.cos(k))/.035-abs(xx*np.cos(k)+yy*np.sin(k))/.45) for k in(0,np.pi/3,2*np.pi/3)))*fd)
iO=tex('fx_onda',(np.exp(-((rr-.78)/.07)**2)*.75+.35*np.exp(-((rr-.6)/.16)**2))*np.clip((1-rr)/.1,0,1))
v_,u_=np.mgrid[0:256,0:64];v_=v_/255.;u_=u_/31.5-1;wd=.12+.75*v_**1.5*np.clip((1-v_)/.10,0,1)**.5
iT=tex('fx_tiro',np.exp(-(u_/wd)**2*2.2)*v_**1.3*np.clip((1-v_)/.05,0,1)*np.clip((1-abs(u_))/.2,0,1))
MG,MSs,MO,MT=mat('fx_brilho',iG,st=1.15),mat('fx_clarao',iS,st=1.3),mat('fx_onda',iO,st=1.1),mat('fx_tiro',iT,st=1.2);MN=mat('fx_nucleo',None,(.8,.9,1),1.6);MF=mat('fx_faisca',None,(1,.8,.45),2.5)
UVQ=[(0,0),(1,0),(1,1),(0,1)]
def quads(r,pl):  # planos cruzados
    v=[];f=[];uv=[]
    for a,b in pl:
        k=len(v);v+=[-A(a)*r-A(b)*r,A(a)*r-A(b)*r,A(a)*r+A(b)*r,-A(a)*r+A(b)*r];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1)
def ball(rx,ry,k=8,m=6):
    v=[[0,-ry,0]]
    for j in range(1,m):
        for i in range(k):a=2*np.pi*i/k;b=np.pi*j/m;v.append([rx*np.sin(b)*np.cos(a),-ry*np.cos(b),rx*np.sin(b)*np.sin(a)])
    v.append([0,ry,0]);f=[(0,1+i,1+(i+1)%k) for i in range(k)]
    for j in range(m-2):f+=[(1+j*k+i,1+j*k+(i+1)%k,1+(j+1)*k+(i+1)%k,1+(j+1)*k+i) for i in range(k)]
    e=len(v)-1;f+=[(e,1+(m-2)*k+(i+1)%k,1+(m-2)*k+i) for i in range(k)];return v,f,None
bn=[]
def add(nme,g,m,hd=(0,0,.5)):v,f,uv=g;bn.append((nme,A(hd,float),[A(x,float) for x in v],f,uv,m))
HB=(0,-.05,.45)
for s in'LR':
    add('fx_carga.'+s,quads(.12,[(X_,Z_),(X_,Y_),(Y_,Z_)]),MG,HB);add('fx_nucleo.'+s,ball(.022,.022),MN,HB);add('fx_clarao.'+s,quads(.20,[(X_,Z_),(X_,Y_),(Y_,Z_)]),MSs,HB);add('fx_onda.'+s,quads(.16,[(X_,Z_)]),MO,HB)
    # tiro: cabeca em y=0, rastro para tras (y+)
    L=.62;w=.075;v=[];f=[];uv=[]
    for a in(X_,Z_,nz([1,0,1]),nz([1,0,-1])):
        k=len(v);a=A(a);v+=[-a*w+[0,L,0],a*w+[0,L,0],a*w+[0,-.05,0],-a*w+[0,-.05,0]];f.append((k,k+1,k+2,k+3));uv+=UVQ
    add('fx_tiro.'+s,(v,f,uv),MT,HB);add('fx_bala.'+s,ball(.014,.05),MN,HB)
for i in range(14):add(f'fx_faisca{i:02d}',([[.005,0,0],[-.005,0,0],[0,.005,0],[0,0,.03],[0,0,-.013]],[(0,2,3),(2,1,3),(1,0,3),(2,0,4),(1,2,4),(0,1,4)],None),MF,(0,0,.45))
add('fx_shield',([x+[0,SHY,0] for x in sv],[f for f,_ in sf],None),None,(0,-.4+SHY,.5))
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rg;rg.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for q in bn:
    b=rg.data.edit_bones.new(q[0]);b.head=q[1];b.tail=Vector(q[1])+Vector((0,0,.05));b.parent=rg.data.edit_bones['Root']
bpy.ops.object.mode_set(mode='OBJECT')
def mk(name,items):
    V=[];F=[];U=[];G=[]
    for nme,hd,v,f,uv,_ in items:
        k=len(V);V+=[tuple(x if nme=='fx_shield' else x+hd) for x in v];F+=[tuple(j+k for j in q) for q in f];G+=[nme]*len(v)
        if uv:U+=[uv[j] for q in f for j in q]
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    if U:
        l=me.uv_layers.new(name='UVMap')
        for i,q in enumerate(U):l.data[i].uv=q
    for i,g in enumerate(G):(ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)).add([i],1,'REPLACE')
    ob.parent=rg;ob.modifiers.new('Armature','ARMATURE').object=rg;return ob
for nm,pf,m in(('FX_Carga','fx_carga',MG),('FX_Nucleo','fx_nucleo',MN),('FX_Bala','fx_bala',MN),('FX_Clarao','fx_clarao',MSs),('FX_Onda','fx_onda',MO),('FX_Tiro','fx_tiro',MT),('FX_Faiscas','fx_faisca',MF)):mk(nm,[q for q in bn if q[0].startswith(pf)]).data.materials.append(m)
so=mk('Shield_FX',[bn[-1]]);[so.data.materials.append(m) for m in smt]
for p,(_,mi) in zip(so.data.polygons,sf):p.material_index=mi;p.use_smooth=False
H0={q[0]:q[1] for q in bn};FXN=list(H0)
shT=[0]+[i/24 for i in range(4,22)]+[1];shS=[.001,.001,.004,.036,.107,.21,.34,.485,.634,.778,.904,1.002,1.064,1.081,1.068,1.052,1.035,1.016,1,1]
rng=np.random.default_rng(7);dirs=rng.normal(size=(14,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,14)
def boca(f,s):
    Q,X=solve(ATK(f));c='Cannon.'+s;return X[c]+Q[c].apply(MZ[s]-H[c]),Q[c].apply(AX[s])
TV=.27   # avanco do tiro por quadro
def fx(clip,f):
    r={q:(H0[q] if q=='fx_shield' else A([0,-.05,.45]),I,(.001 if q=='fx_shield' else .0001,)*3) for q in FXN}
    if clip=='Defense':r['fx_shield']=(H0['fx_shield'],I,(np.interp(f/FPS,shT,shS),)*3)
    if clip=='Defense_Idle':r['fx_shield']=(H0['fx_shield'],I,(1+.02*np.sin(2*np.pi*f/60),)*3)
    if clip=='Attack':
        for s in'LR':
            b,d=boca(f,s);q=1 if s=='L' else -1
            if 24<=f<=FIRE:
                k=((f-23)/(FIRE-23))**.8;j=1+.13*np.sin(f*2.4+q);r['fx_carga.'+s]=(b+d*.015,E3((0,14*f*q,0)),(max(k*j,.02),)*3);r['fx_nucleo.'+s]=(b+d*.015,I,(k*j,)*3)
            if FIRE<f<=FIRE+5:
                k=[0,1.25,1.1,.7,.35,.12][f-FIRE];b0,d0=boca(FIRE,s);r['fx_clarao.'+s]=(b0*.6+b*.4+d0*.04,E3((0,25*q+9*(f-FIRE),0)),(k,)*3)
            if FIRE<f<=FIRE+9:
                t=(f-FIRE)/9;b0,d0=boca(FIRE,s);r['fx_onda.'+s]=(b0+d0*(.05+.12*t),I,((.35+1.5*t)*(1 if t<.55 else (1-t)/.45+.0001),)*3)
            if FIRE<f<=FIRE+11:
                b0,d0=boca(FIRE,s);d1=nz([d0[0]*.3,-1,min(d0[2],0)*.3]);t=f-FIRE;Lk=min(1,t*TV/.62);e=1 if t<9 else (12-t)/4;r['fx_tiro.'+s]=(b0+d1*TV*t,swing([0,-1,0],d1),(1.15*e,Lk,1.15*e));r['fx_bala.'+s]=(b0+d1*TV*t,swing([0,-1,0],d1),(e,)*3)
    # faiscas: golpe (Damage/Destroy), curto-circuito e batida no chao (Destroy)
    ev=[(1,(.03,-.13,.53),1.,(0,1.2))] if clip=='Damage' else [(1,(.03,-.13,.53),1.,(0,1.2)),(14,(.14,-.03,.62),.75,(0,1.2)),(26,(0,-.06,.02),.9,(.9,1.2)),(40,(-.13,-.05,.50),.6,(.3,1.2))] if clip=='Destroy' else []
    for f0,c,g,(up,gr) in ev:
        for i in range(14):
            q=(f-f0)/FPS;life=.26+.14*(i%4)/3
            if 0<=q<life:
                w=dirs[i].copy();w[2]=abs(w[2])*.8 if up else w[2];w=w*spd[i]*g;r[f'fx_faisca{i:02d}']=(A(c)+w*q*(1-q*.6)+A([0,0,-gr])*q*q,swing([0,0,1],w+A([0,0,-2*gr])*q),(1-q/life,)*3)
    return r
