# pinta rotulos inteiros: python lab.py pasta (usa a.blend e lab.npy) saida.jpg 'json vistas' cols W
import bpy,sys,numpy as np,colorsys,subprocess
D=sys.argv[1];bpy.ops.wm.open_mainfile(filepath=D+'/'+(sys.argv[2] if len(sys.argv)>2 else 'rig.blend'));o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));l=np.load(D+'/lab.npy');me=o.data
a=me.color_attributes.new('seg','FLOAT_COLOR','POINT');k=l.max()+1;C=np.array([(*colorsys.hsv_to_rgb((i*.381966)%1,.85,[1,.5,.8][i%3]),1) for i in range(k)]);C[0]=(.5,.5,.5,1)
a.data.foreach_set('color',C[l].ravel());m=bpy.data.materials.new('s');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeVertexColor');t.layer_name='seg';m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=1;me.materials.clear();me.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=D+'/lab.blend')
