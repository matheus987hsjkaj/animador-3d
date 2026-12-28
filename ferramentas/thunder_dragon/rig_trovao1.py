# Thunder Dragon, parte 1: solda, solta as voltas do corpo e as pontas da asa coladas, reduz, fecha os rasgos das asas e grava trovao/a.blend. uso: python rig_trovao1.py (em /root/w, modelo em in/trovao.glb)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from linha_trovao import PC,RC,curva_s
TR=26000;FA,FC=.55,.60
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='in/trovao.glb')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;o.select_set(True);o.parent=None;o.modifiers.clear();o.vertex_groups.clear();me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free()
def rotulos():
    co,E=arr(o);x,y,h=co.T;s,d0=curva_s(co);bx=(x>-.20)&(x<.0)&(y>0)&(y<.12)&(h>.49)&(h<.62)
    cab=(s>47.2)&(d0<2.5)&(h>.72)|((s>44.5)&(d0>1.7)&(h>.88)&(abs(x)<.16));far=(d0>1.75)&(s>8)&(h>.42)&(h<.86)
    L=(((x>.24)&(d0>2.2)&(h>.45)&(y<.06))|(far&(x>.17)))&~cab;Rr=(((x<-.20)&(d0>2.2)&(h>.45))|(far&(x<-.03)&(y>-.02)&(s<44))|(bx&(d0>1.35)&(s>8)))&~cab
    K,l,_=rotula(co,E,{'cab':cab,'asaL':L,'asaR':Rr,'corpo':(d0<np.where(bx,1.12,1.2))&(s<46)&~cab});return co,E,s,d0,l
co,E,s,d0,l=rotulos();h=co[:,2]
corta(o,(l==2)&(h<.68),(l==3)&(h<.68),2)   # pontas da asa direita coladas no corpo
co,E,s,d0,l=rotulos();corta(o,(l==3)&(s>13)&(s<27),(l==3)&(s>29.5),6)   # volta de tras x volta da frente
co,E,s,d0,l=rotulos();e=E[(l[E]==3).all(1)];print('arestas entre voltas',(abs(s[e[:,0]]-s[e[:,1]])>4).sum())
q=e[abs(s[e[:,0]]-s[e[:,1]])>4]
g=comps(E,np.ones(len(co),bool));u,c=np.unique(g,return_counts=True)
for a,b in zip(u,c):print('peca',b,co[g==a].min(0).round(3),co[g==a].max(0).round(3))
G=o.vertex_groups.new(name='p')
for i,p in enumerate(co):G.add([i],.10 if l[i]==0 and p[2]<.88 else .35 if l[i]==0 else FA if l[i] in(1,2) else FC,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear()
for i in bpy.data.images:
    if i.size[0]>1024:i.scale(1024,1024);i.pack()
co,E,s,d0,l=rotulos()
import asas_trovao;l=asas_trovao.fecha(o,l);me=o.data;co,E=arr(o);s,d0=curva_s(co);print('final',len(co),len(me.polygons),np.bincount(l));np.savez('trovao/a.npz',s=s,l=l)
bpy.ops.wm.save_as_mainfile(filepath='trovao/a.blend');np.save('trovao/an/a.npy',np.where(l==3,3+(s/3).astype(int)%2*2,l))
