# mede pele esticada: python estica.py arquivo.blend [clipes] -> por clipe, arestas da asa e do corpo que passam de 1,35x (ou 0,5x) e onde
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene;o=bpy.data.objects['Red_Eyes'];rg=bpy.data.objects['Red_Eyes_Rig'];gn=[g.name for g in o.vertex_groups];n=len(o.data.vertices)
W=np.zeros((n,len(gn)));co=np.ones((n,4))
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
E=np.array([e.vertices[:] for e in o.data.edges]);dm=np.array(gn)[W.argmax(1)];L0=np.linalg.norm(co[E[:,0],:3]-co[E[:,1],:3],axis=1);used=[i for i in range(len(gn)) if W[:,i].any()];ok=L0>.004
for x in list(bpy.data.objects):
    if x is not rg:bpy.data.objects.remove(x)
for c in (sys.argv[2].split(',') if len(sys.argv)>2 else ['Idle','Summon','Attack','Defense','Damage','Destroy']):
    ac=bpy.data.actions[c];rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];pi=(0,0);R=np.ones(len(E))
    for f in range(0,int(ac.frame_range[1])+1,3):
        sc.frame_set(f);M=np.zeros((n,3,4))
        for i in used:pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
        p=np.einsum('nij,nj->ni',M,co);r=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)/L0;k=(r>1.35)&ok;pi=max(pi,(int(k.sum()),f));R=np.maximum(R,np.where(ok,r,1))
    k=R>1.35;u,q=np.unique(['/'.join(sorted({dm[a],dm[b]})) for a,b in E[k]],return_counts=True);s=np.argsort(-q)[:7];w=np.array([d.startswith('Wing') for d in dm])[E].any(1)
    print('ESTICA',c,'pior quadro',pi,'maximo asa',round(R[w].max(),2),'corpo',round(R[~w].max(),2),{str(u[i]):int(q[i]) for i in s})
