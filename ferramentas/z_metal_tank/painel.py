# painel azul contra a moldura e o resto da lateral, por quadro do Attack: python painel.py arquivo.blend  (fechado = encosta na moldura, so conta com o painel aberto)
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene;o=bpy.data.objects['Z_Metal_Tank'];rg=bpy.data.objects['Z_Metal_Tank_Rig'];gn=[g.name for g in o.vertex_groups]
dm=np.array([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices]);co=np.c_[[v.co[:] for v in o.data.vertices],np.ones(len(dm))];F=np.array([p.vertices[:] for p in o.data.polygons]);a=bpy.data.actions['Attack'];rg.animation_data.action=a;rg.animation_data.action_slot=a.slots[0];S={}
for b in('Hatch.L','Hatch.R','Pod.L','Pod.R'):f=F[(dm==b)[F].all(1)];u,i=np.unique(f,return_inverse=True);S[b]=(u,i.reshape(-1,3).tolist())
M=lambda b:np.array(rg.pose.bones[b].matrix@rg.pose.bones[b].bone.matrix_local.inverted())
for s in'LR':
    r=[]
    for f in range(0,int(a.frame_range[1])+1):
        sc.frame_set(f);rel=np.linalg.inv(M('Pod.'+s))@M('Hatch.'+s);an=np.degrees(np.arccos(np.clip((np.trace(rel[:3,:3])-1)/2,-1,1)));T=[BVHTree.FromPolygons((co[S[b+s][0]]@M(b+s).T)[:,:3].tolist(),S[b+s][1]) for b in('Hatch.','Pod.')];r.append((f,round(an),len(T[0].overlap(T[1]))))
    print('PAINEL',s,'maior com o painel aberto (>10 graus):',max((x for x in r if x[1]>10),key=lambda x:x[2]),[x for x in r if x[2] and x[1]>0][:40])
