# vistas rapidas ortograficas (workbench): vis.py arq.blend saida.jpg W H cols 'lista [yaw,pitch,escala,tx,ty,tz]' [TEXTURE|VERTEX|wire]
import bpy,sys,numpy as np,json,os
from mathutils import Vector
SRC,OUT,W,H,C,L=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),json.loads(sys.argv[6]);MO=sys.argv[7] if len(sys.argv)>7 else 'TEXTURE'
bpy.ops.wm.open_mainfile(filepath=SRC);sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE' if MO=='wire' else MO;sh.show_cavity=MO=='VERTEX';sc.display.render_aa='8'
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.color=(.35,.38,.42)
if MO=='wire':
    for o in list(bpy.data.objects):
        if o.type=='MESH':
            q=o.copy();q.data=o.data.copy();sc.collection.objects.link(q);q.data.materials.clear();m=q.modifiers.new('w','WIREFRAME');m.thickness=.0006;m.use_replace=True
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.sensor_fit='VERTICAL';cam.data.type='ORTHO';sc.collection.objects.link(cam);sc.camera=cam
from PIL import Image,ImageDraw
S=Image.new('RGB',(W*C,H*-(-len(L)//C)))
for i,q in enumerate(L):
    y,p=np.radians(q[0]),np.radians(q[1]);t=Vector(q[3:6]);d=Vector((np.sin(y)*np.cos(p),-np.cos(y)*np.cos(p),np.sin(p)));cam.location=t+d*3;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=q[2]
    sc.render.filepath=OUT+'.png';bpy.ops.render.render(write_still=True);im=Image.open(OUT+'.png').convert('RGB');ImageDraw.Draw(im).text((5,3),str(q),fill='white');S.paste(im,(i%C*W,i//C*H))
os.remove(OUT+'.png');S.save(OUT,quality=90)
