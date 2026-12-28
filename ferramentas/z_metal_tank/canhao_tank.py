# tira o canhao do X-Head Cannon, sem a mangueira, reduz e assa cor e metal/rugosidade em 256: python canhao_tank.py X_Head_Cannon.blend -> tank/canhao.blend (eixo -y, base em y=0)
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);TR=1000
o=bpy.data.objects['X_Head_Cannon'];b=bpy.data.objects['X_Head_Cannon_Rig'].data.bones['Cannon.L'];gn=[g.name for g in o.vertex_groups]
dm=[gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices];h=Vector(b.head_local);a=(Vector(b.tail_local)-h).normalized();q=a.rotation_difference(Vector((0,-1,0)))
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[v for v in bm.verts if dm[v.index]!='Cannon.L'],context='VERTS')
for v in bm.verts:v.co=q@(v.co-h)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.x**2+v.co.z**2)**.5>.0385],context='VERTS')  # mangueira
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=40)
seen=set();cs=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    cs.append(c)
print('pecas',sorted(map(len,cs))[-6:]);bmesh.ops.delete(bm,geom=[v for c in cs if len(c)<30 for v in c],context='VERTS')
me=bpy.data.meshes.new('alto');bm.to_mesh(me);alto=bpy.data.objects.new('alto',me);mt=o.data.materials[0];me.materials.append(mt)
for k in list(bpy.data.objects):
    if k!=alto:bpy.data.objects.remove(k)
sc=bpy.context.scene;sc.collection.objects.link(alto);bx=bpy.data.objects.new('canhao',me.copy());sc.collection.objects.link(bx)
bpy.context.view_layer.objects.active=bx;bx.select_set(True);md=bx.modifiers.new('d','DECIMATE');md.ratio=TR/len(bx.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
nt=mt.node_tree;pr=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];src={}
for nm in('Base Color','Metallic','Roughness'):l=pr.inputs[nm].links;src[nm]=l[0].from_socket if l else None
print({k:(v.node.type if v else None) for k,v in src.items()})
nv=bpy.data.materials.new('canhao');nv.use_nodes=True;n2=nv.node_tree;bx.data.materials.clear();bx.data.materials.append(nv);bx.data.polygons.foreach_set('material_index',[0]*len(bx.data.polygons));bp=[n for n in n2.nodes if n.type=='BSDF_PRINCIPLED'][0]
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.render.bake.use_selected_to_active=True;sc.render.bake.cage_extrusion=.006;sc.render.bake.margin=6
em=nt.nodes.new('ShaderNodeEmission');out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];nt.links.new(em.outputs[0],out.inputs[0]);IM={}
alto.select_set(True)
for nm,cs_ in(('Base Color','sRGB'),('Metallic','Non-Color'),('Roughness','Non-Color')):
    im=bpy.data.images.new('canhao_'+nm.split()[0].lower(),256,256);im.colorspace_settings.name=cs_
    if src[nm]:nt.links.new(src[nm],em.inputs[0])
    else:
        for l in list(em.inputs[0].links):nt.links.remove(l)
        v=pr.inputs[nm].default_value;em.inputs[0].default_value=(v,v,v,1)
    t=n2.nodes.new('ShaderNodeTexImage');t.image=im;n2.nodes.active=t;bpy.ops.object.bake(type='EMIT');IM[nm]=(im,t)
M=np.array(IM['Metallic'][0].pixels[:]).reshape(-1,4);Ru=np.array(IM['Roughness'][0].pixels[:]).reshape(-1,4)
mr=bpy.data.images.new('canhao_mr',256,256);mr.colorspace_settings.name='Non-Color';mr.pixels.foreach_set(np.c_[np.ones(len(M)),Ru[:,0],M[:,0],np.ones(len(M))].astype(np.float32).ravel());mr.pack();IM['Base Color'][0].pack()
for k in('Metallic','Roughness'):n2.nodes.remove(IM[k][1])
t=n2.nodes.new('ShaderNodeTexImage');t.image=mr;sp=n2.nodes.new('ShaderNodeSeparateColor');L=n2.links;L.new(t.outputs[0],sp.inputs[0]);L.new(sp.outputs[1],bp.inputs['Roughness']);L.new(sp.outputs[2],bp.inputs['Metallic']);L.new(IM['Base Color'][1].outputs[0],bp.inputs['Base Color'])
c=np.array(IM['Base Color'][0].pixels[:]).reshape(-1,4)[:,:3];print('cor media',c.mean(0).round(2),'metal',M[:,0].mean().round(2),'rug',Ru[:,0].mean().round(2))
bpy.data.objects.remove(alto);co=np.array([v.co for v in bx.data.vertices]);print('canhao',len(bx.data.polygons),'tris',co.min(0).round(3),co.max(0).round(3))
for p in bx.data.polygons:p.use_smooth=True
ar=bpy.data.objects.new('r',bpy.data.armatures.new('r'));sc.collection.objects.link(ar);bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath='/root/w/tank/canhao.blend')
