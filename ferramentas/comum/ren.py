# render de conferencia: python ren.py arquivo(.glb|.blend) saida.jpg W H 'json lista' ; item: {a:acao,f:quadro,y:yaw,d:dist,t:[x,y,z],u:altura,n:rotulo}
import bpy,sys,json,os,numpy as np
from mathutils import Vector
SRC,OUT,W,H,L=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),json.loads(sys.argv[5]);COLS=int(sys.argv[6]) if len(sys.argv)>6 else 6
ENG=os.environ.get('ENG','CYCLES')
if SRC.endswith('.glb'):bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC)
else:bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;sc.render.engine=ENG;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='PNG'
if ENG=='CYCLES':sc.cycles.samples=int(os.environ.get('S','6'));sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.cycles.transparent_max_bounces=24;sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('T','4'));sc.render.use_persistent_data=True
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.0
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.5;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
def plane(sx,sy,z,c):
    me=bpy.data.meshes.new('p');me.from_pydata([(-sx,-sy,z),(sx,-sy,z),(sx,sy,z),(-sx,sy,z)],[],[(0,1,2,3)]);o=bpy.data.objects.new('p',me);sc.collection.objects.link(o)
    m=bpy.data.materials.new('p');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1;me.materials.append(m)
if os.environ.get('CHAO','1')=='1':plane(.31,.45,-.002,(.2,.08,.03));plane(6,6,-.004,(.035,.045,.075))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.sensor_fit='VERTICAL';cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
rg=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for x in bpy.data.objects:
    if x.type=='EMPTY' or 'Icosphere' in x.name:x.hide_render=True
ims=[]
for i,q in enumerate(L):
    if q.get('a'):
        ac=bpy.data.actions[q['a']];rg.animation_data_create()
        for t in rg.animation_data.nla_tracks:t.mute=True
        rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0]
    elif rg.animation_data:rg.animation_data.action=None
    sc.frame_set(int(q.get('f',0)))
    if q.get('p') is not None:
        from mathutils import Euler,Matrix
        for b in rg.pose.bones:b.matrix_basis.identity()
        bpy.context.view_layer.update()
        for k in [b.name for b in rg.pose.bones if b.name in q['p']]:
            pb=rg.pose.bones[k];e=q['p'][k];M=pb.matrix.copy();h=M.translation.copy();R=Euler([np.radians(v) for v in e],'XYZ').to_matrix().to_4x4();pb.matrix=Matrix.Translation(h)@R@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
    y=np.radians(q.get('y',0));d=q.get('d',2.9);t=Vector(q.get('t',(0,0,.5)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.45)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    p=f'{OUT}.{i:03d}.png';sc.render.filepath=p;bpy.ops.render.render(write_still=True);ims.append((p,q))
from PIL import Image,ImageDraw
if os.environ.get('SEQ'):sys.exit()
R=-(-len(ims)//COLS);S=Image.new('RGB',(W*min(COLS,len(ims)),H*R))
for i,(p,q) in enumerate(ims):
    im=Image.open(p).convert('RGB');ImageDraw.Draw(im).text((6,4),str(q.get('n') or f"{q.get('a','')} q{q.get('f','')} y{q.get('y',0)}"),fill='white');S.paste(im,(i%COLS*W,i//COLS*H));os.remove(p)
S.save(OUT,quality=88)
