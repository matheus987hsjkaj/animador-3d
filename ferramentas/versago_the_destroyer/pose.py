# folha de poses soltas: python pose.py saida.jpg '{"nome":{canais}}' [yaws] -> le POSES de um .py
import sys,os,json;os.environ['SEMFX']='1';OUTJ,ARQ=sys.argv[1:3];YS=json.loads(sys.argv[3]) if len(sys.argv)>3 else [20,100];sys.argv=['x','/tmp/z']
exec(open('/root/w/anim_versago.py').read().split("def prepara()")[0]);exec(open(ARQ).read())
rg.animation_data_clear();REST={b.name:b.matrix_local.copy() for b in rg.data.bones};bpy.ops.mesh.primitive_plane_add(size=.8,location=(0,0,-.002))
import subprocess
ims=[]
from PIL import Image,ImageDraw
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;W_,H_=470,470;sc.render.resolution_x=W_;sc.render.resolution_y=H_;sc.view_settings.view_transform='Standard';sc.render.use_persistent_data=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.66,.75,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.2
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.4;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
for nm,P in POSES.items():
    P={k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**P}.items()};err.clear();Q,X,S=solve(P,0,60);print(nm,{k:round(float(v),3) for k,v in err.items() if v>.004})
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    for b in rg.data.bones:rg.pose.bones[b.name].matrix=m4(X[b.name],Q[b.name])@REST[b.name].to_3x3().to_4x4();bpy.context.view_layer.update()
    for y in YS:
        y_=np.radians(y);t=Vector((0,-.05,.5));cam.location=t+Vector((np.sin(y_)*3.1,-np.cos(y_)*3.1,.5));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/_p.png';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/_p.png').convert('RGB');ImageDraw.Draw(im).text((5,5),f'{nm} y{y}',fill='white');ims.append(im)
C=len(YS)*max(1,6//len(YS)) if len(ims)>4 else len(ims);S_=Image.new('RGB',(W_*C,H_*-(-len(ims)//C)))
for i,im in enumerate(ims):S_.paste(im,(i%C*W_,i//C*H_))
S_.save(OUTJ,quality=88)
