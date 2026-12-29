# velocidade do corpo (percentil 95 dos vertices, em alturas por segundo) e recuo do quadril: python vel.py arquivo.blend malha
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);MN=sys.argv[2];sc=bpy.context.scene;o=bpy.data.objects[MN];rg=bpy.data.objects[MN+'_Rig'];gn=[g.name for g in o.vertex_groups];n=len(o.data.vertices)
W=np.zeros((n,len(gn)));co=np.ones((n,4))
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
co_=co[::3];W=W[::3];us=[i for i in range(len(gn)) if W[:,i].any()];alt=np.ptp(co[:,2])
def pos():
    M=np.zeros((len(co_),3,4))
    for i in us:pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
    return np.einsum('nij,nj->ni',M,co_)
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);P=[];h=[]
    for f in range(N+1):sc.frame_set(f);P.append(pos());h.append(rg.pose.bones['Hips'].matrix.translation.y)
    P=np.array(P);v=np.percentile(np.linalg.norm(np.diff(P,axis=0),axis=2),95,axis=1)*30/alt;h=np.array(h);print('VEL',ac.name,'pico',v.max().round(1),'q',int(v.argmax()),'mediana',np.median(v).round(2),'recuo %',((h.max()-h[0])/alt*100).round(1),'q',int(h.argmax()),'avanco %',((h[0]-h.min())/alt*100).round(1),'q',int(h.argmin()),'topo ini/fim',P[0][:,2].max().round(3),P[-1][:,2].max().round(3),'altura',alt.round(3))
