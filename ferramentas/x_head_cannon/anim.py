# rig.blend -> 7 clipes + efeitos -> OUT.blend e OUT.glb. uso: python anim.py ESCUDO.glb OUT
import bpy,sys,numpy as np
from mathutils import Matrix as M,Vector
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator as PC
SH,OUT=sys.argv[1:3];FPS=30;A=np.array;I=R.identity();D2=lambda **k:k
bpy.ops.wm.open_mainfile(filepath='rig.blend');sc=bpy.context.scene;sc.render.fps=30
rg=bpy.data.objects['X_Head_Cannon_Rig'];o=bpy.data.objects['X_Head_Cannon']
H={b.name:A(b.head_local) for b in rg.data.bones};T={b.name:A(b.tail_local) for b in rg.data.bones};PAR={b.name:b.parent.name if b.parent else None for b in rg.data.bones}
E3=lambda e:R.from_euler('ZXY',[e[2],e[0],e[1]],degrees=True)
nz=lambda v:A(v,float)/max(np.linalg.norm(v),1e-9)
def swing(a,b):
    a,b=nz(a),nz(b);c=np.cross(a,b);s=np.linalg.norm(c);d=a@b
    return R.from_rotvec(c/s*np.arctan2(s,d)) if s>1e-7 else (I if d>0 else R.from_rotvec([np.pi,0,0]))
