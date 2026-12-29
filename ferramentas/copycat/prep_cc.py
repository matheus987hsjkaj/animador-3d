# Copycat: FBX do Tripo (frente em +X, sem ossos) -> malha limpa, frente em -Y, textura 1024. uso: python prep_cc.py entrada.fbx pasta
import bpy,bmesh,sys,numpy as np
sys.path.insert(0,'/root/w')
SRC,D=sys.argv[1],sys.argv[2];ESC=1.0
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces)
zm=min(v.co.z for v in bm.verts)
for v in bm.verts:v.co=(v.co.y*ESC,-v.co.x*ESC,(v.co.z-zm)*ESC)
print('verts',n0,'->',len(bm.verts),'tris',len(bm.faces),'bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges))
bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
cor=[i for i in bpy.data.images if i.size[0]>=1024][0];cor.scale(1024,1024);cor.name='Copy_BaseColor';cor.pack()
m=o.data.materials[0];m.name='Copy_Corpo';b=m.node_tree.nodes['Principled BSDF'];print('metal',b.inputs['Metallic'].default_value,'rugosidade',b.inputs['Roughness'].default_value)
b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.75
o.name=o.data.name='Copycat';o.parent=None
from riglib import *
co,E=arr(o);col=color(o);l=comps(E,np.ones(len(co),bool));u,c=np.unique(l,return_counts=True)
for k in u[np.argsort(-c)][:40]:
    q=l==k;print('peca',k,q.sum(),co[q].min(0).round(3),co[q].max(0).round(3),'cor',col[q].mean(0).round(2))
print('pecas',len(u),'verts',len(co),'tris',len(o.data.polygons));np.savez(D+'/d.npz',co=co,col=col,E=E,l=l,F=np.array([p.vertices[:] for p in o.data.polygons]));bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend')
