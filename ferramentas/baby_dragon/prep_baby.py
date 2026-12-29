# Baby Dragon: le o .fbx do Tripo, vira de frente (-Y), tira graos soltos, reduz e junta rugosidade+metal. uso: python prep_baby.py in/baby.fbx baby/prep.blend
import bpy,sys,bmesh,numpy as np
SRC,OUT=sys.argv[1:3];TR=28800;OX,OY=0.,-.105
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC)
o=[x for x in bpy.data.objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<100:kill+=c
print('graos soltos (vertices)',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS')
print('arestas de borda',sum(e.is_boundary for e in bm.edges));bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=60);print('depois',sum(e.is_boundary for e in bm.edges))
bmesh.ops.triangulate(bm,faces=bm.faces);z0=min(v.co.z for v in bm.verts)
for v in bm.verts:x,y,z=v.co;v.co=(y-OX,-x-OY,z-z0)
bm.to_mesh(me);bm.free();print('triangulos',len(me.polygons))
# rosto e boca perdem menos triangulos
g=o.vertex_groups.new(name='p')
for v in me.vertices:x,y,z=v.co;g.add([v.index],.35 if y<-.05 and z>.57 and abs(x)<.16 else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';md.vertex_group_factor=1.
bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear()
for p in me.polygons:p.use_smooth=True
# material: cor, normal e um so mapa com rugosidade (verde) e metal (azul)
m=me.materials[0];m.name='BabyDragon';nt=m.node_tree;b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];T={}
for k in('Base Color','Roughness','Metallic'):T[k]=b.inputs[k].links[0].from_node
T['Normal']=b.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node
def px(im):
    im.scale(1024,1024);q=np.empty(1024*1024*4,np.float32);im.pixels.foreach_get(q);return q.reshape(1024,1024,4)
r,mt=px(T['Roughness'].image),px(T['Metallic'].image);q=np.ones((1024,1024,4),np.float32);q[...,1]=r[...,0];q[...,2]=mt[...,0]
im=bpy.data.images.new('BabyDragon_ORM',1024,1024);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(q.ravel());im.pack()
px(T['Base Color'].image);T['Base Color'].image.name='BabyDragon_BaseColor';T['Base Color'].image.pack();px(T['Normal'].image);T['Normal'].image.name='BabyDragon_Normal';T['Normal'].image.pack()
T['Roughness'].image=im;nt.nodes.remove(T['Metallic']);s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(T['Roughness'].outputs['Color'],s.inputs[0]);nt.links.new(s.outputs[1],b.inputs['Roughness']);nt.links.new(s.outputs[2],b.inputs['Metallic'])
print('rugosidade media',r[...,0].mean(),'metal medio',mt[...,0].mean());o.name=me.name='Baby_Dragon';bpy.ops.outliner.orphans_purge(do_recursive=True)
co=np.array([v.co for v in me.vertices]);print('final',len(co),'v',len(me.polygons),'t caixa',co.min(0).round(3),co.max(0).round(3));bpy.ops.wm.save_as_mainfile(filepath=OUT)
