# pinta cada osso de uma cor: python lab.py rig.blend malha saida.blend
import bpy,sys,colorsys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);o=bpy.data.objects[sys.argv[2]];n=len(o.vertex_groups);c=[colorsys.hsv_to_rgb((i*.381)%1,.45+.5*(i%2),1-.35*(i%3)/2) for i in range(n)]
a=o.data.color_attributes.new('w','FLOAT_COLOR','POINT')
for v in o.data.vertices:
    s=[0,0,0]
    for g in v.groups:s=[p+g.weight*q for p,q in zip(s,c[g.group])]
    a.data[v.index].color=(*s,1)
m=bpy.data.materials.new('l');m.use_nodes=True;t=m.node_tree;e=t.nodes.new('ShaderNodeAttribute');e.attribute_name='w';t.links.new(e.outputs['Color'],t.nodes['Principled BSDF'].inputs['Base Color']);o.data.materials[0]=m;bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3])
