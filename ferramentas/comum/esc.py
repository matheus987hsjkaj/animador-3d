# folga entre o corpo e o escudo: python esc.py arquivo.blend malha
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);MN=sys.argv[2];sc=bpy.context.scene;rg=bpy.data.objects[MN+'_Rig'];o=bpy.data.objects[MN];s=bpy.data.objects['Shield_FX']
for x in list(bpy.data.objects):
    if x not in(o,rg,s):bpy.data.objects.remove(x)
for c in('Defense','Defense_Idle'):
    ac=bpy.data.actions[c];rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];r=[]
    for f in range(8 if c=='Defense' else 0,int(ac.frame_range[1])+1,2 if c=='Defense' else 6):
        sc.frame_set(f);d=bpy.context.evaluated_depsgraph_get();q=[]
        for x in(o,s):e=x.evaluated_get(d).data;v=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',v);q.append(v.reshape(-1,3))
        a,b=q;m=(abs(a[:,0])<=abs(b[:,0]).max()+.01)&(a[:,2]>b[:,2].min())&(a[:,2]<b[:,2].max());r.append((round(float(a[m,1].min()-b[:,1].max()),3) if m.any() else 9,f))
    print('ESC',c,'menor folga',min(r))
