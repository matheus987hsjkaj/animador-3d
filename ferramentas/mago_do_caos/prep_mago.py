# Mago do Caos (.fbx sem esqueleto) -> a.blend: frente em -Y, pes em Z=0, ~28 mil triangulos, textura menor. uso: python prep_mago.py mago.fbx pasta
import bpy,bmesh,sys,numpy as np
from mathutils import Matrix
SRC,D=sys.argv[1:3];TR=27500
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC)
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
o.data.transform(Matrix.Translation((0,0,.477))@Matrix.Rotation(-np.pi/2,4,'Z')@o.matrix_world);o.matrix_world=Matrix.Identity(4)
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
for p in o.data.polygons:p.use_smooth=True
for im in bpy.data.images:
    if im.size[0]:im.name='BaseColor';im.scale(2048,2048);im.pack()
m=o.data.materials[0];m.name='Mago_do_Caos';o.name=o.data.name='Mago_do_Caos'
b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];print({k:b.inputs[k].default_value for k in('Metallic','Roughness','Alpha')},[(l.from_node.name,l.to_socket.name) for l in m.node_tree.links])
bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend');print(len(o.data.vertices),len(o.data.polygons))
