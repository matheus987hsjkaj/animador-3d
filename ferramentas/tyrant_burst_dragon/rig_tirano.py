# Tyrant Burst Dragon: limpa, reduz e refaz o esqueleto. uso: python rig_tirano.py (em /root/w, modelo em in/tirano.glb)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
import pesos_tirano as PT,pickle
TR=28600;SC=1.38;OX,OY=.040,.045
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='in/tirano.glb')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;o.select_set(True);me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<60:kill+=c
print('graos soltos apagados (vertices)',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(me);bm.free()
co,_=arr(o);g=o.vertex_groups.new(name='p')
for i,p in enumerate(co):g.add([i],.25 if (p[1]<-.225 and p[2]<.56 and abs(p[0]+.037)<.09) else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';md.vertex_group_factor=1.
bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.remove(o.vertex_groups['p'])
for i in bpy.data.images:
    if i.size[0]>1024:i.scale(1024,1024);i.pack()
co,E=arr(o);n=len(co);nr=np.zeros(n*3);me.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3);gn=[q.name for q in o.vertex_groups];OW=np.zeros((n,len(gn)))
for v in me.vertices:
    for q in v.groups:OW[v.index,q.group]=q.weight
W,B,BN,pt,S,cu,LN,EIX,jw=PT.pesos(co,E,nr,OW,gn);W=quatro(W)
T=lambda p:((p[0]-OX)*SC,(p[1]-OY)*SC,p[2]*SC);B=[(a,b,T(h),T(t)) for a,b,h,t in B];B[0]=('Root',None,(0,0,0),(0,0,.08))
me.vertices.foreach_set('co',((co-[OX,OY,0])*SC).ravel());me.materials[0].name='TyrantBurstDragon'
np.savez('tirano/w.npz',W=W,pt=pt,S=S,LN=LN,jw=jw);u,l=np.unique(pt,return_inverse=True);np.save('tirano/lab.npy',l+1);pickle.dump(dict(SC=SC,OX=OX,OY=OY,EIX={k:(v[0],v[1],v[2],v[3],v[4]) for k,v in EIX.items()}),open('tirano/med.pkl','wb'))
monta(o,B,W,BN,'Tyrant_Burst_Dragon','tirano/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B),dict(zip(u.tolist(),np.bincount(l).tolist())),'sem peso',int((W.sum(1)<.99).sum()));print('cauda',LN[:16].round(3).tolist())
np.save('tirano/lab2.npy',W.argmax(1)+1)
