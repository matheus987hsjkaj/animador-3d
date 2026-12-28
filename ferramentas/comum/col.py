# mede cruzamento entre partes por clipe: python col.py arquivo.blend malha armadura '{"nome":["osso",..]}' '[["a","b"],..]' clipe[,clipe]
import bpy,sys,json,numpy as np
from mathutils.bvhtree import BVHTree
F,MN,G,PR,CS=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),json.loads(sys.argv[4]),sys.argv[5].split(',')
bpy.ops.wm.open_mainfile(filepath=F);sc=bpy.context.scene;o=bpy.data.objects[MN];rg=bpy.data.objects[MN+'_Rig'];me=o.data;gn=[g.name for g in o.vertex_groups];n=len(me.vertices)
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
W=np.zeros((n,len(gn)));co=np.ones((n,4))
for v in me.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
dm=np.array(gn)[W.argmax(1)];FC=np.array([p.vertices[:] for p in me.polygons]);S={}
for k,b in G.items():
    m=np.isin(dm,b)[FC].all(1);f=FC[m];u,inv=np.unique(f,return_inverse=True);S[k]=(u,inv.reshape(-1,3).tolist())
used=[i for i,g in enumerate(gn) if W[:,i].any()]
def pos():
    M=np.zeros((n,3,4))
    for i in used:
        pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
    return np.einsum('nij,nj->ni',M,co)
def cnt():
    p=pos();T={k:BVHTree.FromPolygons(p[u].tolist(),f) for k,(u,f) in S.items()};r=[]
    for a,b in PR:
        q=T[a].overlap(T[b]);r.append(len(q))
    return r
rg.animation_data.action=None
for b in rg.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update();b0=np.array(cnt())
for c in CS:
    ac=bpy.data.actions[c];rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);fr=list(range(0,N+1,2));r=[]
    for f in fr:sc.frame_set(f);r.append(cnt())
    r=np.array(r);print('COL',c,'|',' ; '.join(f"{a}x{b}: repouso {b0[i]} max {r[:,i].max()} q{fr[r[:,i].argmax()]} (quadros>{'%d'%(b0[i]+6)}: {[f for f,v in zip(fr,r[:,i]) if v>b0[i]+6][:24]})" for i,(a,b) in enumerate(PR) if r[:,i].max()>b0[i]+6))
