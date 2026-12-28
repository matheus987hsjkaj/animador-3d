# Tiger Axe: FBX do Tripo -> malha limpa, 30 mil triangulos, textura 1024, frente em -y, pes no z=0, altura ~0,98. uso: python prep_tigre.py
import bpy,numpy as np,bmesh,os
TR=30000;D='tigre'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.fbx_import(filepath='in/tigre.fbx')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));print('entrada',len(o.data.vertices),'v',sum(len(p.vertices)-2 for p in o.data.polygons),'tris')
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.mesh.customdata_custom_splitnormals_clear()
from mathutils import Matrix
o.data.transform(Matrix.Rotation(-np.pi/2,4,'Z')@o.matrix_world);o.matrix_world=Matrix.Identity(4)
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.triangulate(bm,faces=bm.faces)
seen=set();ch=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    p=np.array([q.co for q in c]);ch.append((len(c),p.min(0).round(3).tolist(),p.max(0).round(3).tolist()))
print('pecas',len(ch),sorted(ch,reverse=True)[:12]);kill=[]
seen=set()
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    if len(c)<60:kill+=c
bmesh.ops.delete(bm,geom=kill,context='VERTS')
print('bordas abertas',sum(len(e.link_faces)==1 for e in bm.edges),'arestas com 3+ faces',sum(len(e.link_faces)>2 for e in bm.edges))
r=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=0)['faces'];uvl=bm.loops.layers.uv.active
for f in r:   # furinhos escondidos sob a armadura: tampa com a cor da borda
    for l in f.loops:
        q=[k for k in l.vert.link_loops if k.face not in r]
        if q:l[uvl].uv=q[0][uvl].uv
bmesh.ops.triangulate(bm,faces=r);print('furos tampados',len(r),'bordas que sobraram',sum(len(e.link_faces)==1 for e in bm.edges))
bm.to_mesh(o.data);bm.free()
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
me=o.data;co=np.array([v.co for v in me.vertices]);m=abs(co[:,0])<.12;d=np.array([-(co[:,0].min()+0)*0,0,-co[:,2].min()])
pe=co[co[:,2]<co[:,2].min()+.10];d[0]=-(pe[:,0].min()+pe[:,0].max())/2;d[1]=-(pe[:,1].min()+pe[:,1].max())/2
me.transform(Matrix.Translation(d.tolist()));print('deslocado',d.round(4))
for p in me.polygons:p.use_smooth=True
im=[i for i in bpy.data.images if i.size[0]>=1024][0];im.scale(1024,1024);im.name='BaseColor_tigre';im.filepath_raw=os.path.abspath(D+'/base.jpg');im.file_format='JPEG';im.save(quality=92);im.source='FILE';im.reload();im.pack()
o.name=me.name='Tiger_Axe';me.materials[0].name='Tiger_Axe'
co=np.array([v.co for v in me.vertices]);print('saida',len(co),'v',len(me.polygons),'t',co.min(0).round(3),co.max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(D+'/a.blend'))
