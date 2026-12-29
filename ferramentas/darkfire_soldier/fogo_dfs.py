# fogo de verdade: tira a chama esculpida da espada, encolhe as linguas esculpidas das pernas (viram relevo em brasa), solta os ossos delas e faz a pele de fogo brilhar por conta propria. dfs/rig.blend -> dfs/rigf.blend
import bpy,numpy as np,bmesh
from PIL import Image as PI,ImageDraw
from scipy.ndimage import gaussian_filter as gf,maximum_filter as mxf
A=np.array;D='/root/w/dfs'
bpy.ops.wm.open_mainfile(filepath=D+'/rig.blend');o=bpy.data.objects['Darkfire_Soldier'];rg=bpy.data.objects['Darkfire_Soldier_Rig'];me=o.data;gn=[g.name for g in o.vertex_groups]
n=len(me.vertices);W=np.zeros((n,len(gn)));co=A([v.co for v in me.vertices])
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
dm=A([gn[i] for i in W.argmax(1)]);ix={k:i for i,k in enumerate(gn)}
# linguas esculpidas: ficam com um terco da altura e passam para o osso da perna
RELEVO=.24
for b in rg.data.bones:
    if not b.name.startswith('Flame') or b.name not in ix:continue
    h,t=A(b.head_local),A(b.tail_local);d=(t-h)/np.linalg.norm(t-h);w=W[:,ix[b.name]].copy();s=np.maximum((co-h)@d,0);co-=np.outer(s*(1-RELEVO)*np.clip(w*1.15,0,1),d);W[:,ix[b.parent.name]]+=w;W[:,ix[b.name]]=0
me.vertices.foreach_set('co',co.ravel())
o.vertex_groups.clear()
for j,k in enumerate(gn):
    if k.startswith(('Flame','SwFire')):continue
    g=o.vertex_groups.new(name=k)
    for i in np.where(W[:,j]>1e-4)[0]:g.add([int(i)],float(W[i,j]),'REPLACE')
bpy.context.view_layer.objects.active=rg;rg.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for b in list(rg.data.edit_bones):
    if b.name.startswith(('Flame','SwFire')):rg.data.edit_bones.remove(b)
bpy.ops.object.mode_set(mode='OBJECT')
# brilho proprio da pele de fogo: a cor pintada vira temperatura (vermelho escuro -> laranja -> amarelo claro)
uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2);T=1024;m=PI.new('L',(T,T));dr=ImageDraw.Draw(m);baixo=np.isin(dm,[k for k in gn if k.split('.')[0] in('Thigh','Shin','Foot','Toes','Hips') or k.startswith('Flame')])
for p in me.polygons:
    if baixo[list(p.vertices)].sum()>=2:q=uv[list(p.loop_indices)]*T;q=[(float(a),float(T-b)) for a,b in q];dr.polygon(q,fill=255,outline=255)
mk=A(m)/255.;c=A(PI.open(D+'/cor.jpg').convert('RGB'))/255.;mx,mn=c.max(2),c.min(2);sa=(mx-mn)/np.maximum(mx,1e-3);g=np.clip((sa-.66)/.14,0,1);mk=np.minimum(mxf(mk,9),mxf(g,3));print('pele de fogo: parte da textura',round(float((mk>.5).mean()),3),'saturacao mediana',round(float(np.median(sa[mk>.5])),2))
t=np.clip((c[...,1]/np.maximum(c[...,0],1e-3)-.22)/.55,0,1);t=np.clip(.62*t+.38*np.clip((c[...,0]-.55)/.4,0,1),0,1);lo=gf(t,14);t=np.clip(lo*.94+(t-lo)*1.7,0,1)
cor=np.stack([np.interp(t,[0,.25,.5,.75,1],k) for k in([.20,.52,.88,1.,1.],[.01,.05,.18,.46,.80],[.0,.0,.004,.03,.24])],-1)
def grava(nome,a):a=(np.clip(a,0,1)*255+.5).astype('u1');PI.fromarray(a).save(f'{D}/{nome}.jpg',quality=92);i=bpy.data.images.load(f'{D}/{nome}.jpg');i.name=nome;i.pack();return i
em=grava('Brasa',cor*mk[...,None]);bs=grava('CorCorpo',c*(1-.45*mk[...,None]))
mt=me.materials[0];b=[k for k in mt.node_tree.nodes if k.type=='BSDF_PRINCIPLED'][0]
for k in mt.node_tree.nodes:
    if k.type=='TEX_IMAGE':k.image=bs
x=mt.node_tree.nodes.new('ShaderNodeTexImage');x.image=em;mt.node_tree.links.new(x.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.
# a chama da espada e uma peca solta: sai inteira
bm=bmesh.new();bm.from_mesh(me);sw=[v for v in bm.verts if dm[v.index].startswith('SwFire')];bmesh.ops.delete(bm,geom=sw,context='VERTS');bm.to_mesh(me);bm.free();bpy.ops.outliner.orphans_purge(do_recursive=True)
print('chama da espada: saem',len(sw),'vertices; corpo',len(me.vertices),len(me.polygons),'ossos',len(rg.data.bones));bpy.ops.wm.save_as_mainfile(filepath=D+'/rigf.blend')
# raio das pernas para as chamas
for s in 'LR':
    for a,b_ in(('Thigh','Shin'),('Shin','Foot')):
        h,t_=[A(rg.data.bones[f'{k}.{s}'].head_local) for k in(a,b_)];d=(t_-h);L=np.linalg.norm(d);d/=L;q=co[dm==f'{a}.{s}'];u=(q-h)@d;r=np.linalg.norm(q-h-np.outer(u,d),axis=1);print(a,s,h.round(3),t_.round(3),[(k,round(float(np.percentile(r[abs(u/L-k)<.12],80)),3)) for k in(.1,.4,.7,.95) if (abs(u/L-k)<.12).any()])
q=co[(dm=='Hips')];print('quadril',q.min(0).round(3),q.max(0).round(3),'pe',co[np.isin(dm,['Foot.L','Toes.L'])].min(0).round(3),co[np.isin(dm,['Foot.L','Toes.L'])].max(0).round(3))
