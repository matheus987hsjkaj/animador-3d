import bpy,numpy as np,bmesh,os
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath='in/inseto.fbx')
o=[x for x in bpy.data.objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(o.data)
for v in bm.verts:v.co=(v.co.y+.009,-v.co.x,v.co.z+.48869)
be=[e for e in bm.edges if len(e.link_faces)==1];print('borda em',[tuple(round(x,3) for x in e.verts[0].co) for e in be][:25])
seen=set();kill=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<12:kill+=c
bmesh.ops.delete(bm,geom=kill,context='VERTS')
r=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=0);print('tampas',len(r['faces']));bmesh.ops.triangulate(bm,faces=r['faces'])
print('bordas agora',sum(len(e.link_faces)==1 for e in bm.edges));bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(o.data);bm.free()
TR=26500;md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
for p in o.data.polygons:p.use_smooth=True
o.name=o.data.name='Inseto';me=o.data;im=bpy.data.images[0];im.name='inseto_BaseColor'
co=np.array([v.co for v in me.vertices]);w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h,w,4)
F=np.array([p.vertices[:] for p in me.polygons]);uv=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2)
ct=uv.mean(1);fc=px[(ct[:,1]*h).astype(int)%h,(ct[:,0]*w).astype(int)%w,:3];u2=uv*.7+ct[:,None]*.3;vc=np.zeros((len(co),3));k=np.zeros(len(co))
for j in range(3):np.add.at(vc,F[:,j],px[(u2[:,j,1]*h).astype(int)%h,(u2[:,j,0]*w).astype(int)%w,:3]);np.add.at(k,F[:,j],1)
np.savez('d.npz',co=co,F=F,fc=fc,col=vc/np.maximum(k,1)[:,None],E=np.array([e.vertices[:] for e in me.edges]))
im.scale(2048,2048);im.pack();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('a.blend'));print(len(co),len(F))
from collections import Counter
par=list(range(len(co)))
def fd(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for e in me.edges:par[fd(e.vertices[0])]=fd(e.vertices[1])
R=np.array([fd(i) for i in range(len(co))])
for r,n in Counter(R).most_common(40):i=R==r;print('peca',n,co[i].min(0).round(3),co[i].max(0).round(3))
