# Chaos Emperor Dragon: limpa, reduz, corrige pintura e refaz o esqueleto. uso: python rig_caos.py (em /root/w, modelo em in/caos.glb)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
import pesos_caos as PC_
TR=28400;SC=1.65;DZ=.05
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='in/caos.glb')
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
    if len(c)<40:kill+=c
print('soltos apagados',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(me);bm.free()
co,_=arr(o)
g=o.vertex_groups.new(name='p')
for i,p in enumerate(co):g.add([i],.12 if (p[1]<-.262 and p[2]>.42) else .55 if abs(p[0])<.32 and p[2]<.37 and abs(p[0])>.2 else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';md.vertex_group_factor=1.
bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.remove(o.vertex_groups['p'])
im=[i for i in bpy.data.images if any(n.type=='TEX_IMAGE' and n.image==i and any(l.to_socket.name=='Base Color' for l in n.outputs[0].links) for n in me.materials[0].node_tree.nodes)][0];im.name='BaseColor'
for i in bpy.data.images:
    if i.size[0]>1024:i.scale(1024,1024);i.pack()
co,E=arr(o);P=np.c_[co[:,0],co[:,2],-co[:,1]];n=len(P)
# mancha laranja no chifre vira azul
w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4);uv=me.uv_layers.active.data;k=0
for p in me.polygons:
    if not all(P[v][1]>.549 for v in p.vertices):continue
    U=A([uv[l].uv[:] for l in p.loop_indices])*[w,h];lo=np.floor(U.min(0)-2).astype(int);hi=np.ceil(U.max(0)+2).astype(int);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));q=np.c_[X.ravel()+.5,Y.ravel()+.5];M=np.c_[U[0]-U[2],U[1]-U[2]]
    if abs(np.linalg.det(M))<1e-9:continue
    ab=np.linalg.solve(M,(q-U[2]).T).T;b=np.c_[ab,1-ab.sum(1)];m=b.min(1)>-.35;yy,xx=Y.ravel()[m]%h,X.ravel()[m]%w;c=px[yy,xx,:3];bad=(c[:,0]>1.25*c[:,2])&(c[:,0]>.35);k+=bad.sum();px[yy[bad],xx[bad],:3]=[.33,.38,.60]
im.pixels.foreach_set(px.ravel());im.update();im.pack();print('texels do chifre',k)
col=color(o);gn=[q.name for q in o.vertex_groups];OW=np.zeros((n,len(gn)))
for v in me.vertices:
    for q in v.groups:OW[v.index,q.group]=q.weight
W,pt,bad=PC_.pesos(P,E,col,OW,gn);W=quatro(W)
T=lambda p:(p[0]*SC,-(p[2]-DZ)*SC,p[1]*SC)
B=[(a,b,T(h_),T(t_)) for a,b,h_,t_ in PC_.B];B[0]=('Root',None,(0,0,0),(0,0,.08))
me.vertices.foreach_set('co',(np.c_[P[:,0],-(P[:,2]-DZ),P[:,1]]*SC).ravel());me.materials[0].name='ChaosEmperorDragon'
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
np.savez('caos/w.npz',W=W,pt=pt);monta(o,B,W,PC_.BN,'Chaos_Emperor_Dragon','caos/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B),{k:int((pt==k).sum()) for k in np.unique(pt)})
