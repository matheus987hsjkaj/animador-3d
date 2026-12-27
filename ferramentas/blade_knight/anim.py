import bpy,sys,numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator as PC
S=sys.argv[1];OUT=sys.argv[2];FPS=30
A=np.array
bpy.ops.wm.open_mainfile(filepath=S+'/w/rig.blend')
sc=bpy.context.scene;sc.render.fps=30
rg=bpy.data.objects['BladeKnight_Rig'];o=bpy.data.objects['BladeKnight']
H={b.name:A(b.head_local) for b in rg.data.bones};PAR={b.name:b.parent.name if b.parent else None for b in rg.data.bones}
gi=o.vertex_groups['Sword'].index
sv=A([v.co for v in o.data.vertices if any(g.group==gi and g.weight>.9 for g in v.groups)])
tip0=sv[sv[:,2].argmax()];base0=sv[(sv[:,2]>.585)&(sv[:,2]<.61)].mean(0);bd0=(tip0-base0)/np.linalg.norm(tip0-base0);print('lamina',base0,tip0,np.linalg.norm(tip0-base0))
E3=lambda e:R.from_euler('ZXY',[e[2],e[0],e[1]],degrees=True)  # pitch,roll,yaw
nz=lambda v:A(v,float)/max(np.linalg.norm(v),1e-9)
I=R.identity()
def swing(a,b):
    a,b=nz(a),nz(b);c=np.cross(a,b);s=np.linalg.norm(c);d=a@b
    if s<1e-7:return I if d>0 else R.from_rotvec(np.pi*nz(np.cross(a,[.3,.9,.1])))
    return R.from_rotvec(c/s*np.arctan2(s,d))
def sl(a,b,t):return R.from_rotvec((b*a.inv()).as_rotvec()*t)*a
def ik(s,w,a,b,pole):
    d=w-s;L=np.linalg.norm(d);L2=min(L,(a+b)*.995);L2=max(L2,abs(a-b)*1.05);u=nz(d);w=s+u*L2
    p=nz(pole-u*(pole@u));x=(a*a-b*b+L2*L2)/(2*L2);h=np.sqrt(max(a*a-x*x,0));return s+u*x+p*h,w,L-L2
ln=lambda a,b:np.linalg.norm(H[a]-H[b])
BASE=dict(hp=(0,.0,-.016),hr=(2,0,-8),sp=(2,0,3),ch=(1,0,3),hd=(0,0,0),fL=(.0,-.035,0),fLr=(0,0),fR=(-.005,.05,0),fRr=(0,-8),
 wR=(-.232,-.07,.55),bl=(-.38,-.55,.74),wL=(.215,-.045,.52),sh=(0,0,-10),eR=(-.6,.75,-.3),eL=(.6,.75,-.3),rz=(0,),tR=(0,),tL=(0,),shr=(0,0))
def curve(keys):
    # keys: [(frame,dict)] ; cada chave herda a anterior
    cur=dict(BASE);T=[];V={k:[] for k in BASE}
    for f,d in keys:
        if d=='idle':cur=dict(BASE)
        else:cur={**cur,**d}
        T.append(f)
        for k in BASE:V[k].append(np.atleast_1d(A(cur[k],float)))
    F={k:PC(T,np.stack(v)) for k,v in V.items()}
    return lambda t:{k:F[k](np.clip(t,T[0],T[-1])) for k in F}
