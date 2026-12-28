# Thousand Dragon, parte 1: limpa, reduz (cabeca com mais detalhe), abre a boca na linha dos dentes. uso (de /root/w): python T/prep_mil.py modelo.fbx
import sys,glob,os;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.sparse.csgraph import maximum_flow,breadth_first_order as bfo
TR=28400
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=sys.argv[1])
o=[x for x in bpy.data.objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(me);print('bordas',sum(len(e.link_faces)==1 for e in bm.edges));bm.free()
co,E=arr(o);l=comps(E,np.ones(len(co),bool));print('pecas',np.bincount(l)[:20])
g=o.vertex_groups.new(name='p')
for i,p in enumerate(co):g.add([i],.12 if (p[1]<-.29 and p[2]>.72 and abs(p[0])<.07) else .45 if (p[1]<-.18 and p[2]>.70) else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='p';md.vertex_group_factor=1.;bpy.ops.object.modifier_apply(modifier='d');me=o.data;o.vertex_groups.clear()
for i in list(bpy.data.images):
    if i.size[0]>1024:i.scale(1024,1024)
    if i.size[0]:i.pack()
nt=me.materials[0].node_tree;b=[k for k in nt.nodes if k.type=='BSDF_PRINCIPLED'][0];im=[l_.from_node.image for l_ in nt.links if l_.to_socket==b.inputs['Base Color']][0];im.name='mil_BaseColor'
for l_ in list(nt.links):
    if l_.to_socket==b.inputs['Metallic']:nt.links.remove(l_)
b.inputs['Metallic'].default_value=0
# --- boca: corte minimo por baixo dos dentes. referencial: f ao longo do labio para a frente, u para cima
HO=A([0,-.3115,.7855]);HF=A([0,-.79,-.613]);HU=A([0,-.613,.79]);hd=lambda c:np.c_[(c-HO)@HF,c[:,0],(c-HO)@HU];iH=lambda q:Vector(HO+q[0]*HF+A([q[1],0,0])+q[2]*HU)
w_,h_=im.size;px=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h_,w_,4)
co,E=arr(o);F=A([p.vertices[:] for p in me.polygons]);U=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',U);U=U.reshape(-1,3,2);t=U.mean(1);cor=px[(t[:,1]*h_).astype(int)%h_,(t[:,0]*w_).astype(int)%w_,:3]
q=hd(co);fq=q[F].mean(1);LB=lambda f:np.interp(f,[0,.0248,.038,.043,.055],[0,-.0085,-.0095,-.004,-.004])   # altura do labio de baixo
fr=(abs(fq[:,1])<.0175)&(fq[:,0]>.028);d=fq[:,2]-np.where(fr,.003,LB(fq[:,0]));branco=(cor[:,2]>.40*cor[:,0]+.02)&(cor.max(1)>.12);reg=(fq[:,0]>.001)&(abs(fq[:,1])<.045)&(abs(d)<.022);ri=-np.ones(len(F),int);ri[reg]=np.arange(reg.sum());m=reg.sum()
sup=reg&((d>.010)|(branco&(d>-.002)));inf=reg&(d<np.where(fr,-.0035,-.006))&~sup
ed={};r=[];c=[];k=[];nf=np.cross(co[F[:,1]]-co[F[:,0]],co[F[:,2]]-co[F[:,0]]);nf/=np.linalg.norm(nf,axis=1)[:,None]+1e-12
for i in np.where(reg)[0]:
    for a,b_ in((0,1),(1,2),(2,0)):
        e=tuple(sorted((F[i,a],F[i,b_])))
        if e in ed:
            j=ed[e];L=np.linalg.norm(co[e[0]]-co[e[1]]);cv=(co[F[j]].mean(0)-co[F[i]].mean(0))@nf[i];dc=np.abs(cor[i]-cor[j]).sum();w=L*np.exp(-3*dc)*(.4 if cv>2e-4 else 1.);v=int(w*1e6)+20;r+=[ri[i],ri[j]];c+=[ri[j],ri[i]];k+=[v,v]
        else:ed[e]=i
for i in ri[sup]:r.append(m);c.append(i);k.append(10**8)
for i in ri[inf]:r.append(i);c.append(m+1);k.append(10**8)
G=coo_matrix((A(k,np.int32),(r,c)),(m+2,m+2)).tocsr();fl=maximum_flow(G,m,m+1);R_=G-fl.flow;R_.data[R_.data<=0]=0;R_.eliminate_zeros();vis=bfo(R_,m,True,False);cim=np.zeros(m+2,bool);cim[vis]=True;FL=np.zeros(len(F),int);FL[reg]=np.where(cim[:m],1,2);print('boca: labio',(FL==1).sum(),'queixo',(FL==2).sum())
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();uvl=bm.loops.layers.uv.active;lay=bm.verts.layers.int.new('boca');FT={f:FL[f.index] for f in bm.faces};ce=[e for e in bm.edges if len(e.link_faces)==2 and {FT[f] for f in e.link_faces}=={1,2}];S=set(ce);best=[];seen=set()
for e0 in ce:
    if e0 in seen:continue
    st=[e0];seen.add(e0);lp=[]
    while st:
        e=st.pop();lp.append(e)
        for v in e.verts:
            for g in v.link_edges:
                if g in S and g not in seen:seen.add(g);st.append(g)
    if len(lp)>len(best):best=lp
cnt={}
for e in best:
    for v in e.verts:cnt[v]=cnt.get(v,0)+1
print('corte',len(ce),'cadeia',len(best),'pontas',[hd(A(v.co)[None])[0].round(3).tolist() for v,i in cnt.items() if i==1],'nos',sum(i>2 for i in cnt.values()))
bmesh.ops.split_edges(bm,edges=best);bd=[e for e in bm.edges if len(e.link_faces)==1 and FT.get(e.link_faces[0]) in(1,2)];lado={}
for e in bd:
    for v in e.verts:lado.setdefault(v,set()).add(FT[e.link_faces[0]])
print('borda',len(bd),'cantos',sum(len(x)==2 for x in lado.values()))
# paredes escuras por dentro
mb=bpy.data.materials.new('Boca');mb.use_nodes=True;p_=mb.node_tree.nodes['Principled BSDF'];p_.inputs['Base Color'].default_value=(.10,.012,.012,1);p_.inputs['Roughness'].default_value=.7;me.materials.append(mb)
novo={}
for v,x in lado.items():
    p=hd(A(v.co)[None])[0];cn=len(x)==2;r_=[v]
    for t,(kl,dv,rec) in enumerate(((.86,.0015,.004),(.55,.004,.012),(0.,.005,.022))):
        sg=0 if cn else 1 if 1 in x else -1;u=bm.verts.new(iH((max(p[0]-rec,-.004) if not cn else p[0]-.002*(t+1),p[1]*kl,p[2]*(.8,.5,.3)[t]-.004*(t/2)+sg*dv)));u[lay]=3 if cn else 1 if sg>0 else 2;r_.append(u)
    novo[v]=r_
nf0=[]
for e in bd:
    l=e.link_loops[0];a,b_=l.vert,l.link_loop_next.vert
    for i in range(3):
        g=[novo[b_][i],novo[a][i],novo[a][i+1],novo[b_][i+1]];f=bm.faces.new(g);f.smooth=True;f.material_index=1
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.verts.index_update();bm.verts.ensure_lookup_table()
mk=A([v[lay] for v in bm.verts]);sb=np.zeros(len(mk),int);fl_=np.zeros(len(mk),int)
for v,x in lado.items():sb[v.index]=3 if len(x)==2 else 1 if 1 in x else 2
for f,t in FT.items():
    if f.is_valid and t:
        for v in f.verts:fl_[v.index]=t if fl_[v.index]==0 else min(fl_[v.index],t)
bm.verts.layers.int.remove(lay);bm.to_mesh(me);bm.free()
for p in me.polygons:p.use_smooth=True
co,E=arr(o);np.savez('mil/a.npz',co=co,E=E,F=A([p.vertices[:] for p in me.polygons]),mk=mk,sb=sb,fl=fl_,col=color(o));o.name=o.data.name='Thousand_Dragon';bpy.ops.wm.save_as_mainfile(filepath='/root/w/mil/a.blend');print(len(co),len(me.polygons))
