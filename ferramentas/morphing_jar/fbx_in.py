import bpy,sys,glob,numpy as np
D=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);f=glob.glob(D+'/*.fbx')[0];bpy.ops.import_scene.fbx(filepath=f)
for o in bpy.data.objects:
    print(o.type,o.name,'loc',o.location[:],'rot',o.rotation_euler[:],'sc',o.scale[:],'pai',o.parent and o.parent.name)
    if o.type=='MESH':
        c=np.array([o.matrix_world@v.co for v in o.data.vertices]);print(' v',len(c),'f',len(o.data.polygons),'lados',np.unique([len(p.vertices) for p in o.data.polygons]),'min',c.min(0).round(3),'max',c.max(0).round(3),'uv',[u.name for u in o.data.uv_layers],'grupos',len(o.vertex_groups),'shape',o.data.shape_keys)
        for m in o.data.materials:
            print(' mat',m.name)
            for n in m.node_tree.nodes:print('  ',n.type,n.name,getattr(n,'image',None) and (n.image.name,n.image.filepath,n.image.size[:],n.image.colorspace_settings.name))
            for l in m.node_tree.links:print('  ',l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
print('ossos',[len(a.bones) for a in bpy.data.armatures],'acoes',[(a.name,a.frame_range[:]) for a in bpy.data.actions]);print('unid',bpy.context.scene.unit_settings.scale_length,'imgs',[(i.name,i.size[:]) for i in bpy.data.images])
bpy.ops.wm.save_as_mainfile(filepath='/root/w/jarro/bruto.blend')