def solve(P):
    Q={};X={}
    Q['Root']=I;X['Root']=A([0,0,P['rz'][0]])
    root=X['Root'];place=lambda b,p:X[p]+Q[p].apply(H[b]-H[p])
    Q['Hips']=E3(P['hr']);X['Hips']=root+H['Hips']+P['hp']
    Q['Spine']=Q['Hips']*E3(P['sp']);X['Spine']=place('Spine','Hips');Q['Chest']=Q['Spine']*E3(P['ch']);X['Chest']=place('Chest','Spine')
    hw=E3(P['hd']);Q['Neck']=sl(Q['Chest'],hw,.5);X['Neck']=place('Neck','Chest');Q['Head']=hw;X['Head']=place('Head','Neck')
    Rc=Q['Chest'];cs=lambda p:X['Chest']+Rc.apply(A(p)-H['Chest'])
    err={}
    for s,w,e in(('R','wR','eR'),('L','wL','eL')):
        sh,ua,fo,ha='Shoulder.'+s,'UpperArm.'+s,'Forearm.'+s,'Hand.'+s;q=-1 if s=='R' else 1
        up=P['shr'][0 if s=='R' else 1];Q[sh]=Rc*E3((0,-up*q,0));X[sh]=place(sh,'Chest');X[ua]=place(ua,sh)
        el,wr,er=ik(X[ua],cs(P[w]),ln(ua,fo),ln(fo,ha),Rc.apply(P[e]));err[s]=er
        Q[ua]=Q[sh]*swing(H[fo]-H[ua],Q[sh].inv().apply(el-X[ua]));X[fo]=el
        Q[fo]=Q[ua]*swing(H[ha]-H[fo],Q[ua].inv().apply(wr-el));X[ha]=wr
        if s=='R':
            tgt=Rc.apply(nz(P['bl']));Q[ha]=swing(Q[fo].apply(bd0),tgt)*Q[fo]
            Q[ha]=R.from_rotvec(tgt*np.radians(P['tR'][0]))*Q[ha]
        else:Q[ha]=Rc*E3(P['sh'])
        ax=nz(H[ha]-H[fo]);rel=(Q[fo].inv()*Q[ha]).as_quat();tw=2*np.arctan2(rel[:3]@ax,rel[3]);tw=(tw+np.pi)%(2*np.pi)-np.pi
        err['punho'+s]=np.degrees((Q[fo].inv()*Q[ha]).magnitude());Q[fo]=Q[fo]*R.from_rotvec(ax*tw*.6)
        pd='Pad.'+s;X[pd]=place(pd,sh);Q[pd]=Q[sh]*R.from_rotvec((Q[sh].inv()*Q[ua]).as_rotvec()*.5)
    X['Sword']=place('Sword','Hand.R');Q['Sword']=Q['Hand.R'];X['Shield']=place('Shield','Hand.L')+Q['Hand.L'].apply([0,.02,0]);Q['Shield']=Q['Hand.L']
    th={}
    for s,f,fr in(('L','fL','fLr'),('R','fR','fRr')):
        t,sn,ft,to='Thigh.'+s,'Shin.'+s,'Foot.'+s,'Toes.'+s;q=1 if s=='L' else -1
        X[t]=place(t,'Hips');yaw=E3((0,0,P[fr][1]));Qf=yaw*E3((P[fr][0],0,0))
        # pivot do pe: bola do pe quando o calcanhar sobe
        ank=root+H[ft]+P[f];
        if P[fr][0]>0:ball=A([H[to][0],H[to][1],.0]);ank=root+P[f]+ball+Qf.apply(H[ft]-ball)
        else:ank=root+P[f]+H[ft]
        kn,an,er=ik(X[t],ank,ln(t,sn),ln(sn,ft),yaw.apply(nz([.28*q,-1,0])));err['p'+s]=er
        Q[t]=Q['Hips']*swing(H[sn]-H[t],Q['Hips'].inv().apply(kn-X[t]));X[sn]=kn;Q[sn]=Q[t]*swing(H[ft]-H[sn],Q[t].inv().apply(an-kn))
        X[ft]=an;Q[ft]=Qf;X[to]=place(to,ft);Q[to]=yaw*E3((min(P[fr][0],0) if P[fr][0]<=0 else max(0,P[fr][0]-55),0,0))
        v=Q['Hips'].inv().apply(kn-X[t]);v0=H[sn]-H[t];th[s]=np.degrees(np.arctan2(-v[1],-v[2])-np.arctan2(-v0[1],-v0[2]))
    # alvo das saias (graus no espaco do quadril)
    pit=P['hr'][0];fw=max(th['L'],th['R'],0);bk=min(th['L'],th['R'],0)
    tg=A([min(0,-.62*fw+4),-.62*max(th['L'],0)-.35*min(th['L'],0),-.62*max(th['R'],0)-.35*min(th['R'],0),max(-.5*pit,0)*1+max(0,-.75*bk-3)-min(.6*pit,8)*(pit>0),max(0,-.2*bk)])
    return Q,X,tg,err
