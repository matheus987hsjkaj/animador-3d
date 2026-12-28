import bpy,sys,numpy as np
S=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=S+'/v/m/b.glb')
o=[x for x in bpy.data.objects if x.type=='MESH' and len(x.data.vertices)>1000][0]
for x in list(bpy.data.objects):
    if x is not o and x.type=='MESH':bpy.data.objects.remove(x)
for i in bpy.data.images:print(i.name,i.size[:],i.file_format)
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
import bmesh
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(o.data);bm.free()
print('weld',len(o.data.vertices),len(o.data.polygons))
md=o.modifiers.new('d','DECIMATE');md.ratio=.62;md.use_collapse_triangulate=True
while o.modifiers[0].name!='d':bpy.ops.object.modifier_move_up(modifier='d')
bpy.ops.object.modifier_apply(modifier='d')
for p in o.data.polygons:p.use_smooth=True
me=o.data;print('dec',len(me.vertices),len(me.polygons))
# cor
mat=me.materials[0];bc=[n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'].links[0].from_node
while bc.type!='TEX_IMAGE':bc=[i.links[0].from_node for i in bc.inputs if i.is_linked][0]
im=bc.image;w,h=im.size;px=np.array(im.pixels[:]).reshape(h,w,4)
col=np.zeros((len(me.vertices),3));c=np.zeros(len(me.vertices));uv=me.uv_layers.active.data
for p in me.polygons:
    us=np.array([uv[l].uv[:] for l in p.loop_indices]);ctr=us.mean(0)
    for l,u in zip(p.loop_indices,us):
        q=u*.75+ctr*.25;v=me.loops[l].vertex_index
        col[v]+=px[int(q[1]*h)%h,int(q[0]*w)%w,:3];c[v]+=1
col/=np.maximum(c,1)[:,None]
co=np.array([v.co for v in me.vertices]);names=[g.name for g in o.vertex_groups]
W=np.zeros((len(co),len(names)))
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
E=np.array([e.vertices[:] for e in me.edges])
np.savez(S+'/w/d.npz',co=co,col=col,W=W,names=names,E=E,F=np.array([p.vertices[:] for p in me.polygons]))
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/a.blend')
