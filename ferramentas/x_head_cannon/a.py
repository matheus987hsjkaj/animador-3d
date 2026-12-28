# limpa, reduz, refaz o UV e assa a pintura original em 1024: x.glb -> a.blend
import bpy,numpy as np,bmesh,time
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='x.glb')
hi=bpy.data.objects['cannon x']
for x in list(bpy.data.objects):
    if x is not hi:bpy.data.objects.remove(x)
hi.parent=None;hi.modifiers.clear();hi.vertex_groups.clear();sc=bpy.context.scene
o=hi.copy();o.data=hi.data.copy();sc.collection.objects.link(o)
bpy.context.view_layer.objects.active=o;hi.select_set(False);o.select_set(True)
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
    if len(c)<2000:kill+=c
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free()
while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
md=o.modifiers.new('d','DECIMATE');md.ratio=29500/len(o.data.polygons);md.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
# corte reto na base dos canhoes
co=np.array([v.co for v in o.data.vertices]);cn={}
bm=bmesh.new();bm.from_mesh(o.data)
for s,q in(('L',1),('R',-1)):
    c=co*[q,1,1];x,y,z=c.T;b=c[(z>.66)&(x>.1)&(x<.235)&(y<.03)];m=b.mean(0);ax=np.linalg.svd(b-m)[2][0];ax*=np.sign(ax[2]);piv=m+ax*(.548-m[2])/ax[2]
    pv,av=Vector(piv*[q,1,1]),Vector(ax*[q,1,1]);cn[s]=np.r_[pv,av]
    fs=[f for f in bm.faces if all((lambda d:(d-av*d.dot(av)).length<.05 and abs(d.dot(av))<.04)(v.co-pv) for v in f.verts)]
    g=fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts})
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=pv,plane_no=av,dist=.0008)
bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
print('dec',len(o.data.vertices),len(o.data.polygons))
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
# funde ilhas pequenas na vizinha e desdobra de novo
from collections import defaultdict,Counter
me=o.data;uv=np.array([l.uv[:] for l in me.uv_layers[0].data]).round(5);ef=defaultdict(list)
for p in me.polygons:
    for i in range(3):
        l,m=p.loop_indices[i],p.loop_indices[(i+1)%3];ef[tuple(sorted((me.loops[l].vertex_index,me.loops[m].vertex_index)))].append((p.index,{(me.loops[l].vertex_index,*uv[l]),(me.loops[m].vertex_index,*uv[m])}))
pr=list(range(len(me.polygons)))
def fd(i):
    while pr[i]!=i:pr[i]=pr[pr[i]];i=pr[i]
    return i
el={k:me.vertices[k[0]].co-me.vertices[k[1]].co for k in ef}
for k,v in ef.items():
    if len(v)==2 and v[0][1]==v[1][1]:pr[fd(v[0][0])]=fd(v[1][0])
AR=np.array([p.area for p in me.polygons]);TA=AR.sum()
for lim in(4,10,20,40):
    for it in range(12):
        sz=Counter();ar=Counter()
        for i in range(len(pr)):sz[fd(i)]+=1;ar[fd(i)]+=AR[i]
        nb=defaultdict(Counter)
        for k,v in ef.items():
            if len(v)==2:
                a,b=fd(v[0][0]),fd(v[1][0])
                if a!=b:
                    ang=me.polygons[v[0][0]].normal.dot(me.polygons[v[1][0]].normal);w=el[k].length*(1.2+ang);nb[a][b]+=w;nb[b][a]+=w
        q=0
        for a in sorted(nb,key=lambda a:sz[a]):
            if sz[a]<lim and ar[a]<.004*TA and fd(a)==a:
                b=fd(nb[a].most_common(1)[0][0])
                if b!=a:pr[a]=b;q+=1
        if not q:break
