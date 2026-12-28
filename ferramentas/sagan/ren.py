# render rapido (EEVEE): blender -b -P ren.py -- arquivo prefixo larg alt 'json' ; item {a,f,y,d,t,u,p:{osso:[x,y,z]}}
import bpy,sys,json,os,numpy as np
from mathutils import Vector,Euler,Matrix
a=sys.argv[sys.argv.index('--')+1:];SRC,OUT,W,H=a[0],a[1],int(a[2]),int(a[3]);L=json.load(open(a[4]))
if SRC.endswith('.glb'):bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=SRC)
else:bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=W;sc.render.resolution_y=H;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');n.inputs[0].default_value=(.45,.5,.6,1)
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.4;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
def plane(sx,sy,z,c):
    me=bpy.data.meshes.new('p');me.from_pydata([(-sx,-sy,z),(sx,-sy,z),(sx,sy,z),(-sx,sy,z)],[],[(0,1,2,3)]);o=bpy.data.objects.new('p',me);sc.collection.objects.link(o)
    m=bpy.data.materials.new('p');m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=1;me.materials.append(m)
if os.environ.get('CHAO','1')=='1':plane(.31,.45,-.002,(.2,.08,.03));plane(6,6,-.004,(.035,.045,.075))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.sensor_fit='VERTICAL';cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
rg=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for x in bpy.data.objects:
    if x.type=='EMPTY' or 'Icosphere' in x.name:x.hide_render=True
for i,q in enumerate(L):
    if q.get('a'):
        ac=bpy.data.actions[q['a']];rg.animation_data_create()
        for t in rg.animation_data.nla_tracks:t.mute=True
        rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0]
    f=q.get('f',0);sc.frame_set(int(f),subframe=f-int(f))
    if q.get('p') is not None:
        if rg.animation_data:rg.animation_data.action=None
        for b in rg.pose.bones:b.matrix_basis.identity()
        bpy.context.view_layer.update()
        for k in [b.name for b in rg.pose.bones if b.name in q['p']]:
            pb=rg.pose.bones[k];M=pb.matrix.copy();h=M.translation.copy();pb.matrix=Matrix.Translation(h)@Euler([np.radians(v) for v in q['p'][k]],'XYZ').to_matrix().to_4x4()@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
    y=np.radians(q.get('y',0));d=q.get('d',2.4);t=Vector(q.get('t',(0,0,.42)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.3)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.abspath(f'{OUT}_{i:03d}.jpg');bpy.ops.render.render(write_still=True)
