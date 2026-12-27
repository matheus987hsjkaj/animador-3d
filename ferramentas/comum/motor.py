# motor comum: curvas, IK, molas, efeitos, gravacao dos clipes e exportacao
import bpy,sys,os,json,numpy as np
from mathutils import Matrix as M,Vector
from rot import R
from scipy.interpolate import PchipInterpolator as PC
A=np.array;pi=np.pi;I=R.identity();FPS=30
D2=lambda **k:k
E3=lambda e:R.from_euler('ZXY',[e[2],e[0],e[1]],degrees=True)  # (inclina para a frente, rola, gira)
from math import sqrt,atan2
def nz(v):v=np.asarray(v,float);return v/max(sqrt(float(v@v)),1e-9)
def cruz3(a,b):x,y,z=a;p,q,r=b;return A([y*r-z*q,z*p-x*r,x*q-y*p])
def swing(a,b):
    a,b=nz(a),nz(b);c=cruz3(a,b);s=sqrt(float(c@c));d=float(a@b)
    if s<1e-7:return I if d>0 else R.from_rotvec(pi*nz(cruz3(a,[.3,.9,.1])))
    return R.from_rotvec(c*(atan2(s,d)/s))
def sl(a,b,t):return R.from_rotvec((b*a.inv()).as_rotvec()*t)*a
def ik(s,w,a,b,pole):
    d=w-s;L=np.linalg.norm(d);L2=np.clip(L,abs(a-b)*1.05,(a+b)*.995);u=nz(d);p=pole-u*(pole@u);p=nz(p);x=(a*a-b*b+L2*L2)/(2*L2);h=np.sqrt(max(a*a-x*x,0));return s+u*x+p*h,s+u*L2,L-L2
def twist(rel,ax):
    q=rel.as_quat();t=2*np.arctan2(q[:3]@ax,q[3]);return (t+pi)%(2*pi)-pi
def abre(arq,rn,on):
    global sc,rg,o,H,T,PAR,BO
    bpy.ops.wm.open_mainfile(filepath=arq);sc=bpy.context.scene;sc.render.fps=30;rg=bpy.data.objects[rn];o=bpy.data.objects[on]
    H={b.name:A(b.head_local) for b in rg.data.bones};T={b.name:A(b.tail_local) for b in rg.data.bones};PAR={b.name:b.parent.name if b.parent else None for b in rg.data.bones};BO=[b.name for b in rg.data.bones]
    return sc,rg,o,H,T,PAR,BO
def fcurva(BASE):
    def curve(keys):
        cur=dict(BASE);Ts=[];V={k:[] for k in BASE}
        for f,d in keys:
            cur=dict(BASE) if d=='idle' else {**cur,**d};Ts.append(f)
            for k in BASE:V[k].append(np.atleast_1d(A(cur[k],float)))
        F={k:PC(Ts,np.stack(v)) for k,v in V.items()}
        return lambda t:{k:F[k](np.clip(t,Ts[0],Ts[-1])) for k in F}
    return curve
def desvia(CL,DV):
    """soma aos clipes os desvios que tiram cruzamentos: DV={clipe:{'f':[quadros],'v':{canal:[[..],..]}}}"""
    out={}
    for nm,(fn,N,loop) in CL.items():
        if nm not in DV:out[nm]=(fn,N,loop);continue
        d=DV[nm];F={k:PC(d['f'],A(v)) for k,v in d['v'].items()}
        def g(t,fn=fn,F=F,N=N):
            P=fn(t)
            for k,q in F.items():P[k]=P[k]+q(np.clip(t,0,N))
            return P
        out[nm]=(g,N,loop)
    return out