AX={s:nz(T['Cannon.'+s]-H['Cannon.'+s]) for s in'LR'}
co=A([v.co for v in o.data.vertices]);gn=[g.name for g in o.vertex_groups];dm=A([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
MZ={}
for s in'LR':
    c=co[dm=='Cannon.'+s];t=(c-H['Cannon.'+s])@AX[s];MZ[s]=H['Cannon.'+s]+AX[s]*(t.max()+.004);print('boca',s,MZ[s].round(3))
EL0={s:np.degrees(np.arcsin(AX[s][2])) for s in'LR'}
def curve(keys):
    cur=dict(BASE);Ts=[];V={k:[] for k in BASE}
    for f,d in keys:
        cur=dict(BASE) if d=='idle' else {**cur,**d};Ts.append(f)
        for k in BASE:V[k].append(np.atleast_1d(A(cur[k],float)))
    F={k:PC(Ts,np.stack(v)) for k,v in V.items()}
    return lambda t:{k:F[k](np.clip(t,Ts[0],Ts[-1])) for k in F}
mir=lambda e:(e[0],-e[1],-e[2])
def solve(P,bl=(0,0)):
    Q={'Root':I};X={'Root':A([0,0,P['rz'][0]])};Q['Body']=E3(P['r']);X['Body']=X['Root']+H['Body']+P['p']
    pl=lambda b,p:X[p]+Q[p].apply(H[b]-H[p]);B=Q['Body']
    X['Head']=pl('Head','Body');Q['Head']=B*E3(P['hd'])
    X['Ball']=pl('Ball','Body');Q['Ball']=B*E3((bl[0],bl[1],0))
    for i,s in enumerate('LR'):
        c='Cannon.'+s;el=np.radians(P['c'+s][0]);q=1 if s=='L' else -1
        d=A([np.cos(el)*np.sin(np.radians(q*(2+6*max(np.sin(el),0)))),-np.cos(el),np.sin(el)]);d=nz(d)  # elevacao no espaco do corpo, leve abertura
        Q[c]=B*swing(AX[s],d);X[c]=pl(c,'Body')-B.apply(d)*P['rc'][i]
        u,f='UpperArm.'+s,'Forearm.'+s;m=(lambda e:e) if s=='L' else mir
        X[u]=pl(u,'Body');Q[u]=B*E3(m(P['u'+s]));X[f]=pl(f,u);Q[f]=Q[u]*E3(m(P['f'+s]))
    return Q,X
exec(open('clipes.py').read())
# bola: pendulo que reage ao movimento do corpo
def sim(fn,N,loop,s0,s1,name):
    sub=4;dt=1/FPS/sub;ts=np.arange(N*sub+1)/sub;P=[fn(t) for t in ts];pos=A([solve(p)[1]['Ball'] for p in P]);r=A([p['r'] for p in P]);acc=np.gradient(np.gradient(pos,dt,axis=0),dt,axis=0)
    acc=np.clip(acc,-14,14);drv=np.c_[-.75*r[:,0]+acc[:,1]*2.6,-.75*r[:,1]-acc[:,0]*2.6];om=9.;z=.28;a=drv[0].copy();v=np.zeros(2)
    if s0 is not None:a=s0.copy()
    for c in range(4 if loop else 1):
        out=[]
        for i in range(len(ts)):
            if i:v+=((drv[i]-a)*om**2-2*z*om*v)*dt;a=a+v*dt
            a=np.clip(a,[-26,-20],[14,20]);out.append(a.copy())
    out=A(out)[::sub];k=np.arange(N+1)
    if loop:out+=np.outer(k/N,out[0]-out[-1])
    if s1 is not None:e=np.clip((k-N+14)/14,0,1);e=e*e*(3-2*e);out+=np.outer(e,s1-out[-1])
    return out
exec(open('fx.py').read())
REST={b.name:b.matrix_local.copy() for b in rg.data.bones};ORD=[b.name for b in rg.data.bones]
def m4(pos,q):m=np.eye(4);m[:3,:3]=q.as_matrix();m[:3,3]=pos;return M(m.tolist())
rg.animation_data_create();BL={}
for nm in ORDER:
    fn,N,loop=CL[nm];l=[None if b is None else BL[b[0]][b[1]] for b in BND[nm]];BL[nm]=sim(fn,N,loop,*l,nm)
for nm in ORDER:
    fn,N,loop=CL[nm];ac=bpy.data.actions.new(nm);ac.use_fake_user=True;rg.animation_data.action=ac;prev={};mn=9;mb=9
    for f in range(N+1):
        Q,X=solve(fn(f),BL[nm][f]);pose={b:m4(X[b],Q[b])@M(REST[b].to_3x3()).to_4x4() for b in X};fr=fx(nm,f)
        g=min((X[b]+Q[b].apply(co[dm==b]-H[b]))[:,2].min() for b in('Ball','Forearm.L','Forearm.R'))-X['Root'][2];mn=min(mn,g)
        for b in ORD:
            pb=rg.pose.bones[b]
            if b in fr:p,q,s=fr[b];bas=REST[b].inverted()@REST['Root']@pose['Root'].inverted()@(m4(p,q)@M(REST[b].to_3x3()).to_4x4())
            else:pr=PAR[b];bas=REST[b].inverted()@pose[b] if not pr else (pose[pr]@REST[pr].inverted()@REST[b]).inverted()@pose[b];s=(1,1,1)
            l,qq,_=bas.decompose()
            if b in prev and prev[b].dot(qq)<0:qq=-qq
            prev[b]=qq.copy();pb.rotation_mode='QUATERNION';pb.location=l;pb.rotation_quaternion=qq;pb.scale=s
            for c in('location','rotation_quaternion','scale'):pb.keyframe_insert(c,frame=f)
    print(nm,N,'menor altura',round(mn,3),'bola',BL[nm].min(0).round(1),BL[nm].max(0).round(1))
for ac in bpy.data.actions:
    for ly in ac.layers:
        for s in ly.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
for im in list(bpy.data.images):
    if im.name in('x_cor','x_metal','x_normal'):
        p=OUT+'_'+im.name+'.jpg';im.file_format='JPEG';im.filepath_raw=p;im.save(quality=90);im.source='FILE';im.reload();im.pack()
rg.animation_data.action=bpy.data.actions['Idle'];sc.frame_start=0;sc.frame_end=90;sc.frame_set(0)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=OUT+'.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_image_format='AUTO',export_def_bones=False,export_optimize_animation_size=True)
print('acoes',[a.name for a in bpy.data.actions])
