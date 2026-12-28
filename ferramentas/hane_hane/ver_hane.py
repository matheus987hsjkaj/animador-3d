# vistas da textura: python ver0.py arquivo.blend saida.jpg 'json [{y,u,d,t}]' cols [W]
import bpy,sys,json,numpy as np,os
from mathutils import Vector
from PIL import Image
F,OUT,L,C=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),int(sys.argv[4]);W=int(sys.argv[5]) if len(sys.argv)>5 else 520
bpy.ops.wm.open_mainfile(filepath=F);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.render.resolution_x=sc.render.resolution_y=W;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.75,.8,.9,1);b.inputs[1].default_value=1.1
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.5;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam;im=[]
for i,q in enumerate(L):
    y=np.radians(q['y']);d=q.get('d',2.3);t=Vector(q.get('t',(0,0,.45)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.15)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();p=OUT+f'.{i}.png';sc.render.filepath=p;bpy.ops.render.render(write_still=True);im.append(Image.open(p).convert('RGB'));os.remove(p)
o=Image.new('RGB',(W*C,W*-(-len(im)//C)))
for i,a in enumerate(im):o.paste(a,(i%C*W,i//C*W))
o.save(OUT,quality=90)
