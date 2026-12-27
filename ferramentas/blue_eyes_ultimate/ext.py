import bpy,sys,numpy as np,bmesh
S=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=S+'/v/m/b.glb')
o=bpy.data.objects['blue eyes ultimate']
me=o.data
im=bpy.data.images['blue eyes ultimate_0_BaseColor'];w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
if me.has_custom_normals:
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bm.to_mesh(me);bm.free()
n=len(me.vertices);uv=me.uv_layers.active.data;fc=np.array([p.vertices[:] for p in me.polygons]);fuv=np.array([[uv[l].uv[:] for l in p.loop_indices] for p in me.polygons]);c=fuv.mean(1)
q=fuv*.7+c[:,None]*.3;C=px[(q[...,1]*h).astype(int)%h,(q[...,0]*w).astype(int)%w,:3]
col=np.zeros((n,3));k=np.zeros(n)
for i in range(3):np.add.at(col,fc[:,i],C[:,i]);np.add.at(k,fc[:,i],1)
col/=k[:,None].clip(1)
nm=[g.name for g in o.vertex_groups];W=np.zeros((n,len(nm)),np.float32)
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
co=np.array([v.co for v in me.vertices]);E=np.array([e.vertices[:] for e in me.edges])
np.savez(S+'/w/d.npz',co=co,col=col,W=W,names=nm,F=fc,FC=C.mean(1),E=E)
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/a.blend')
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
k,l=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),False);print('verts',n,'ilhas',k,np.sort(np.bincount(l))[::-1][:15])
dm=W.argmax(1)
for a,b in(('Head','Jaw'),('LeftHead','LeftHeadJaw'),('RightHead','RightHeadJaw')):
    for q in(a,b):
        m=dm==nm.index(q);print(q,m.sum(),co[m].min(0).round(3),co[m].max(0).round(3),co[m].mean(0).round(3))
