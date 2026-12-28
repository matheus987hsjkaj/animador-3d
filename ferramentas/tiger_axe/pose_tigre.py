# olha poses soltas: python pose_tigre.py saida.jpg 'json: ["BASE","ATK@34",..]' 'json vistas' W H    -> uma linha por pose, com cruzamentos impressos
exec(open('/root/w/pele_tigre.py').read())
OUTI,LP,VS,WW,HH=_av[1],json.loads(_av[2]),json.loads(_av[3]),int(_av[4]),int(_av[5])
import bpy
from mathutils import Vector
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=False;sc.cycles.max_bounces=1;sc.render.resolution_x=WW;sc.render.resolution_y=HH;sc.view_settings.view_transform='Standard';sc.render.use_persistent_data=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
s_=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s_.data.energy=2;s_.rotation_euler=(.7,.25,.35);sc.collection.objects.link(s_)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));cam.data.type='ORTHO';cam.data.clip_start=.001;sc.collection.objects.link(cam);sc.camera=cam
me=bpy.data.meshes.new('chao');me.from_pydata([(-3,-3,-.002),(3,-3,-.002),(3,3,-.002),(-3,3,-.002)],[],[(0,1,2,3)]);c_=bpy.data.objects.new('chao',me);sc.collection.objects.link(c_)
o.modifiers.clear();o.parent=None
from PIL import Image,ImageDraw
Sx=Image.new('RGB',(WW*len(VS),HH*len(LP)))
for i,nme in enumerate(LP):
    err.clear();sec=None
    if '@' in nme:c,f=nme.split('@');P=globals()[c](float(f))
    else:P={**BASE,**globals()[nme]}
    p=pele(P);c=cruz(p);print(nme,{k:round(float(v),3) for k,v in err.items() if v>.004},'|',{'-'.join(PRS[j]):int(c[j]-C0_[j]) for j in np.argsort(-(c-C0_)) if c[j]-C0_[j]>8},'zmin',p[:,2].min().round(3),flush=True)
    o.data.vertices.foreach_set('co',p.ravel());o.data.update()
    for j,q in enumerate(VS):
        y,pt=np.radians(q.get('y',0)),np.radians(q.get('p',8));t=Vector(q.get('t',(0,0,.5)));d=Vector((np.sin(y)*np.cos(pt),-np.cos(y)*np.cos(pt),np.sin(pt)));cam.location=t+d*4;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=q.get('s',1.35)
        f=OUTI+'.t.png';sc.render.filepath=f;bpy.ops.render.render(write_still=True);im=Image.open(f).convert('RGB');ImageDraw.Draw(im).text((5,4),nme+' y%s'%q.get('y',0),fill='red');Sx.paste(im,(j*WW,i*HH))
os.remove(f);Sx.save(OUTI,quality=88)
