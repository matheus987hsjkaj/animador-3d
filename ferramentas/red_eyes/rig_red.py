# Red-Eyes: limpa, reduz e faz o esqueleto (o modelo veio sem nenhum). uso: python rig_red.py modelo.fbx (em /root/w)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
import pesos_red as PR,pickle
TR=28600;SC=1.36;OX,OY=.055,-.055
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=sys.argv[1])
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;o.select_set(True);me=o.data;me.transform(o.matrix_world);o.matrix_world.identity()
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<60:kill+=c
print('graos soltos apagados (vertices)',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS');bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
co,_=arr(o);g=o.vertex_groups.new(name='p');hd=(co@[*PR.FR[:2],0]>PR.HJ@[*PR.FR[:2],0]-.02)&(co[:,2]>.38)&(co[:,1]<-.2)
for i in range(len(co)):g.add([i],.25 if hd[i] else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';md.vertex_group_factor=1.;bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear()
# texturas em 1024 JPEG; metal e aspereza juntos em uma imagem so (G aspereza, B metal), como o .glb pede
import os
from PIL import Image
nt=me.materials[0].node_tree;bs=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0];D='/root/w/red/tx';os.makedirs(D,exist_ok=True)
PT=os.path.splitext(sys.argv[1])[0]+'.fbm';arq=lambda k:[os.path.join(PT,f) for f in os.listdir(PT) if k in f.lower()][0]
def nova(nome,im,dado):
    im.resize((1024,1024),Image.LANCZOS).save(f'{D}/{nome}.jpg',quality=90);i=bpy.data.images.load(f'{D}/{nome}.jpg');i.name=nome;i.colorspace_settings.name='Non-Color' if dado else 'sRGB';i.pack();return i
me_,ro=Image.open(arq('metallic')).convert('L'),Image.open(arq('roughness')).convert('L');orm=nova('red_orm',Image.merge('RGB',(Image.new('L',ro.size,255),ro,me_)),True);cor=nova('red_cor',Image.open(arq('color')).convert('RGB'),False);nor=nova('red_normal',Image.open(arq('normal')).convert('RGB'),True)
bs.inputs['Base Color'].links[0].from_node.image=cor;nm=bs.inputs['Normal'].links[0].from_node;nm.inputs['Color'].links[0].from_node.image=nor
for k in('Metallic','Roughness'):nt.links.remove(bs.inputs[k].links[0])
t=nt.nodes.new('ShaderNodeTexImage');t.image=orm;sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],bs.inputs['Roughness']);nt.links.new(sp.outputs[2],bs.inputs['Metallic'])
co,E=arr(o);nr=np.zeros(len(co)*3);me.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3)
W,B,BN,pt,EIX,jw=PR.pesos(co,E,nr);W=quatro(W);T=lambda p:((p[0]-OX)*SC,(p[1]-OY)*SC,p[2]*SC);B=[(a,b,T(h),T(t)) for a,b,h,t in B];B[0]=('Root',None,(0,0,0),(0,0,.08))
me.vertices.foreach_set('co',((co-[OX,OY,0])*SC).ravel());m=me.materials[0];m.name='RedEyes'
for q in m.node_tree.nodes:
    if q.type=='BSDF_PRINCIPLED':print('material',[(k.name,k.is_linked and k.links[0].from_node.type or (k.default_value[:] if hasattr(k.default_value,'__len__') else round(k.default_value,3))) for k in q.inputs if k.name in('Base Color','Metallic','Roughness','Normal','Alpha','Emission Strength')])
u,l=np.unique(pt,return_inverse=True);pickle.dump(dict(SC=SC,OX=OX,OY=OY,FR=PR.FR,LAT=PR.LAT,HJ=PR.HJ,EIX=EIX),open('red/med.pkl','wb'));np.savez('red/w.npz',W=W,pt=l,jw=jw)
print('partes',dict(zip(u.tolist(),np.bincount(l).tolist())),'mandibula',int((jw>.5).sum()),'sem peso',int((W.sum(1)<.99).sum()))
monta(o,B,W,BN,'Red_Eyes','red/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B))
