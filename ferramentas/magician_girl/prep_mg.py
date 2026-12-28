# limpa e reduz mantendo os 2 materiais, a pele e os pesos que vieram: python prep_mg.py in/mg.glb mg
import bpy,bmesh,sys,numpy as np
SRC,D=sys.argv[1],sys.argv[2];ALVO=29950
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC)
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));rg=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
print('matrizes',[list(map(lambda v:round(v,4),r)) for r in o.matrix_world],[list(map(lambda v:round(v,4),r)) for r in rg.matrix_world])
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
seen=set();pec=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    pec.append(c)
pec.sort(key=len,reverse=True)
for c in pec[:40]:
    a=np.array([v.co for v in c]);print('peca',len(c),a.min(0).round(3),a.max(0).round(3))
print('pecas',len(pec),'verts',n0,len(bm.verts),'tris',len(bm.faces),'bordas',sum(len(e.link_faces)==1 for e in bm.edges),'3+',sum(len(e.link_faces)>2 for e in bm.edges))
k=[v for c in pec if len(c)<8 for v in c];print('lascas',len(k));bmesh.ops.delete(bm,geom=k,context='VERTS')
bm.to_mesh(o.data);bm.free()
print('mats',[(m.name,sum(p.material_index==i for p in o.data.polygons)) for i,m in enumerate(o.data.materials)])
md=o.modifiers.new('d','DECIMATE');md.ratio=ALVO/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
for p in o.data.polygons:p.use_smooth=True
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024)
    print('img',im.name,im.size[:]);im.pack()
print('mats',[(m.name,sum(p.material_index==i for p in o.data.polygons)) for i,m in enumerate(o.data.materials)])
co=np.array([v.co for v in o.data.vertices]);print('verts',len(co),co.min(0),co.max(0))
bpy.ops.wm.save_as_mainfile(filepath='/root/w/'+D+'/prep.blend')
gn=[g.name for g in o.vertex_groups];W=np.zeros((len(co),len(gn)))
for v in o.data.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
dm=W.argmax(1);print('sem peso',(W.sum(1)<.01).sum(),'max pesos',(W>0).sum(1).max())
for i,n in enumerate(gn):
    m=dm==i
    if m.any():print(n,m.sum(),co[m].min(0).round(3),co[m].max(0).round(3))
rng=np.random.default_rng(3);import colorsys
C=np.array([colorsys.hsv_to_rgb((i*.381966)%1,.55+.45*(i%2),.55+.45*((i//2)%2)) for i in range(len(gn))])
at=o.data.color_attributes.new('dm','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[C[dm],np.ones(len(co))].ravel().astype(np.float32))
m=bpy.data.materials.new('dm');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='dm';m.node_tree.links.new(a.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=1
for i in range(len(o.data.materials)):o.data.materials[i]=m
bpy.ops.wm.save_as_mainfile(filepath='/root/w/'+D+'/dm.blend')
