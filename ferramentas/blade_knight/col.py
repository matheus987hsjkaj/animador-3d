# mede cruzamento de malhas por clipe: python col.py arquivo.blend
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene
rg=bpy.data.objects['BladeKnight_Rig'];o=bpy.data.objects['BladeKnight'];me=o.data;gn=[g.name for g in o.vertex_groups]
dm=[gn[max(v.groups,key=lambda g:g.weight).group] for v in me.vertices]
F=[tuple(p.vertices) for p in me.polygons]
def sel(names):return [f for f in F if all(dm[i] in names for i in f)]
leg=['Thigh.L','Thigh.R','Shin.L','Shin.R'];tor=['Hips','Spine','Chest','Head','Neck']
G={'saiaLD':sel(['Skirt.L','Skirt.R']),'saiaF':sel(['SkirtF']),'saiaB':sel(['SkirtB1','SkirtB2']),'perna':sel(leg),'espada':sel(['Sword']),'escudo':sel(['Shield']),'corpo':sel(leg+tor+['Skirt.L','Skirt.R','SkirtF','SkirtB1','SkirtB2','Pad.L','Pad.R','UpperArm.L','UpperArm.R']),'corpo2':sel(leg+tor+['Skirt.L','Skirt.R','SkirtF','SkirtB1','SkirtB2','Shield','Pad.L','UpperArm.L','Forearm.L'])}
P=[('saiaLD','perna'),('saiaF','perna'),('saiaB','perna'),('espada','corpo2'),('escudo','corpo')]
only=sys.argv[2:] 
def cnt():
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh();co=[v.co.copy() for v in m.vertices];ob.to_mesh_clear()
    T={k:BVHTree.FromPolygons(co,G[k]) for k in {x for p in P for x in p}};return [len(T[a].overlap(T[b])) for a,b in P]
for t in rg.animation_data.nla_tracks:t.mute=True
print('pares',P)
for ac in bpy.data.actions:
    if only and ac.name not in only:continue
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];r=[]
    N=int(ac.frame_range[1]);st=3
    for f in range(0,N+1,st):sc.frame_set(f);r.append(cnt())
    r=np.array(r);print(ac.name,'base',r[0],'max',r.max(0),'quadro',(r.argmax(0)*st));
    if only:print(np.c_[np.arange(0,N+1,st),r].tolist())