print('ilhas',len({fd(i) for i in range(len(pr))}))
ed={tuple(sorted(e.vertices[:])):e for e in me.edges}
for k,v in ef.items():ed[k].use_seam=len(v)!=2 or fd(v[0][0])!=fd(v[1][0])
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0025,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
u=np.array([l.uv[:] for l in o.data.uv_layers[0].data]).reshape(-1,3,2);a=u[:,1]-u[:,0];b=u[:,2]-u[:,0];TR=u;print('uso do UV',abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2)
# assar
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4;sc.render.bake.use_selected_to_active=True;sc.render.bake.cage_extrusion=.004;sc.render.bake.max_ray_distance=.012;sc.render.bake.margin=6
hm=hi.data.materials[0];nt=hm.node_tree;bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];outn=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
im={k:[i for i in bpy.data.images if k in i.name][0] for k in('Base','Metallic','Normal')}
em=nt.nodes.new('ShaderNodeEmission');tx=nt.nodes.new('ShaderNodeTexImage');nt.links.new(tx.outputs[0],em.inputs[0]);bss=bs.outputs[0]
nm=bpy.data.materials.new('X_Head_Cannon');nm.use_nodes=True;t2=nm.node_tree;B=[n for n in t2.nodes if n.type=='BSDF_PRINCIPLED'][0]
o.data.materials.clear();o.data.materials.append(nm)
hi.select_set(True);R={}
for k,nome in(('Base','x_cor'),('Metallic','x_metal'),('Normal','x_normal')):
    S=2048 if k!='Metallic' else 1024
    I=bpy.data.images.new(nome,S,S,alpha=False);I.colorspace_settings.name='sRGB' if k=='Base' else 'Non-Color'
    n=t2.nodes.new('ShaderNodeTexImage');n.image=I;n.name=nome
    t2.nodes.active=n
    if k=='Normal':nt.links.new(bss,outn.inputs[0]);bpy.ops.object.bake(type='NORMAL')
    else:tx.image=im[k];nt.links.new(em.outputs[0],outn.inputs[0]);bpy.ops.object.bake(type='EMIT')
    from PIL import Image,ImageDraw;from scipy.ndimage import distance_transform_edt as dt
    mk=Image.new('L',(S,S));dr=ImageDraw.Draw(mk)
    for t in TR:dr.polygon([(float(q[0]*S-.5),float(q[1]*S-.5)) for q in t],fill=1,outline=1)
    px=np.array(I.pixels[:]).reshape(S,S,4);ii=dt(np.array(mk)==0,return_distances=False,return_indices=True);I.pixels=px[ii[0],ii[1]].ravel().tolist()
    if S>1024:I.scale(1024,1024)
    I.filepath_raw=f'{nome}.png';I.file_format='PNG';I.save();I.pack();R[k]=n;print('assado',nome)
t2.links.new(R['Base'].outputs[0],B.inputs['Base Color'])
sp=t2.nodes.new('ShaderNodeSeparateColor');t2.links.new(R['Metallic'].outputs[0],sp.inputs[0]);t2.links.new(sp.outputs[1],B.inputs['Roughness']);t2.links.new(sp.outputs[2],B.inputs['Metallic'])
nn=t2.nodes.new('ShaderNodeNormalMap');t2.links.new(R['Normal'].outputs[0],nn.inputs['Color']);t2.links.new(nn.outputs[0],B.inputs['Normal'])
bpy.data.objects.remove(hi)
for i in list(bpy.data.images):
    if i.name not in('x_cor','x_metal','x_normal'):bpy.data.images.remove(i)
for m in list(bpy.data.materials):
    if m is not nm:bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath='a.blend')
# cor por vertice para separar pecas
im=bpy.data.images['x_cor'];px=np.array(im.pixels[:]).reshape(1024,1024,4);me=o.data;col=np.zeros((len(me.vertices),3));c=np.zeros(len(me.vertices));uv=me.uv_layers[0].data
for p in me.polygons:
    us=np.array([uv[l].uv[:] for l in p.loop_indices]);ct=us.mean(0)
    for l,q in zip(p.loop_indices,us):
        q=q*.7+ct*.3;v=me.loops[l].vertex_index;col[v]+=px[int(q[1]*1024)%1024,int(q[0]*1024)%1024,:3];c[v]+=1
np.savez('a.npz',co=np.array([v.co for v in me.vertices]),col=col/c[:,None],cnL=cn['L'],cnR=cn['R'])
