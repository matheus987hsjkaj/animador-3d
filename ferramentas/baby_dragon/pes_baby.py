# escorregao dos pes apoiados com a carta parada (Root em 0): python pes_baby.py arquivo.blend
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.context.scene;o=bpy.data.objects['Baby_Dragon'];rg=bpy.data.objects['Baby_Dragon_Rig'];gn=[g.name for g in o.vertex_groups]
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
co=np.array([[*v.co,1] for v in o.data.vertices]);P={s:[(i,[(gn[g.group],g.weight) for g in v.groups]) for i,v in enumerate(o.data.vertices) if gn[max(v.groups,key=lambda g:g.weight).group] in('Foot.'+s,'Toes.'+s)] for s in 'LR'}
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);a={};R=[];alt=[]
    for f in range(N+1):
        sc.frame_set(f);M={};rz=rg.pose.bones['Root'].matrix.translation.z
        for s in 'LR':
            p=np.array([sum(w*(M.setdefault(b,np.array(rg.pose.bones[b].matrix@rg.pose.bones[b].bone.matrix_local.inverted()))@co[i]) for b,w in g)[:3] for i,g in P[s]])
            if abs(rz)<1e-4:
                alt.append((round(float(p[:,2].min()),4),f,s))
                if s in a and a[s][0]==f-1:
                    c=(p[:,2]<.010)&(a[s][1][:,2]<.010)
                    if c.sum()>3:
                        d=float(np.median(np.linalg.norm((p-a[s][1])[c,:2],axis=1)))
                        if d>.003:R.append((s,f,round(d,3)))
                a[s]=(f,p)
    print('PES',ac.name,'mais baixo',min(alt),'mais alto',max(alt),'escorrega',R)
