# Magician of Faith: FBX do Tripo (frente em +X) -> malha limpa na escala do jogo, frente em -Y, textura 1024. uso: python prep_fe.py bruto.blend pasta
import bpy,bmesh,sys,numpy as np
sys.path.insert(0,'/root/w')
SRC,D=sys.argv[1],sys.argv[2];ESC=1.0
bpy.ops.wm.open_mainfile(filepath=SRC);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces);nt=len(bm.faces)
seen=set();kill=[];sz=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    sz.append(len(c))
    if len(c)<12:kill+=c
print('pecas soltas (vertices)',sorted(sz)[::-1][:60],'lascas removidas',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS')
zm=min(v.co.z for v in bm.verts)
for v in bm.verts:v.co=(v.co.y*ESC,-v.co.x*ESC,(v.co.z-zm)*ESC)
print('verts',n0,'->',len(bm.verts),'tris',nt,'->',len(bm.faces),'bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges))
bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
if len(o.data.polygons)>30000:
    md=o.modifiers.new('d','DECIMATE');md.ratio=29900/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
cor=[i for i in bpy.data.images if i.size[0]>=1024][0];cor.scale(1024,1024);cor.name='Fe_BaseColor';cor.pack()
m=o.data.materials[0];m.name='Fe_Corpo';b=m.node_tree.nodes['Principled BSDF'];print('metal',b.inputs['Metallic'].default_value,'rugosidade',b.inputs['Roughness'].default_value)
b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.75
for nd in [q for q in m.node_tree.nodes if q.type=='NORMAL_MAP']:m.node_tree.nodes.remove(nd)
o.name=o.data.name='Magician_of_Faith';o.parent=None
from riglib import *
co,E=arr(o);col=color(o);l=comps(E,np.ones(len(co),bool));u,c=np.unique(l,return_counts=True)
for k in u[np.argsort(-c)][:40]:
    q=l==k;print('peca',k,q.sum(),co[q].min(0).round(3),co[q].max(0).round(3),'cor',col[q].mean(0).round(2))
print('pecas',len(u),'verts',len(co),'tris',len(o.data.polygons),'min',co.min(0).round(3),'max',co.max(0).round(3));np.savez(D+'/d.npz',co=co,col=col,E=E,l=l,F=np.array([p.vertices[:] for p in o.data.polygons]));bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend')
