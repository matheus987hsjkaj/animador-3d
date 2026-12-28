# pes: deslize no chao e altura; loops e trocas. python chao.py arquivo.blend malha
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);MN=sys.argv[2];sc=bpy.context.scene;o=bpy.data.objects[MN];rg=bpy.data.objects[MN+'_Rig'];gn=[g.name for g in o.vertex_groups];n=len(o.data.vertices)
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
W=np.zeros((n,len(gn)));co=np.ones((n,4))
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for g in v.groups:W[v.index,g.group]=g.weight
dm=np.array(gn)[W.argmax(1)];used=[i for i in range(len(gn)) if W[:,i].any()]
def pos():
    M=np.zeros((n,3,4))
    for i in used:
        pb=rg.pose.bones[gn[i]];M+=W[:,i,None,None]*np.array(pb.matrix@pb.bone.matrix_local.inverted())[None,:3]
    return np.einsum('nij,nj->ni',M,co)
ends={}
for ac in bpy.data.actions:
    rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);prev=None;sl=[];mn=(9,0);vel=[];acel=(0,0);pp=None
    for f in range(N+1):
        sc.frame_set(f);p=pos();rz=rg.pose.bones['Root'].matrix.translation.z
        if f in(0,N):ends[ac.name,'i' if f==0 else 'f']=p
        zz=p[:,2].min()-rz
        if zz<mn[0]:mn=(round(float(zz),4),f)
        if prev is not None:
            for s in'LR':
                m=(dm=='Toes.'+s)|(dm=='Foot.'+s);c=m&(p[:,2]-rz<.010)&(prev[:,2]-prz<.010)
                if c.sum()>3:
                    d=np.median(np.linalg.norm((p-prev)[c,:2],axis=1))
                    if d>.003:sl.append((s,f,round(float(d),3)))
            if pp is not None:
                a=np.percentile(np.linalg.norm(p-2*prev+pp,axis=1),99);acel=max(acel,(round(float(a),3),f))
            pp=prev
        prev,prz=p,rz
    print('CHAO',ac.name,'menor z',mn,'deslizes',sl[:14],'tranco max',acel)
D=lambda a,b:round(float(np.linalg.norm(ends[a]-ends[b],axis=1).max()),5)
print('TROCAS','loop Idle',D(('Idle','i'),('Idle','f')),'loop DefIdle',D(('Defense_Idle','i'),('Defense_Idle','f')),'Def->DefIdle',D(('Defense','f'),('Defense_Idle','i')),*[f"{k} ini {D((k,'i'),('Idle','i'))}" for k in('Attack','Damage','Defense','Destroy')],*[f"{k} fim {D((k,'f'),('Idle','i'))}" for k in('Attack','Damage','Summon')],*[f"{k} {t} {D((k,t[0]),('Idle','i'))}" for k in sorted({q for q,_ in ends}-{'Idle','Defense_Idle','Attack','Damage','Defense','Destroy','Summon'}) for t in('ini','fim')],'Destroy fim z max',round(float(ends['Destroy','f'][:,2].max()),3),'Summon ini z max',round(float(ends['Summon','i'][:,2].max()),3))
