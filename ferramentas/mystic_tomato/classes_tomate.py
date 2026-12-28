# Mystic Tomato: gira para a frente = -y, solda, separa as partes por cor. python classes_tomate.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='tomate/bruto.blend');o=[x for x in bpy.data.objects if x.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
im=[i for i in bpy.data.images if i.size[0]][0];im.name='Tomate_BaseColor';im.scale(1024,1024);im.pack()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces)
for v in bm.verts:x,y,z=v.co;v.co=(y,-x,z+.489)
bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
m=o.data.materials[0];m.name='Tomate_Corpo';nt=m.node_tree;b=nt.nodes['Principled BSDF']
for l in list(b.inputs['Normal'].links):nt.nodes.remove(l.from_node)
print('material',{k:(round(b.inputs[k].default_value,3)) for k in('Roughness','Metallic','Specular IOR Level')})
o.name=o.data.name='Mystic_Tomato';co,E=arr(o);col=color(o);F=np.array([p.vertices[:] for p in o.data.polygons])
np.savez('tomate/d.npz',co=co,col=col,E=E,F=F);bpy.ops.wm.save_as_mainfile(filepath='tomate/a0.blend')
