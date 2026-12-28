# Time Magician: FBX do Tripo -> malha limpa em escala do jogo, texturas 1024 e mapa unico de rugosidade/metal. python prep_tempo.py bruto.blend pasta
import bpy,bmesh,sys,numpy as np
SRC,D=sys.argv[1],sys.argv[2];ESC=1.05
bpy.ops.wm.open_mainfile(filepath=SRC);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces)
seen=set();kill=[]   # lascas soltas (nenhuma peca visivel do monstro tem menos de 100 vertices)
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<100:kill+=c
print('lascas removidas',len(kill),'vertices');bmesh.ops.delete(bm,geom=kill,context='VERTS')
zm=min(v.co.z for v in bm.verts)
for v in bm.verts:v.co=(v.co.x*ESC,v.co.y*ESC,(v.co.z-zm)*ESC)
print('verts',n0,'->',len(bm.verts),'tris',len(bm.faces),'bordas abertas',sum(len(e.link_faces)==1 for e in bm.edges),'arestas com 3+ faces',sum(len(e.link_faces)>2 for e in bm.edges))
bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
md=o.modifiers.new('d','DECIMATE');md.ratio=30000/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
I={i.name:i for i in bpy.data.images};cor=next(v for k,v in I.items() if v.filepath.endswith('Color.jpg'));nor=next(v for v in I.values() if v.filepath.endswith('Normal.jpg'));ru=I['time_magician_roughness'];me_=I['time_magician_metallic']
for i in(cor,nor,ru,me_):i.scale(1024,1024)
px=lambda i:np.array(i.pixels[:],np.float32).reshape(1024,1024,4);R_,M_=px(ru)[...,0],px(me_)[...,0];print('rugosidade media',R_.mean().round(3),'metal medio',M_.mean().round(3),'metal>0,5',(M_>.5).mean().round(3))
orm=bpy.data.images.new('Tempo_ORM',1024,1024);orm.colorspace_settings.name='Non-Color';q=np.ones((1024,1024,4),np.float32);q[...,1]=R_;q[...,2]=M_;orm.pixels.foreach_set(q.ravel())
cor.name='Tempo_BaseColor';nor.name='Tempo_Normal'
for i in(cor,nor,orm):i.pack()
m=o.data.materials[0];m.name='Tempo_Corpo';nt=m.node_tree;b=nt.nodes['Principled BSDF']
for k in('Roughness','Metallic'):
    for l in list(b.inputs[k].links):nt.nodes.remove(l.from_node)
t=nt.nodes.new('ShaderNodeTexImage');t.image=orm;s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],b.inputs['Roughness']);nt.links.new(s.outputs[2],b.inputs['Metallic'])
for i in(ru,me_):bpy.data.images.remove(i)
o.name=o.data.name='Time_Magician';o.parent=None
import sys as _s;_s.path.insert(0,'/root/w')
from riglib import *
co,E=arr(o);col=color(o);l=comps(E,np.ones(len(co),bool));u,c=np.unique(l,return_counts=True)
for k in u[np.argsort(-c)][:40]:
    q=l==k;print('peca',k,q.sum(),co[q].min(0).round(3),co[q].max(0).round(3),'cor',col[q].mean(0).round(2))
L_=A([np.linalg.norm(co[a]-co[b]) for a,b in E]);bm=bmesh.new();bm.from_mesh(o.data);bd=A([(e.verts[0].co+e.verts[1].co)/2 for e in bm.edges if len(e.link_faces)==1]);print('bordas depois',len(bd),bd.round(3).tolist()[:12]);bm.free()
print('pecas',len(u),'verts',len(co),'tris',len(o.data.polygons));np.savez(D+'/d.npz',co=co,col=col,E=E,F=np.array([p.vertices[:] for p in o.data.polygons]));bpy.ops.wm.save_as_mainfile(filepath=D+'/a.blend')