def mola(solve,fn,N,loop,sec,s0=None,s1=None):
    """ossos secundarios seguem o alvo com atraso (mola em rotacao). sec: (osso,pai,freq,amort,ganho da aceleracao,limite em graus), do pai para o filho. devolve [{osso:rotacao relativa ao pai}] por quadro"""
    sub=4;dt=1/FPS/sub;P=[solve(fn(i/sub),i/sub,N) for i in range(N*sub+1)];n=len(P);acc={};B=[q[0] for q in sec]
    for b,p,*_ in sec:
        x=A([q[1][p]+q[0][p].apply(H[b]-H[p]) for q in P]) if p in P[0][1] else None
        if x is not None:
            a=np.gradient(np.gradient(x,dt,axis=0),dt,axis=0);a[:3]=a[3] if not loop else a[4];a[-3:]=a[-4];acc[b]=np.clip(a,-18,18)
    raiz={b:(b if b in acc else None) for b in B}
    for b,p,*_ in sec:
        if raiz[b] is None:raiz[b]=raiz[p]
    cur={};w={b:np.zeros(3) for b in B}
    for b,p,*_ in sec:cur[b]=(cur[p] if p in cur else P[0][0][p])*(s0[b] if s0 else P[0][2].get(b,I))
    for c in range(4 if loop else 1):
        out=[]
        for i in range(n):
            fr={}
            for b,p,om,z,g,lim in sec:
                qp=cur[p] if p in B else P[i][0][p];alvo=qp*P[i][2].get(b,I)
                if i:
                    e=(alvo*cur[b].inv()).as_rotvec();d=cur[b].apply(nz(T[b]-H[b]));w[b]=w[b]+(om*om*e+cruz3(d,-acc[raiz[b]][i])*g*9-2*z*om*w[b])*dt;cur[b]=R.from_rotvec(w[b]*dt)*cur[b]
                    v=(alvo.inv()*cur[b]).as_rotvec();m=sqrt(float(v@v));l=np.radians(lim)
                    if m>l:cur[b]=alvo*R.from_rotvec(v*l/m);w[b]=w[b]*.7
                fr[b]=qp.inv()*cur[b]
            out.append(fr)
    out=out[::sub]
    if loop:
        for b in B:
            d=(out[-1][b].inv()*out[0][b]).as_rotvec()
            for k in range(N+1):out[k][b]=out[k][b]*R.from_rotvec(d*(k/N))
    if s1:
        for k in range(max(0,N-14),N+1):
            u=(k-N+14)/14;u=u*u*(3-2*u)
            for b in B:out[k][b]=sl(out[k][b],s1[b],u)
    return out
# ---------------- efeitos
def img(nme,px):
    h,w=px.shape[:2];im=bpy.data.images.new(nme,w,h,alpha=True);im.pixels.foreach_set(px.astype(np.float32).ravel());im.pack();return im
def mat(nme,im=None,colr=(1,1,1),st=1.):
    m=bpy.data.materials.new(nme);m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=1;b.inputs['Emission Color'].default_value=(*colr,1);b.inputs['Emission Strength'].default_value=st;m.use_backface_culling=False
    if im:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;l=m.node_tree.links;l.new(t.outputs[0],b.inputs['Emission Color']);l.new(t.outputs[0],b.inputs['Base Color']);l.new(t.outputs[1],b.inputs['Alpha']);m.surface_render_method='BLENDED'
    return m
def tex(nme,a,c0,c1):  # alfa -> cor de c0 (borda) a branco/c1 (miolo)
    a=np.clip(a,0,1);p=np.ones((*a.shape,4));p[...,:3]=A(c0)+(A(c1)-A(c0))*(a**1.8)[...,None];p[...,3]=a;return img(nme,p)
yy,xx=np.mgrid[0:128,0:128]/63.5-1;rr=np.hypot(xx,yy);fd=np.clip((1-rr)/.25,0,1)
BRILHO=(np.exp(-(rr/.22)**2)+.55*np.exp(-(rr/.5)**2))*fd
CLARAO=(np.exp(-(rr/.25)**2)+sum(np.exp(-abs(xx*np.sin(k)-yy*np.cos(k))/.035-abs(xx*np.cos(k)+yy*np.sin(k))/.45) for k in(0,pi/3,2*pi/3)))*fd
ONDA=(np.exp(-((rr-.78)/.07)**2)*.75+.35*np.exp(-((rr-.6)/.16)**2))*np.clip((1-rr)/.1,0,1)
UVQ=[(0,0),(1,0),(1,1),(0,1)];X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1)
def quads(r,pl):
    v=[];f=[];uv=[]
    for a,b in pl:
        k=len(v);v+=[-A(a)*r-A(b)*r,A(a)*r-A(b)*r,A(a)*r+A(b)*r,-A(a)*r+A(b)*r];f.append((k,k+1,k+2,k+3));uv+=UVQ
    return v,f,uv
FAI=([[.005,0,0],[-.005,0,0],[0,.005,0],[0,0,.03],[0,0,-.013]],[(0,2,3),(2,1,3),(1,0,3),(2,0,4),(1,2,4),(0,1,4)],None)
bn=[]
def add(nme,g,m,hd=(0,0,.5)):v,f,uv=g;bn.append((nme,A(hd,float),[A(x,float) for x in v],f,uv,m))
def escudo(SH,SHY):
    bpy.ops.import_scene.gltf(filepath=SH);src=[k for k in bpy.data.objects if k.name.startswith('Shield_FX')][0];sv=[A(src.matrix_world@v.co) for v in src.data.vertices];sf=[(tuple(p.vertices),p.material_index) for p in src.data.polygons];smt=list(src.data.materials)
    for m in smt:m.use_fake_user=True
    for k in list(bpy.data.objects):
        if k not in(rg,o):bpy.data.objects.remove(k)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    bpy.ops.outliner.orphans_purge(do_recursive=True);return ([x+[0,SHY,0] for x in sv],[f for f,_ in sf],None),[mi for _,mi in sf],smt
