import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for i in range(4):bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
use=set()
for o in bpy.data.objects:
    if o.type=='MESH':use|={m.name for m in o.data.materials if m}
for m in list(bpy.data.materials):
    if m.name not in use:bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True)
print('acoes',[a.name for a in bpy.data.actions],'imgs',[i.name for i in bpy.data.images],'objs',[o.name for o in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=True)
