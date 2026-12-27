# mede o quanto a pele estica em relacao ao repouso: python estica.py arquivo.blend malha -> por clipe, arestas esticadas e onde
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);MN=sys.argv[2];sc=bpy.context.scene;o=bpy.data.objects[MN];rg=bpy.data.objects[MN+'_Rig'];gn=[g.name for g in o.vertex_groups];n=len(o.data.vertices)
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
W=np.zeros((n,len(gn)));co=np.ones((n,4))
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
dm=np.array(gn)[W.argmax(1)];E=np.array([e.vertices[:] for e in o.data.edges]);L0=np.linalg.norm(co[E[:,0],:3]-co[E[:,1],:3],axis=1);us=[i for i in range(len(gn)) if W[:,i].any()]
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];best=None
    for f in range(0,int(ac.frame_range[1])+1,3):
        sc.frame_set(f);M=np.zeros((n,3,4))
        for i in us:pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
        p=np.einsum('nij,nj->ni',M,co);L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1);k=(L/np.maximum(L0,1e-4)>1.7)&(L-L0>.006);s=float((L-L0)[k].sum())
        if best is None or s>best[0]:q=E[k].ravel();b,c=np.unique(dm[q],return_counts=True);best=(round(s,2),f,int(k.sum()),round(float((L-L0).max()),3),dict(sorted(zip(b.tolist(),c.tolist()),key=lambda t:-t[1])[:6]),co[q,:3].mean(0).round(2).tolist() if len(q) else [])
    print('ESTICA',ac.name,'soma',best[0],'quadro',best[1],'arestas',best[2],'maior',best[3],best[4],best[5])
