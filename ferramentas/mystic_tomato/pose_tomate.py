# poses soltas para ver se a pele aguenta: python pose_tomate.py saida.jpg 'json [{p:{osso:[rx,ry,rz,dx,dy,dz]},y,u,d,t}]' cols
import bpy,sys,json,numpy as np,os
from mathutils import Matrix,Euler,Vector
OUT,L,C=sys.argv[1],json.loads(sys.argv[2]),int(sys.argv[3]);bpy.ops.wm.open_mainfile(filepath='tomate/rig.blend');sc=bpy.context.scene;rg=bpy.data.objects['Mystic_Tomato_Rig']
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.render.resolution_x=520;sc.render.resolution_y=520;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.5;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
from PIL import Image
im=[]
for i,q in enumerate(L):
    for b in rg.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    for k in [b.name for b in rg.pose.bones if b.name in q['p']]:
        pb=rg.pose.bones[k];e=q['p'][k]+[0]*6;M=pb.matrix.copy();h=M.translation.copy();pb.matrix=Matrix.Translation(h+Vector(e[3:6]))@Euler([np.radians(v) for v in e[:3]],'XYZ').to_matrix().to_4x4()@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
    y=np.radians(q['y']);d=q.get('d',2.1);t=Vector(q.get('t',(0,0,.45)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.15)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();p=OUT+f'.{i}.png';sc.render.filepath=p;bpy.ops.render.render(write_still=True);im.append(Image.open(p).convert('RGB'));os.remove(p)
o=Image.new('RGB',(520*C,520*-(-len(im)//C)))
for i,a in enumerate(im):o.paste(a,(i%C*520,i//C*520))
o.save(OUT,quality=90)
