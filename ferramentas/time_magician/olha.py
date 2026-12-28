# python olha.py arq.blend saida.jpg W H 'json [{y,u,d,t}]' cols   (sem esqueleto)
import bpy,sys,json,os,numpy as np
from mathutils import Vector
S,OUT,W,H,L,C=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),json.loads(sys.argv[5]),int(sys.argv[6])
bpy.ops.wm.open_mainfile(filepath=S);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.view_settings.view_transform='Standard';sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=4
if os.environ.get('COR'):
    for m in bpy.data.materials:
        if m.node_tree:
            b=m.node_tree.nodes.get('Principled BSDF')
            for k in('Metallic','Roughness'):
                for l in list(b.inputs[k].links):m.node_tree.links.remove(l)
            b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.8
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.5;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.sensor_fit='VERTICAL';cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
from PIL import Image,ImageDraw
im=[]
for i,q in enumerate(L):
    y=np.radians(q['y']);d=q.get('d',2.3);t=Vector(q.get('t',(0,0,.46)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.1)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();p=OUT+f'.{i}.png';sc.render.filepath=p;bpy.ops.render.render(write_still=True);a=Image.open(p).convert('RGB');ImageDraw.Draw(a).text((5,5),f"y{q['y']} u{q.get('u',.1)}",fill='black');im.append(a);os.remove(p)
o=Image.new('RGB',(W*C,H*-(-len(im)//C)))
for i,a in enumerate(im):o.paste(a,(i%C*W,i//C*H))
o.save(OUT,quality=90)
