# Twin-Headed Thunder Dragon, parte 1: solda, reduz (poupando cabeca, bocas e garras) e mede a linha central. uso: python rig_gemeo1.py (em /root/w, modelo em in/twin.glb)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
TR=29900
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='in/twin.glb')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;o.select_set(True);o.parent=None;o.modifiers.clear();o.vertex_groups.clear();me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free()
co,E=arr(o);x,y,z=co.T;G=o.vertex_groups.new(name='p')
cab=(y<-.10)&(x>-.24)&(x<.075);pe=(z<.09)&(y<.12)&(abs(x+.11)>.13)
for i in range(len(co)):G.add([i],.40 if cab[i] else .45 if pe[i] else .5,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear()
for i in bpy.data.images:
    if i.size[0]>1024:i.scale(1024,1024);i.pack()
bm=bmesh.new();bm.from_mesh(me);print('borda',sum(len(e.link_faces)==1 for e in bm.edges),'nao manif',sum(len(e.link_faces)>2 for e in bm.edges));bm.free()
print('final',len(me.vertices),len(me.polygons));bpy.ops.wm.save_as_mainfile(filepath='twin/a.blend')
# linha central do tronco e da cauda: centroides por distancia geodesica a partir da ponta da cauda
co,E=arr(o);GR=graph(co,E);tip=np.linalg.norm(co-[.352,.46,.492],axis=1).argmin();d=dijkstra(GR,False,tip);tr=(co[:,1]>.07)&~((co[:,2]<.34)&(co[:,0]<.17)&(co[:,1]<.13))
for a in np.arange(0,d[tr].max(),.05):
    m=tr&(d>=a)&(d<a+.05)
    if m.sum()>3:
        c=co[m];mi,ma=c.min(0),c.max(0);print(round(a+.025,3),m.sum(),'centro',c.mean(0).round(3),'meio',((mi+ma)/2).round(3),'raio',round(float(np.median(np.linalg.norm(c-c.mean(0),axis=1))),3))