def place_skirts(Q,X,a):
    for b,p,e in(('SkirtF','Hips',(a[0],a[7],0)),('Skirt.L','Hips',(a[1],-a[5],0)),('Skirt.R','Hips',(a[2],a[6],0)),('SkirtB1','Hips',(a[3],0,0)),('SkirtB2','SkirtB1',(a[4],0,0))):
        X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*E3(e)
def sim(fn,N,loop,s0=None,s1=None):
    sub=4;dt=1/FPS/sub;om=A([16,17,17,11,9.]);z=.45
    st=[solve(fn(i/sub)) for i in range(N*sub+1)];tg=A([s[2] for s in st]);hy=A([s[1]['Hips'] for s in st]);vy=np.gradient(hy,dt,axis=0);ay=np.gradient(vy,dt,axis=0)
    drv=tg.copy();vf=np.clip(vy[:,1],-2,2);vz=np.clip(vy[:,2],-2,2)
    drv[:,3]+=-vf*18-vz*10;drv[:,4]+=-vf*14-vz*8;drv[:,0]+=np.clip(vf*-6,-8,0)
    a=drv[0].copy();v=np.zeros(5);out=[]
    for c in range(3 if loop else 1):
        out=[]
        for i in range(N*sub+1):
            if i:v+=((drv[i]-a)*om**2-2*z*om*v)*dt;a=a+v*dt
            out.append(a.copy())
    out=A(out)[::sub]
    # limites: nao atravessar pernas
    t1=tg[::sub];out[:,0]=np.minimum(out[:,0],np.minimum(t1[:,0]+3,4));out[:,1]=np.where(t1[:,1]<0,np.minimum(out[:,1],t1[:,1]+3),out[:,1]);out[:,2]=np.where(t1[:,2]<0,np.minimum(out[:,2],t1[:,2]+3),out[:,2]);out[:,3]=np.clip(out[:,3],-8,60);out[:,4]=np.clip(out[:,4],-8,45)
    k=np.arange(N+1)
    if loop:out+=np.outer(k/N,out[0]-out[-1])
    if s0 is not None:out+=np.outer(np.clip(1-k/8,0,1),s0-out[0])
    if s1 is not None:out+=np.outer(np.clip((k-N+10)/10,0,1),s1-out[-1])
    return out
D2=lambda **k:k
exec(open(S+'/w/clipes.py').read())
# ---------- desvio das placas: nenhuma placa pode ficar dentro da coxa ----------
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter1d
gnm=[g.name for g in o.vertex_groups];CO=A([v.co for v in o.data.vertices]);WW=np.zeros((len(CO),len(gnm)))
for v in o.data.vertices:
    for g in v.groups:WW[v.index,g.group]=g.weight
gx={k:i for i,k in enumerate(gnm)}
SB={}
for k in('Skirt.L','Skirt.R','SkirtF'):
    ok=WW[:,gx[k]]>.55;fc=[tuple(p.vertices) for p in o.data.polygons if all(ok[i] for i in p.vertices)];SB[k]=BVHTree.FromPolygons([Vector(c) for c in CO],fc)
