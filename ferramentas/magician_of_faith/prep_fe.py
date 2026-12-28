# Magician of Faith: limpa, vira a frente para -Y, reduz e guarda cor por vertice e por face. uso: python prep_fe.py in/faith.fbx fe
import bpy,bmesh,sys,os,numpy as np
SRC,D=sys.argv[1:3];TR=int(sys.argv[3]) if len(sys.argv)>3 else 28500
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=SRC)
o=[x for x in bpy.data.objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data);z0=min(v.co.z for v in bm.verts)
for v in bm.verts:v.co=(v.co.y+.028,-v.co.x+.03,v.co.z-z0)   # corpo e botas no meio da carta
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
bmesh.ops.delete(bm,geom=kill,context='VERTS');print('bordas',sum(len(e.link_faces)==1 for e in bm.edges))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(o.data);bm.free()
# rosto guarda os detalhes: so reduz o resto
g=o.vertex_groups.new(name='red')
for v in o.data.vertices:
    if not(v.co.z>.80 and v.co.y<.01 and abs(v.co.x)<.12):g.add([v.index],1,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.vertex_group='red';md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
for p in o.data.polygons:p.use_smooth=True
o.name=o.data.name='Magician_of_Faith';me=o.data;im=bpy.data.images[0];im.name='fe_BaseColor'
co=np.array([v.co for v in me.vertices]);w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
F=np.array([p.vertices[:] for p in me.polygons]);uv=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2)
ct=uv.mean(1);sm=lambda u:px[(u[:,1]*h).astype(int)%h,(u[:,0]*w).astype(int)%w,:3];fc=np.median([sm(ct),*[sm(ct*.6+uv[:,j]*.4) for j in range(3)]],0)
u2=uv*.7+ct[:,None]*.3;vc=np.zeros((len(co),3));k=np.zeros(len(co))
for j in range(3):np.add.at(vc,F[:,j],sm(u2[:,j]));np.add.at(k,F[:,j],1)
np.savez(D+'/d.npz',co=co,F=F,fc=fc,col=vc/np.maximum(k,1)[:,None],E=np.array([e.vertices[:] for e in me.edges]))
im.scale(2048,2048);im.pack();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(D+'/a.blend'));print(len(co),len(F))
