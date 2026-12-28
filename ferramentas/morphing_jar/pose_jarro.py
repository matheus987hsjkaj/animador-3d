# poses soltas pelos canais do anim: python pose_jarro.py saida.jpg 'lista python [{p:dict(canais),y,u,d,t}]' cols
import os,sys;_a=sys.argv;sys.argv=['x'];os.environ['POSE']='1'
try:exec(open('/root/w/anim_jarro.py').read())
except SystemExit:pass
D=dict;OUTJ,L,C=_a[1],eval(_a[2]),int(_a[3]);W_=int(os.environ.get('W','460'))
o.modifiers.clear();o.parent=None;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.max_bounces=2;sc.render.resolution_x=W_;sc.render.resolution_y=W_;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=2.5;s.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
from PIL import Image,ImageDraw
im=[]
for i,q in enumerate(L):
    P={k:np.atleast_1d(A(v,float)) for k,v in {**BASE,**q['p']}.items()};p=pele(*filhos(*solve(P)));o.data.vertices.foreach_set('co',p.ravel());o.data.update()
    y=np.radians(q.get('y',20));d=q.get('d',2.0);t=Vector(q.get('t',(0,0,.3)));cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,q.get('u',.5)));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();f=OUTJ+f'.{i}.png';sc.render.filepath=f;bpy.ops.render.render(write_still=True);a=Image.open(f).convert('RGB');ImageDraw.Draw(a).text((5,5),str(q['p'])[:90],fill='black');im.append(a);os.remove(f)
j=Image.new('RGB',(W_*C,W_*-(-len(im)//C)))
for i,a in enumerate(im):j.paste(a,(i%C*W_,i//C*W_))
j.save(OUTJ,quality=88)