LP={}
for s in'LR':
    c=WW[:,gx['Thigh.'+s]]+WW[:,gx['Shin.'+s]];ii=np.where((c>.75)&(CO[:,2]>.2))[0];LP[s]=ii[::max(1,len(ii)//170)]
def legpts(Q,X):
    out={}
    for s in'LR':
        ii=LP[s];p=CO[ii];acc=np.zeros_like(p);wt=np.zeros(len(ii))
        for b in('Hips','Thigh.'+s,'Shin.'+s):
            w=WW[ii,gx[b]];acc+=w[:,None]*(X[b]+Q[b].apply(p-H[b]));wt+=w
        p=acc/wt[:,None]
        def near(a,b):
            d=b-a;u=np.clip(((p-a)@d)/(d@d),0.05,.97);return a+u[:,None]*d
        a1=near(X['Thigh.'+s],X['Shin.'+s]);a2=near(X['Shin.'+s],X['Foot.'+s]);n1=np.linalg.norm(p-a1,axis=1);n2=np.linalg.norm(p-a2,axis=1)
        out[s]=(np.where((n1<n2)[:,None],a1,a2),p)
    return out
def pen(k,Q,X,e,pts,mg):
    hp=X['Hips']+Q['Hips'].apply(H[k]-H['Hips']);ri=(Q['Hips']*E3(e)).inv();tot=0
    for a,p in pts:
        aa=H[k]+ri.apply(a-hp);pp=H[k]+ri.apply(p-hp);d=pp-aa;L=np.linalg.norm(d,axis=1)
        for q,dd,l in zip(aa,d,L):
            h=SB[k].ray_cast(Vector(q),Vector(dd),l+mg)
            if h[3] is not None:tot+=min(l+mg-h[3],.05)
    return tot
def desvia(fn,N,a5,loop,s0,s1):
    out=np.zeros((N+1,8));out[:,:5]=a5;prev={}
    for f in range(N+1):
        Q,X,_,_=solve(fn(f));lp=legpts(Q,X)
        for k,ci,rc in(('Skirt.L',1,5),('Skirt.R',2,6),('SkirtF',0,7)):
            t0=a5[f,ci];side=k!='SkirtF';r0=abs(t0)*.22 if side else 0;sg=-1 if k=='Skirt.L' else 1
            pts=[lp['L'],lp['R']] if not side else [lp[k[-1]]]
            def cost(v):
                if side and (v[1]<0 or v[1]>60) or v[0]<-105 or v[0]>40 or (not side and abs(v[1])>25):return 1e9
                return 1500*pen(k,Q,X,(v[0],sg*v[1] if side else v[1],0),pts,.010)+.012*(v[0]-t0)**2+(.02 if side else .05)*(v[1]-r0)**2
            bst=None
            for ini in([t0,r0],prev.get(k)):
                if ini is None:continue
                v=A(ini,float);c=cost(v)
                for st in(12,6,3,1.5):
                    go=True;it=0
                    while go and it<8:
                        go=False;it+=1
                        for dv in((-st,0),(st,0),(0,st),(0,-st)):
                            c2=cost(v+dv)
                            if c2<c-1e-6:v=v+dv;c=c2;go=True
                if bst is None or c<bst[0]:bst=(c,v)
            prev[k]=bst[1];out[f,ci]=bst[1][0];out[f,rc]=bst[1][1]
    from scipy.ndimage import minimum_filter1d as mnf,maximum_filter1d as mxf
    md='wrap' if loop else 'nearest';out[:,[0,1,2]]=mnf(out[:,[0,1,2]],3,axis=0,mode=md);out[:,[5,6]]=mxf(out[:,[5,6]],3,axis=0,mode=md)
    c=[0,1,2,5,6,7];
    if loop:out[-1]=out[0];out[:-1,c]=gaussian_filter1d(out[:-1,c],2,axis=0,mode='wrap');out[-1]=out[0]
    else:out[:,c]=gaussian_filter1d(out[:,c],1.1,axis=0,mode='nearest')
    kk=np.arange(N+1)
    if s0 is not None:out+=np.outer(np.clip(1-kk/5,0,1),s0-out[0])
    if s1 is not None:out+=np.outer(np.clip((kk-N+5)/5,0,1),s1-out[-1])
    return out
# ---------- FX: escudo padrao, rastro, brilho, faiscas ----------
def world_blade(t):
    Q,X,_,_=solve(ATK(t));g=lambda p:X['Sword']+Q['Sword'].apply(p-H['Sword']);return g(base0+(tip0-base0)*.35),g(tip0)
NS=(TR1-TR0)*3;ts=np.linspace(TR0,TR1,NS+1);BL=[world_blade(t) for t in ts]

bpy.ops.import_scene.gltf(filepath=S+'/v/m/d.glb')
src=[k for k in bpy.data.objects if k.name.startswith('Shield_FX')][0];srcM=src.matrix_world.copy()
sv2=[srcM@v.co+Vector((-.05,0,0)) for v in src.data.vertices];sf=[(p.vertices[:],p.material_index) for p in src.data.polygons];sm=[m for m in src.data.materials]
for m in sm:m.use_fake_user=True
for k in list(bpy.data.objects):
    if k not in(rg,o):bpy.data.objects.remove(k)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
for m in list(bpy.data.materials):
    if m not in sm and m.users==0:bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if i.users==0:bpy.data.images.remove(i)
def mat(name,colr,st,img=None,al=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=1;b.inputs['Emission Color'].default_value=(*colr,1);b.inputs['Emission Strength'].default_value=st;m.use_backface_culling=False
    if img:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.links.new(t.outputs[0],b.inputs['Emission Color']);m.node_tree.links.new(t.outputs[1],b.inputs['Alpha']);m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);m.surface_render_method='BLENDED'
    return m
w,h=8,128;im=bpy.data.images.new('fx_rastro',w,h,alpha=True);u=np.linspace(0,1,h);px=np.ones((h,w,4))
e=lambda a,b:np.clip((u-a)/(b-a),0,1)
c0,c1,c2=A([.5,.2,1.]),A([.35,.55,1.]),A([1,1,1.])
cc=c0+(c1-c0)*e(.1,.55)[:,None];cc=cc+(c2-cc)*e(.62,.93)[:,None];px[:,:,:3]=cc[:,None];px[:,:,3]=((e(0,.95)**1.6)*np.clip((1-u)/.03,0,1))[:,None]
im.pixels=px.ravel().tolist();im.pack()
bn=[]  # (nome,head,verts,faces,uvs,mat)
mR=mat('fx_rastro',(1,1,1),1.6,im);mB=mat('fx_brilho',(.8,.93,1),3);mF=mat('fx_faisca',(1,.8,.45),2.5)
for i in range(NS+1):
    b0,t0=BL[i];bn.append((f'fx_rastro{i:02d}',t0,[b0,t0],[],None,mR,nz(b0-t0)))
st=[];
for k in range(8):
    r=(.11 if k%4==0 else .075 if k%4==2 else .012);an=k*np.pi/4;st.append([np.sin(an)*r,0,np.cos(an)*r])
bn.append(('fx_brilho',A([0,0,0.]),[A(x) for x in st]+[A([0,-.004,0.])],[(k,(k+1)%8,8) for k in range(8)],None,mB,A([0,0,1.])))
for i in range(12):bn.append((f'fx_faisca{i:02d}',A([0,0,0.]),[A(x) for x in([.005,0,0],[-.005,0,0],[0,.005,0],[0,0,.028],[0,0,-.012])],[(0,2,3),(2,1,3),(1,0,3),(2,0,4),(1,2,4),(0,1,4)],None,mF,A([0,0,1.])))
bn.append(('fx_shield',A([0,-.4,.5]),[A(x) for x in sv2],[f for f,_ in sf],None,None,A([0,0,1.])))
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rg;rg.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for nme,hd,_,_,_,_,ax in bn:
    b=rg.data.edit_bones.new(nme);b.head=hd;b.tail=Vector(hd)+Vector(ax)*.05;b.parent=rg.data.edit_bones['Root']
bpy.ops.object.mode_set(mode='OBJECT')
def mk(name,items):
    me=bpy.data.meshes.new(name);V=[];F=[];U=[];G=[];MI=[];ms=[]
    for nme,_,vs,fs,uv,m,_ in items:
        k=len(V);V+=[tuple(x) for x in vs];F+=[tuple(j+k for j in f) for f in fs];G+=[nme]*len(vs)
        if uv:U+=[uv[j] for f in fs for j in f]
    if name=='FX_Rastro':
        F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(NS)];U=[q for i in range(NS) for q in((i/NS,0),((i+1)/NS,0),((i+1)/NS,1),(i/NS,1))]
    me.from_pydata(V,[],F);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    if U:
        l=me.uv_layers.new(name='UVMap')
        for i,q in enumerate(U):l.data[i].uv=q
    for i,g in enumerate(G):(ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)).add([i],1,'REPLACE')
    ob.parent=rg;ob.modifiers.new('Armature','ARMATURE').object=rg;return ob
