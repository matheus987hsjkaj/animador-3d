# Old Vindictive Magician: solda, centraliza na carta, reduz e guarda cor por vertice. uso: python prep_velho.py in/velho.glb velho
import bpy,bmesh,sys,os,numpy as np
SRC,D=sys.argv[1:3];TR=int(sys.argv[3]) if len(sys.argv)>3 else 30000
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC)
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices))
o.parent=None;o.modifiers.clear();o.vertex_groups.clear()
for x in list(bpy.data.objects):
    if x is not o:bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<100:kill+=c
bmesh.ops.delete(bm,geom=kill,context='VERTS')
for v in bm.verts:v.co.x-=.01;v.co.y-=.12   # manto e cajado no meio da carta
bm.to_mesh(o.data);bm.free()
# rosto e mao esquerda guardam os detalhes: so reduz o resto
g=o.vertex_groups.new(name='red')
for v in o.data.vertices:
    x,y,z=v.co
    if not((abs(x)<.09 and z>.62 and z<.86 and y<-.20) or (x>.16 and y<-.24)):g.add([v.index],1,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.vertex_group='red';md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
for p in o.data.polygons:p.use_smooth=True
o.name=o.data.name='Old_Vindictive_Magician';me=o.data
im=bpy.data.images['Color'];im.name='velho_BaseColor'
co=np.array([v.co for v in me.vertices]);w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
F=np.array([p.vertices[:] for p in me.polygons]);uv=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2);ct=uv.mean(1)
sm=lambda u:px[(u[:,1]*h).astype(int)%h,(u[:,0]*w).astype(int)%w,:3]
fc=np.median([sm(ct),*[sm(ct*.6+uv[:,j]*.4) for j in range(3)]],0);u2=uv*.7+ct[:,None]*.3;vc=np.zeros((len(co),3));k=np.zeros(len(co))
for j in range(3):np.add.at(vc,F[:,j],sm(u2[:,j]));np.add.at(k,F[:,j],1)
np.savez(D+'/d.npz',co=co,F=F,fc=fc,col=vc/np.maximum(k,1)[:,None],E=np.array([e.vertices[:] for e in me.edges]))
for i in bpy.data.images:
    if i is not im and i.size[0]>1024:i.scale(1024,1024)
    i.pack()
print([(i.name,i.size[:]) for i in bpy.data.images]);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(D+'/a.blend'));print(len(co),len(F))
