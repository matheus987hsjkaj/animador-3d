import bpy,sys,numpy as np
S=__import__('sys').argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=S+'/v2/m/b.glb')
import bmesh
for o in bpy.data.objects:print(o.name,o.type,o.matrix_world.to_translation(),o.matrix_world.to_scale())
rg=bpy.data.objects['Armature'];o=[x for x in bpy.data.objects if x.type=='MESH' and len(x.data.vertices)>1000][0]
for b in rg.data.bones:print(b.name,[round(x,3) for x in rg.matrix_world@b.head_local])
for i in bpy.data.images:print(i.name,i.size[:])
me=o.data
if me.has_custom_normals:
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bm.to_mesh(me)
print('bordas',sum(e.is_boundary for e in bm.edges),'nao-manifold',sum(not e.is_manifold for e in bm.edges));bm.free()
n=len(me.vertices);nm=[g.name for g in o.vertex_groups];W=np.zeros((n,len(nm)),np.float32)
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
co=np.array([o.matrix_world@v.co for v in me.vertices]);E=np.array([e.vertices[:] for e in me.edges]);F=np.array([p.vertices[:] for p in me.polygons])
np.savez(S+'/w/d.npz',co=co,W=W,names=nm,F=F,E=E)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
k,l=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),False);s=np.bincount(l);print('verts',n,'ilhas',k,np.sort(s)[::-1][:60])
for i in np.argsort(-s)[:12]:m=l==i;print(s[i],co[m].min(0).round(3),co[m].max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/a.blend')
