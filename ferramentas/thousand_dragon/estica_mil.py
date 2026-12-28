# mede quanto a pele estica em cada parte, em todos os clipes: python T/estica_mil.py arquivo.blend -> razao do comprimento das arestas em relacao ao modelo parado (p99 e maior), com o quadro pior
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);o=bpy.data.objects['Thousand_Dragon'];rg=o.parent;sc=bpy.context.scene;gn=[g.name for g in o.vertex_groups];n=len(o.data.vertices)
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
W=np.zeros((n,len(gn)));co=np.ones((n,4));E=np.array([e.vertices[:] for e in o.data.edges])
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
dm=np.array(gn)[W.argmax(1)];us=[i for i in range(len(gn)) if W[:,i].any()];L0=np.linalg.norm(co[E[:,0],:3]-co[E[:,1],:3],axis=1);ok=L0>.004
PT={'asas':('Wing',),'cabeca':('Head','Jaw'),'pescoco':('Neck',),'tronco':('Hips','Spine','Chest'),'bracos':('UpperArm','Forearm','Hand','Fingers','Claws'),'pernas':('Thigh','Shin','Foot','Toes'),'cauda':('Tail',)}
M_={k:ok&(np.array([d.startswith(v) for d in dm])[E].any(1)) for k,v in PT.items()}
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];R={k:(0,0,0,None) for k in PT}
    for f in range(0,int(ac.frame_range[1])+1,3):
        sc.frame_set(f);M=np.zeros((n,3,4))
        for i in us:pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
        p=np.einsum('nij,nj->ni',M,co);r=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)/np.maximum(L0,1e-9)
        for k,m in M_.items():
            i=np.where(m)[0][r[m].argmax()]
            if r[i]>R[k][1]:R[k]=(round(float(np.percentile(r[m],99)),2),round(float(r[i]),2),f,tuple(co[E[i,0],:3].round(2).tolist()))
    print('ESTICA',ac.name,' '.join(f'{k} {v[0]}/{v[1]} q{v[2]} {v[3]};' for k,v in R.items()))
