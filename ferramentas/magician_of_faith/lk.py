# vistas ampliadas do repouso: python lk.py blend saida.jpg 'json [{y,p,t,s}]' W H cols
import bpy,sys,json,math,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);L=json.loads(sys.argv[3]);W,H,C=map(int,sys.argv[4:7])
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=W;s.render.resolution_y=H;s.view_settings.view_transform='Standard';s.cycles.max_bounces=2;s.render.threads_mode='FIXED';s.render.threads=4;s.render.use_persistent_data=True
s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1.1
c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;ims=[]
from PIL import Image
for i,q in enumerate(L):
    t=Vector(q['t']);y=math.radians(q.get('y',0));p=math.radians(q.get('p',0));v=Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))
    co.location=t+v*2;co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.ortho_scale=q['s'];s.render.filepath=f'/tmp/lk{i}.png';bpy.ops.render.render(write_still=True);ims.append(Image.open(f'/tmp/lk{i}.png').convert('RGB'))
o=Image.new('RGB',(W*C,H*-(-len(ims)//C)))
for i,m in enumerate(ims):o.paste(m,(i%C*W,i//C*H))
o.save(sys.argv[2],quality=90)
