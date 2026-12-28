# Jack's Knight: tira lascas, reduz para 30 mil, texturas 1024 e poe o corpo sobre a origem (a espada puxava o centro 0,028 para o lado). uso: python prep_jack.py
import bpy,bmesh,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/root/w/in/jack.glb')
o=max((x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('tripo')),key=lambda x:len(x.data.vertices));NM='Jack'
for x in list(bpy.data.objects):
    if x is not o and x.type!='ARMATURE':bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<60:kill+=c
print('lascas',len(kill));DS=(-.028,-.015,0)
for v in bm.verts:v.co.x+=DS[0];v.co.y+=DS[1]
if 1:pass
pass;bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free()
TR=28800;md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
bm=bmesh.new();bm.from_mesh(o.data);print('bordas',sum(len(e.link_faces)==1 for e in bm.edges),'nao manifold',sum(len(e.link_faces)>2 for e in bm.edges));bm.free()
for p in o.data.polygons:p.use_smooth=True
for im in bpy.data.images:
    if im.name.startswith('Color'):im.name='BaseColor'
    if im.size[0]>1024:im.scale(1024,1024)
    im.pack()
o.name=o.data.name=NM;print(NM,len(o.data.vertices),len(o.data.polygons));bpy.ops.wm.save_as_mainfile(filepath='/root/w/jack/a.blend')
sys.path.insert(0,'/root/w');from riglib import *
co,E=arr(o);col=color(o);gn=[g.name for g in o.vertex_groups];W=np.zeros((len(co),len(gn)))
for v in o.data.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
F=np.array([p.vertices[:] for p in o.data.polygons]);np.savez('/root/w/jack/d.npz',co=co,W=W,names=gn,col=col,E=E,F=F)
dm=W.argmax(1);print({gn[i]:int((dm==i).sum()) for i in range(len(gn))})
