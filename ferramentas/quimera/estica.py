# mede pele esticada: maior alongamento das arestas por parte, em cada clipe. python estica.py arquivo.blend malha
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);MN=sys.argv[2];sc=bpy.context.scene;o=bpy.data.objects[MN];rg=bpy.data.objects[MN+'_Rig'];gn=[g.name for g in o.vertex_groups];n=len(o.data.vertices)
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
W=np.zeros((n,len(gn)));co=np.ones((n,4))
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
dm=np.array(gn)[W.argmax(1)];E=np.array([e.vertices[:] for e in o.data.edges]);L0=np.linalg.norm(co[E[:,0],:3]-co[E[:,1],:3],axis=1);ok=L0>.004;E,L0=E[ok],L0[ok];pe=np.array([k.split('.')[0].rstrip('0123456789') for k in dm])[E[:,0]]
used=[i for i in range(len(gn)) if W[:,i].any()]
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);mx=np.zeros(len(E));qf=np.zeros(len(E),int)
    for f in range(0,N+1,3):
        sc.frame_set(f);M=np.zeros((n,3,4))
        for i in used:pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
        p=np.einsum('nij,nj->ni',M,co);r=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)/L0;k=r>mx;mx[k]=r[k];qf[k]=f
    print('ESTICA',ac.name,{str(k):(round(float(np.percentile(mx[pe==k],99)),2),int((mx[pe==k]>1.8).sum()),int(qf[pe==k][mx[pe==k].argmax()])) for k in np.unique(pe) if np.percentile(mx[pe==k],99)>1.35})
