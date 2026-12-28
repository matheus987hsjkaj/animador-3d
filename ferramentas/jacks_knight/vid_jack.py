# quadros da previa a partir do proprio .glb exportado: python vid.py arquivo.glb pasta parte total [W]
import bpy,sys,os,numpy as np
from mathutils import Vector
F,D,K,TT=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);W=int(sys.argv[5]) if len(sys.argv)>5 else 640;os.makedirs(D,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=F);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.render.resolution_x=sc.render.resolution_y=W;sc.cycles.samples=int(os.environ.get('S','5'));sc.cycles.use_denoising=bool(int(os.environ.get('DN','1')));sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=2;sc.cycles.transparent_max_bounces=24;sc.render.threads_mode='FIXED';sc.render.threads=1;sc.render.use_persistent_data=True;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];bg.inputs[0].default_value=(.80,.86,1,1);bg.inputs[1].default_value=1.25
b2=nt.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(.030,.038,.065,1);lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);nt.links.new(bg.outputs[0],mx.inputs[1]);nt.links.new(b2.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
for e,r in((3.6,(.75,.2,.45)),(1.2,(1.0,0,-1.9))):
    s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=e;s.rotation_euler=r;s.data.angle=.0;sc.collection.objects.link(s)
def plane(sx,sy,z,c):
    me=bpy.data.meshes.new('p');me.from_pydata([(-sx,-sy,z),(sx,-sy,z),(sx,sy,z),(-sx,sy,z)],[],[(0,1,2,3)]);o=bpy.data.objects.new('p',me);sc.collection.objects.link(o);m=bpy.data.materials.new('p');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1;me.materials.append(m)
plane(.31,.45,-.002,(.22,.10,.04));plane(9,9,-.004,(.030,.038,.062))
rg=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for x in bpy.data.objects:
    if 'Icosphere' in x.name or x.type=='EMPTY':x.hide_render=True
    if x.name.startswith(('FX_','Shield')):x.visible_shadow=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.angle=np.radians(28);cam.data.clip_start=.01;sc.collection.objects.link(cam);sc.camera=cam
def vista(y,d,t,u):
    y=np.radians(y);t=Vector(t);cam.location=t+Vector((np.sin(y)*d,-np.cos(y)*d,u));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
L=[('Summon',1),('Idle',1),('Attack',1),('Damage',1),('Defense',1),('Defense_Idle',1),('Destroy',1)];q=[]
for c,_ in L:
    N=int(round(bpy.data.actions[c].frame_range[1]));q+=[(c,f,N) for f in range(N+1)]
import time;t0=time.time()
for i,(c,f,N) in enumerate(q):
    if i%TT!=K:continue
    p=f'{D}/{c}_{f:03d}.jpg'
    if os.path.exists(p):continue
    ac=bpy.data.actions[c]
    for t in rg.animation_data.nla_tracks:t.mute=True
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];sc.frame_set(f)
    k=0.
    if c=='Attack':k=float(np.interp(f,[0,14,24,N-20,N-2],[0,0,1,1,0]));k=k*k*(3-2*k)
    vista(26+30*k,{'Summon':3.8,'Attack':3.9}.get(c,3.3)+1.7*k,(0,-1.28*k,{'Summon':.60,'Attack':.62-.06*k}.get(c,.48)),.55);sc.render.filepath=p;bpy.ops.render.render(write_still=True)
    if os.environ.get('MAXF') and i//TT>=int(os.environ['MAXF']):break
    print('T',c,f,round(time.time()-t0,1),flush=True)
