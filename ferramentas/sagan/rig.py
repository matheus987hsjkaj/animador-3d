import bpy,numpy as np,os
bpy.ops.wm.open_mainfile(filepath='w/a.blend');o=bpy.data.objects['Sagan'];d=np.load('w/W.npz');W=d['W'];N=[str(x) for x in d['names']]
o.vertex_groups.clear();ar=bpy.data.armatures.new('Sagan_Rig');rg=bpy.data.objects.new('Sagan_Rig',ar);bpy.context.scene.collection.objects.link(rg)
bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for n,p,h,t in zip(N,d['par'],d['heads'],d['tails']):
    e=ar.edit_bones.new(n);e.head=h;e.tail=t
    if p:e.parent=ar.edit_bones[str(p)]
bpy.ops.object.mode_set(mode='OBJECT')
for j,n in enumerate(N):
    if n=='Root':continue
    vg=o.vertex_groups.new(name=n)
    for i in np.where(W[:,j]>0)[0]:vg.add([int(i)],float(W[i,j]),'REPLACE')
o.parent=rg;o.modifiers.new('Armature','ARMATURE').object=rg
# material: pintura original, fosca
m=o.data.materials[0];b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.85;b.inputs['Metallic'].default_value=0
for l in list(m.node_tree.links):print('link',l.from_node.type,l.from_socket.name,'->',l.to_node.type,l.to_socket.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('w/rig.blend'));print('ok',len(o.data.vertices))