for nm,pf,m in(('FX_Rastro','fx_rastro',mR),('FX_Brilho','fx_brilho',mB),('FX_Faiscas','fx_faisca',mF)):mk(nm,[q for q in bn if q[0].startswith(pf)]).data.materials.append(m)
so=mk('Shield_FX',[bn[-1]]);[so.data.materials.append(m) for m in sm]
for p,(_,mi) in zip(so.data.polygons,sf):p.material_index=mi;p.use_smooth=False
REST={b.name:b.matrix_local.copy() for b in rg.data.bones};ORD=[b.name for b in rg.data.bones]
FXN=[q[0] for q in bn];H0={q[0]:A(q[1]) for q in bn}
shT=[0,4/24,5/24,6/24,7/24,8/24,9/24,10/24,11/24,12/24,13/24,14/24,15/24,16/24,17/24,18/24,19/24,20/24,21/24,1];shS=[.001,.001,.004,.036,.107,.21,.34,.485,.634,.778,.904,1.002,1.064,1.081,1.068,1.052,1.035,1.016,1,1]
rng=np.random.default_rng(7);dirs=rng.normal(size=(12,3));dirs[:,1]=-abs(dirs[:,1])*1.1;dirs/=np.linalg.norm(dirs,axis=1)[:,None];spd=rng.uniform(.7,1.5,12)
def fx(clip,f,fn):
    r={}  # nome -> (pos,Rot,scale)
    for q in FXN:r[q]=(H0[q] if q=='fx_shield' or (clip=='Attack' and q.startswith('fx_rastro') and TR0-2<=f<=TR1+11) else A([0,0,.5]),I,(.001 if q=='fx_shield' else .0001,)*3)
    t=f/FPS
    if clip=='Defense':r['fx_shield']=(H0['fx_shield'],I,(np.interp(t,shT,shS),)*3)
    if clip=='Defense_Idle':r['fx_shield']=(H0['fx_shield'],I,(1+.02*np.sin(2*np.pi*f/60),)*3)
    if clip=='Attack':
        for i in range(NS+1):
            age=f-ts[i]
            if -1e-6<=age<9:k=(1-age/9)**1.4;r[f'fx_rastro{i:02d}']=(H0[f'fx_rastro{i:02d}'],I,(1,max(k,.0001),1))
        if GL0<=f<=GL1:
            k=np.sin(np.pi*(f-GL0)/(GL1-GL0));_,tp=world_blade(f);r['fx_brilho']=(tp+A([0,-.02,0]),E3((0,70*(f-GL0)/(GL1-GL0),0)),(max(k,.001),)*3)
    if clip in('Damage','Destroy'):
        t0=1/FPS;c=A([.03,-.13,.70])
        for i in range(12):
            q=t-t0;life=.32+.2*(i%4)/3
            if 0<=q<life:p=c+dirs[i]*spd[i]*q*(1-q*.6)+A([0,0,-1.2])*q*q;v=dirs[i]*spd[i]+A([0,0,-2.4])*q;r[f'fx_faisca{i:02d}']=(p,swing([0,0,1],v),(1-q/life,)*3)
    return r
