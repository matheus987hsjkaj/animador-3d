# Darkfire Soldier: FBX do Tripo -> malha limpa, ~30 mil triangulos, frente em -y, pes no z=0. uso: python prep_dfs.py in/dfs.fbx
import bpy,sys,os,numpy as np,bmesh
from mathutils import Matrix
TR=int(os.environ.get('TR','29400'));D='/root/w/dfs'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.fbx_import(filepath=sys.argv[1])
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.mesh.customdata_custom_splitnormals_clear()
o.data.transform(Matrix.Rotation(-np.pi/2,4,'Z')@o.matrix_world);o.matrix_world=Matrix.Identity(4)
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.triangulate(bm,faces=bm.faces)
seen=set();q=[]
for v0 in bm.verts:
    if v0 in seen:continue
    st=[v0];seen.add(v0);c=[]
    while st:
        v=st.pop();c.append(v)
        for e in v.link_edges:
            w=e.other_vert(v)
            if w not in seen:seen.add(w);st.append(w)
    q.append(c)
q.sort(key=len,reverse=True)
for c in q:p=np.array([v.co for v in c]);print('peca',len(c),p.min(0).round(3),p.max(0).round(3))
bmesh.ops.delete(bm,geom=[v for c in q[2:] for v in c],context='VERTS')   # lasca solta de 25 vertices
bm.to_mesh(o.data);bm.free()
co=np.array([v.co for v in o.data.vertices]);pe=co[co[:,2]<co[:,2].min()+.05];print('pes',pe.min(0).round(3),pe.max(0).round(3))
d=np.array([float(os.environ.get('DX','.0425')),float(os.environ.get('DY','-.110')),-co[:,2].min()]);print('desloca',d)
o.data.transform(Matrix.Translation(d.tolist()))
# rosto e lamina ficam de fora da reducao, para nao amassar
co=np.array([v.co for v in o.data.vertices]);x,y,z=co.T;pr=(z>.79)&(abs(x)<.055)&(y<-.02)|(x>.13)&(z<.40)&(y<.02)&(y-(-.02)<(z-.30)*.9+.06)
vg=o.vertex_groups.new(name='reduz');vg.add([int(i) for i in np.where(~pr)[0]],1.,'REPLACE');print('protegidos',int(pr.sum()))
md=o.modifiers.new('d','DECIMATE');md.vertex_group='reduz';md.vertex_group_factor=1000.;md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
for p in o.data.polygons:p.use_smooth=True
o.name=o.data.name='Darkfire_Soldier';m=o.data.materials[0];m.name='Darkfire_Soldier'
# a unica textura que veio e a cor (4096): reduz para 1024, em jpg
from PIL import Image as PI
im=[i for i in bpy.data.images if i.size[0]>100][0];S=im.size[0];a=np.empty(S*S*4,np.float32);im.pixels.foreach_get(a);a=(np.clip(a.reshape(S,S,4)[::-1,:,:3],0,1)*255+.5).astype(np.uint8)
T=int(os.environ.get('TX','1024'));PI.fromarray(a).resize((T,T),PI.LANCZOS).save(D+'/cor.jpg',quality=94);n=bpy.data.images.load(D+'/cor.jpg');n.name='BaseColor';n.pack()
b=[k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED'][0];print('material original: aspereza',b.inputs['Roughness'].default_value,'metal',b.inputs['Metallic'].default_value,'especular',b.inputs['Specular IOR Level'].default_value)
for k in m.node_tree.nodes:
    if k.type=='TEX_IMAGE':k.image=n
bpy.data.images.remove(im);co=np.array([v.co for v in o.data.vertices]);print('saida',len(co),len(o.data.polygons),co.min(0).round(3),co.max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend')
