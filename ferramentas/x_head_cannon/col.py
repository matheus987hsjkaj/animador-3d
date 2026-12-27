# mede cruzamento entre pecas por clipe (faces que se cruzam, descontado o encaixe das juntas): python col.py arquivo.blend [clipes]
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene
rg=bpy.data.objects['X_Head_Cannon_Rig'];o=bpy.data.objects['X_Head_Cannon'];me=o.data;gn=[g.name for g in o.vertex_groups]
dm=[gn[max(v.groups,key=lambda g:g.weight).group] for v in me.vertices];co=[v.co.copy() for v in me.vertices]
G={}
for p in me.polygons:
    s={dm[i] for i in p.vertices}
    if len(s)==1:G.setdefault(s.pop(),[]).append(tuple(p.vertices))
B=list(G);P=[(a,b) for i,a in enumerate(B) for b in B[i+1:]]
T={k:BVHTree.FromPolygons(co,[tuple(f) for f in G[k]]) for k in B}
loc={k:np.array([co[i][:]+(1,) for i in sorted({i for f in G[k] for i in f})]) for k in B};ids={k:{i:n for n,i in enumerate(sorted({i for f in G[k] for i in f}))} for k in B}
fs={k:[tuple(ids[k][i] for i in f) for f in G[k]] for k in B}
from mathutils import Vector
def cnt():
    t={}
    for k in B:
        pb=rg.pose.bones[k];M=np.array(pb.matrix@pb.bone.matrix_local.inverted());v=loc[k]@M.T;t[k]=(BVHTree.FromPolygons([Vector(x[:3]) for x in v],fs[k]),v[:,2].min()-rg.pose.bones['Root'].matrix.translation.z)
    return np.array([len(t[a][0].overlap(t[b][0])) for a,b in P]),{k:t[k][1] for k in B}
for t in rg.animation_data.nla_tracks:t.mute=True
rg.animation_data.action=None
for b in rg.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update();b0,_=cnt()
for ac in bpy.data.actions:
    if sys.argv[2:] and ac.name not in sys.argv[2:]:continue
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);r=[];z=[]
    F=range(0,N+1,2)
    for f in F:sc.frame_set(f);a,h=cnt();r.append(a);z.append(h)
    r=np.array(r);mx=r.max(0);print(ac.name,'alturas min',{k:(round(min(h[k] for h in z),3),F[int(np.argmin([h[k] for h in z]))]) for k in('Ball','Forearm.L','Forearm.R','Cannon.L','Cannon.R')})
    for i in np.argsort(-(mx-b0)):
        if mx[i]>b0[i]+8:print('   ',P[i],'base',b0[i],'max',mx[i],'q',F[int(r[:,i].argmax())],'inicio',r[0,i])