from mathutils import Matrix as M
def m4(pos,q):
    m=np.eye(4);m[:3,:3]=q.as_matrix();m[:3,3]=pos;return M(m.tolist())
rg.animation_data_create();log={}
sk={};raw={}
for nm in ORDER:
    fn,N,loop=CL[nm];lim=[None if x is None else sk[x[0]][x[1]] for x in BND[nm]];a5=sim(fn,N,loop,*(None if x is None else x5[0] for x5,x in zip([(raw[b[0]][b[1]],) if b else (None,) for b in BND[nm]],BND[nm])));raw[nm]=a5;sk[nm]=desvia(fn,N,a5,loop,*lim)
for nm in ORDER:
    fn,N,loop=CL[nm];ac=bpy.data.actions.new(nm);ac.use_fake_user=True;rg.animation_data.action=ac;mxe={};prev={}
    for f in range(N+1):
        P=fn(f);Q,X,_,er=solve(P);place_skirts(Q,X,sk[nm][f])
        er['joelhoR_z']=-X['Shin.R'][2];tz=X['Sword']+Q['Sword'].apply(tip0-H['Sword']);er['-pontaz']=-(tz[2]-X['Root'][2]);er['ponta_aj']=(-(tz[2]-X['Root'][2]) if nm=='Destroy' and 24<=f<=54 else -9);er['joelho_aj']=(X['Shin.R'][2] if nm=='Destroy' and f==40 else -9);er['flex']=np.degrees(np.arccos(np.clip(nz(X['Hand.R']-X['Forearm.R'])@Q['Sword'].apply(bd0),-1,1)));er['-flex']=-er['flex']
        for k,v in er.items():mxe[k]=max(mxe.get(k,-9),v)
        pose={b:m4(X[b],Q[b])@M(REST[b].to_3x3()).to_4x4() for b in X}
        fr=fx(nm,f,fn);rt=pose['Root']
        for b in ORD:
            pb=rg.pose.bones[b]
            if b in fr:
                p,q,s=fr[b];mm=m4(p,q)@M(REST[b].to_3x3()).to_4x4();bas=REST[b].inverted()@REST['Root']@rt.inverted()@mm
            else:
                pr=PAR[b];bas=REST[b].inverted()@pose[b] if not pr else (pose[pr]@REST[pr].inverted()@REST[b]).inverted()@pose[b];s=(1,1,1)
            l,qq,_=bas.decompose()
            if b in prev and prev[b].dot(qq)<0:qq=-qq
            prev[b]=qq.copy();pb.rotation_mode='QUATERNION';pb.location=l;pb.rotation_quaternion=qq;pb.scale=s
            pb.keyframe_insert('location',frame=f);pb.keyframe_insert('rotation_quaternion',frame=f);pb.keyframe_insert('scale',frame=f)
    print(nm,N,{k:round(float(v),3) for k,v in mxe.items()})
for ac in bpy.data.actions:
    for ly in ac.layers:
        for s in ly.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
for im in bpy.data.images: # fmt_jpg
    print('img',im.name,im.size[:],im.file_format)
    if im.name!='fx_rastro' and im.size[0]:
        p=S+'/w/tx_'+str(abs(hash(im.name))%9999)+'.jpg';im.file_format='JPEG';im.filepath_raw=p;im.save(quality=88);im.source='FILE';im.reload();im.pack()
rg.animation_data.action=bpy.data.actions['Idle'];sc.frame_start=0;sc.frame_end=CL['Idle'][1];sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=OUT+'.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_image_format='AUTO',export_def_bones=False,export_optimize_animation_size=True)
