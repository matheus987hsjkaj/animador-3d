# Mago do Caos (.fbx sem esqueleto) -> a.blend: frente em -Y, pes em Z=0, ~28 mil triangulos, textura menor. uso: python prep_mago.py mago.fbx pasta
import bpy,bmesh,sys,os,numpy as np
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'/root/w']
from rosto_mago import *;from riglib import arr,comps
from mathutils import Matrix
SRC,D=sys.argv[1:3];TR=27500
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC)
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
o.data.transform(Matrix.Translation((0,0,.477))@Matrix.Rotation(-np.pi/2,4,'Z')@o.matrix_world);o.matrix_world=Matrix.Identity(4)
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
# rosto: nao reduz e recebe textura propria
co,E=arr(o);l=comps(E,np.ones(len(co),bool));me=o.data
R=next(m for m in(l==q for q in np.unique(l)) if m.sum()>900 and abs(np.r_[co[m].min(0),co[m].max(0)]-A([-.039,-.051,.769,.047,.036,.856])).max()<.01)
im=[i for i in bpy.data.images if i.size[0]][0];w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)[...,:3];uv=me.uv_layers.active.data
Fr=[p for p in me.polygons if R[p.vertices[0]] and co[list(p.vertices)][:,1].min()<0];tri=[co[list(p.vertices)] for p in Fr];tuv=[A([uv[i].uv[:] for i in p.loop_indices]) for p in Fr]
C,_=desenrola(tri,tuv,px);T=pinta(C);del px;ti=bpy.data.images.new('Rosto',N,N);ti.pixels.foreach_set(np.dstack([T,np.ones((N,N,1),np.float32)]).ravel());ti.pack()
mr=me.materials[0].copy();mr.name='Mago_do_Caos_Rosto';me.materials.append(mr)
for n in mr.node_tree.nodes:
    if n.type=='TEX_IMAGE' and n.image:n.image=ti
k=0
for p,P in zip(Fr,tri):
    q=proj(P)
    if abs(q[:,0]-.5).max()<.30 and q[:,1].min()>.02 and P[:,1].max()<-.004:
        p.material_index=1;k+=1
        for i,v in zip(p.loop_indices,q):uv[i].uv=v
print('faces com a pintura nova',k)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
for p in me.polygons:p.select=bool(R[p.vertices[0]])
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE');bpy.ops.mesh.separate(type='SELECTED');bpy.ops.object.mode_set(mode='OBJECT')
rs=[x for x in bpy.data.objects if x.type=='MESH' and x is not o][0];md=o.modifiers.new('d','DECIMATE');md.ratio=(TR-len(rs.data.polygons))/len(o.data.polygons);md.use_collapse_triangulate=True;rs.select_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d')
rs.select_set(True);bpy.ops.object.join()
for p in o.data.polygons:p.use_smooth=True
for im in bpy.data.images:
    if im.size[0]>1024:im.name='BaseColor';im.scale(2048,2048);im.pack()
m=o.data.materials[0];m.name='Mago_do_Caos';o.name=o.data.name='Mago_do_Caos'
b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];print({k:b.inputs[k].default_value for k in('Metallic','Roughness','Alpha')},[(l.from_node.name,l.to_socket.name) for l in m.node_tree.links])
bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend');print(len(o.data.vertices),len(o.data.polygons))
