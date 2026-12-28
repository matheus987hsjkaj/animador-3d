# Hane-Hane: gira para a frente = -y, solda, textura 1024, mede as pecas. python classes_hane.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='hane/bruto.blend');o=[x for x in bpy.data.objects if x.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
im=[i for i in bpy.data.images if i.size[0]][0];im.name='Hane_BaseColor';im.scale(1024,1024);im.pack()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces)
for v in bm.verts:x,y,z=v.co;v.co=(y,-x,z)
bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
m=o.data.materials[0];m.name='Hane_Corpo';b=m.node_tree.nodes['Principled BSDF']
for l in list(b.inputs['Normal'].links):m.node_tree.nodes.remove(l.from_node)
print('material',{k:round(b.inputs[k].default_value,3) for k in('Roughness','Metallic','Specular IOR Level')})
o.name=o.data.name='Hane_Hane';co,E=arr(o);col=color(o);F=np.array([p.vertices[:] for p in o.data.polygons]);print('v',len(co),'t',len(F),co.min(0).round(3),co.max(0).round(3))
l=comps(E,np.ones(len(co),bool));u,c=np.unique(l,return_counts=True)
for k in u[np.argsort(-c)]:q=l==k;print('peca',k,q.sum(),co[q].min(0).round(3),co[q].max(0).round(3),'cor',col[q].mean(0).round(2))
bm=bmesh.new();bm.from_mesh(o.data);print('bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges))
np.savez('hane/d.npz',co=co,col=col,E=E,F=F);bpy.ops.wm.save_as_mainfile(filepath='hane/a0.blend')
