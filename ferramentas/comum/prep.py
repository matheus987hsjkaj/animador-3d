# limpa e reduz: python prep.py in.glb pasta tris nome
import bpy,sys,numpy as np,bmesh
SRC,D,TR,NM=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC)
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));rg=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<60:kill+=c
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free()
if len(o.data.polygons)>TR:
    md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
for p in o.data.polygons:p.use_smooth=True
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024)
    im.pack()
o.name=o.data.name=NM;me=o.data
co=np.array([v.co for v in me.vertices]);gn=[g.name for g in o.vertex_groups];W=np.zeros((len(co),len(gn)))
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
# cor por vertice
im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];w,h=im.size;px=np.array(im.pixels[:]).reshape(h,w,4);col=np.zeros((len(co),3));c=np.zeros(len(co));uv=me.uv_layers.active.data
for p in me.polygons:
    us=np.array([uv[l].uv[:] for l in p.loop_indices]);ct=us.mean(0)
    for l,u in zip(p.loop_indices,us):q=u*.8+ct*.2;v=me.loops[l].vertex_index;col[v]+=px[int(q[1]*h)%h,int(q[0]*w)%w,:3];c[v]+=1
col/=np.maximum(c,1)[:,None]
np.savez(D+'/d.npz',co=co,W=W,names=gn,col=col,E=np.array([e.vertices[:] for e in me.edges]),F=np.array([p.vertices[:] for p in me.polygons]))
bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend');print(NM,len(co),len(me.polygons))
