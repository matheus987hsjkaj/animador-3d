# vistas ortograficas com grade: python orto.py arq.blend saida.jpg 'json [{e:"x|-x|y|-y|z|-z",c:[x,y,z],s:largura}]' W cols
import bpy,sys,json,os,numpy as np
from mathutils import Vector
F,OUT,L,W,C=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.open_mainfile(filepath=F);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=False;sc.cycles.max_bounces=1;sc.render.resolution_x=sc.render.resolution_y=W;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.9,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.8
for o in bpy.data.objects:
    if o.type=='ARMATURE' and o.animation_data:o.animation_data.action=None
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.type='ORTHO';sc.collection.objects.link(cam);sc.camera=cam
from PIL import Image,ImageDraw
ims=[]
D={'x':((1,0,0),1,2),'-x':((-1,0,0),1,2),'y':((0,1,0),0,2),'-y':((0,-1,0),0,2),'z':((0,0,1),0,1),'-z':((0,0,-1),0,1)}
for i,q in enumerate(L):
    d,a,b=D[q['e']];c=Vector(q['c']);cam.location=c+Vector(d)*2;cam.data.clip_start=2-q.get('n',2);cam.data.clip_end=2+q.get('f',2);cam.data.ortho_scale=q['s'];r=Vector(d).to_track_quat('Z','Y' ).to_euler()
    cam.rotation_euler=(cam.location-c).to_track_quat('Z','Y').to_euler();sc.render.filepath=OUT+f'.{i}.png';bpy.ops.render.render(write_still=True);bpy.context.view_layer.update()
    im=Image.open(OUT+f'.{i}.png').convert('RGB');dr=ImageDraw.Draw(im);M=cam.matrix_world.inverted();st=q.get('g',.05)
    for ax,ot in((a,b),(b,a)):
        for k in range(int(np.floor((c[ax]-q['s']/2)/st)),int(np.ceil((c[ax]+q['s']/2)/st))+1):
            v=k*st;p=c.copy();p[ax]=v;u=M@p;X=(u.x/q['s']+.5)*W;Y=(.5-u.y/q['s'])*W;big=k%2==0
            p2=p.copy();p2[ot]+=1;u2=M@p2;col=(255,60,60) if ax==a else (40,120,255)
            if abs(u2.x-u.x)<1e-6:dr.line([(X,0),(X,W)],fill=col,width=1);big and dr.text((X+2,2),f'{"xyz"[ax]}{v:.2f}',fill=(200,0,0))
            else:dr.line([(0,Y),(W,Y)],fill=col,width=1);big and dr.text((2,Y+1),f'{"xyz"[ax]}{v:.2f}',fill=(0,0,200))
    ims.append(im);os.remove(OUT+f'.{i}.png')
R=-(-len(ims)//C);S=Image.new('RGB',(W*C,W*R))
for i,im in enumerate(ims):S.paste(im,(i%C*W,i//C*W))
S.save(OUT,quality=88)