def monta_fx(MESHES,esc,SHY):
    """MESHES: (nome da malha, prefixo dos ossos, material)"""
    g,mis,smt=esc;add('fx_shield',g,None,(0,-.4+SHY,.5))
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
        for i,gq in enumerate(G):(ob.vertex_groups.get(gq) or ob.vertex_groups.new(name=gq)).add([i],1,'REPLACE')
        ob.parent=rg;ob.modifiers.new('Armature','ARMATURE').object=rg;return ob
    for nm,pf,m in MESHES:mk(nm,[q for q in bn if q[0].startswith(pf)]).data.materials.append(m)
    so=mk('Shield_FX',[bn[-1]]);[so.data.materials.append(m) for m in smt]
    for p,mi in zip(so.data.polygons,mis):p.material_index=mi;p.use_smooth=False
    return {q[0]:q[1] for q in bn}
shT=[0]+[i/24 for i in range(4,22)]+[1];shS=[.001,.001,.004,.036,.107,.21,.34,.485,.634,.778,.904,1.002,1.064,1.081,1.068,1.052,1.035,1.016,1,1]
def fx_escudo(r,H0,clip,f):
    if clip=='Defense':r['fx_shield']=(H0['fx_shield'],I,(np.interp(f/FPS,shT,shS),)*3)
    if clip=='Defense_Idle':r['fx_shield']=(H0['fx_shield'],I,(1+.02*np.sin(2*pi*f/60),)*3)
# ---------------- gravacao
def m4(pos,q):m=np.eye(4);m[:3,:3]=q.as_matrix();m[:3,3]=pos;return M(m.tolist())
def grava(CL,ORDER,quadro,fx,OUT):
    """quadro(clipe,f)->(Q,X) ; fx(clipe,f,Q,X)->{osso:(pos,rot,escala)}"""
    REST={b.name:b.matrix_local.copy() for b in rg.data.bones};PAR={b.name:b.parent.name if b.parent else None for b in rg.data.bones};ORD=[b.name for b in rg.data.bones];RR={b:REST[b].to_3x3().to_4x4() for b in ORD}
    INV={b:REST[b].inverted() for b in ORD};LOC={b:(INV[PAR[b]]@REST[b]).inverted() if PAR[b] else INV[b] for b in ORD};rg.animation_data_create()
    for nm in ORDER:
        N=CL[nm][1];ac=bpy.data.actions.new(nm);ac.use_fake_user=True;data={b:np.zeros((N+1,10)) for b in ORD};prev={}
        for f in range(N+1):
            Q,X=quadro(nm,f);pose={b:m4(X[b],Q[b])@RR[b] for b in X};fr=fx(nm,f,Q,X);rt=pose['Root'].inverted()
            for b in ORD:
                s=(1,1,1)
                if b in fr:p,q,s=fr[b];s=(s[0],s[2],s[1]);lm=rt@(m4(p,q)@RR[b])
                else:lm=pose[PAR[b]].inverted()@pose[b] if PAR[b] else pose[b]
                l,qq,_=(LOC[b]@lm).decompose()
                if b in prev and prev[b].dot(qq)<0:qq=-qq
                prev[b]=qq.copy();data[b][f]=[*l,*qq,*s]
        sl_=ac.slots.new('OBJECT',nm);st=ac.layers.new('L').strips.new(type='KEYFRAME');cb=st.channelbag(sl_,ensure=True)
        for b in ORD:
            rg.pose.bones[b].rotation_mode='QUATERNION'
            for path,c0,n in(('location',0,3),('rotation_quaternion',3,4),('scale',7,3)):
                for i in range(n):
                    y=data[b][:,c0+i];fc=cb.fcurves.new(f'pose.bones["{b}"].{path}',index=i);k=[0] if np.ptp(y)<1e-7 else range(N+1)
                    fc.keyframe_points.add(len(k));fc.keyframe_points.foreach_set('co',np.c_[list(k),y[list(k)]].ravel());fc.keyframe_points.foreach_set('interpolation',[1]*len(k));fc.update()
    for im in list(bpy.data.images):
        if im.size[0]>=1024 and im.name.split('_')[0]!='fx':
            p=os.path.abspath(OUT+'_tx%d.jpg'%(abs(hash(im.name))%9999));im.file_format='JPEG';im.filepath_raw=p;im.save(quality=90);im.source='FILE';im.reload();im.pack();os.remove(p)
    a0=bpy.data.actions['Idle'];rg.animation_data.action=a0;rg.animation_data.action_slot=a0.slots[0];sc.frame_start=0;sc.frame_end=CL['Idle'][1];sc.frame_set(0);bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT+'.blend'),compress=True)
def exporta(OUT):
    bpy.ops.export_scene.gltf(filepath=OUT+'.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_image_format='AUTO',export_def_bones=False,export_optimize_animation_size=True)
