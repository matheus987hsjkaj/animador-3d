# mede o .blend: blender -b -P w/confere.py -- arquivo clipe,clipe
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=a[0]);sc=bpy.context.scene;rg=bpy.data.objects['Sagan_Rig'];o=bpy.data.objects['Sagan'];sh=bpy.data.objects['Shield_FX']
for x in list(bpy.data.objects):
    if x not in(o,rg,sh):bpy.data.objects.remove(x)
gn=[g.name for g in o.vertex_groups];dm=np.array([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices]);F=np.array([p.vertices[:] for p in o.data.polygons])
def sub(ns):
    f=F[np.isin(dm,ns)[F].all(1)];u,i=np.unique(f,return_inverse=True);return u,i.reshape(-1,3).tolist()
CB=['Hips','Body','Jaw','Eye.C','Eye.L','Eye.R','Fur.B','Fur.L','Fur.R'];G={'corpo':sub(CB)}
for s in'LR':G['mao'+s]=sub([k+'.'+s for k in('Hand','Fingers','Tips','Thumb')]);G['ante'+s]=sub(['Forearm.'+s]);G['pe'+s]=sub(['Foot.'+s,'Toes.'+s]);G['canela'+s]=sub(['Shin.'+s])
PR=[('corpo',k+s) for k in('mao','ante','pe') for s in'LR']+[('maoL','maoR'),('maoL','anteR'),('anteL','maoR'),('anteL','anteR'),('maoL','peL'),('maoR','peR'),('peL','peR')]
def pts(x):
    e=x.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;v=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',v);return v.reshape(-1,3)
def poe(c):ac=bpy.data.actions[c];rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];return int(ac.frame_range[1])
poe('Idle');sc.frame_set(0);I0=pts(o).copy();poe('Defense_Idle');sc.frame_set(0);D0=pts(o).copy()
E=np.array([e.vertices[:] for e in o.data.edges]);r0=np.array([v.co for v in o.data.vertices]);L0=np.linalg.norm(r0[E[:,0]]-r0[E[:,1]],axis=1)
for c in a[1].split(','):
    N=poe(c);cr={};desl={};ant=None;chao=(9,0);folga=(9,0);est=(0,0,'');bmax=(0,0)
    for f in range(N+1):
        sc.frame_set(f);p=pts(o)
        if f==0:P0=p.copy()
        rz=rg.pose.bones['Root'].matrix.translation.z
        for s in'LR':
            u=np.where(dm=='Toes.'+s)[0]
            if ant is not None:
                k=(p[u,2]-rz<.012)&(ant[u,2]-rz<.012)
                if k.sum()>3:
                    d=float(np.median(np.linalg.norm((p-ant)[u][k][:,:2],axis=1)))
                    if d>.003:desl.setdefault(s,[]).append((f,round(d,3)))
        m=float(p[:,2].min()-rz)
        if m<chao[0]:chao=(round(m,3),f)
        if f%2==0:
            T={k:BVHTree.FromPolygons(p[u].tolist(),t) for k,(u,t) in G.items()}
            for x,y in PR:
                n=len(T[x].overlap(T[y]))
                if n>4:cr.setdefault(x+'x'+y,[]).append((f,n))
            L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1);q=np.where((L-L0)>.03)[0]
            if len(q)>est[0]:est=(len(q),f,str(set(dm[E[q,0]])))
        if c.startswith('Defense') and f>=8:
            b=pts(sh);k=(abs(p[:,0])<=abs(b[:,0]).max()+.01)&(p[:,2]>b[:,2].min())&(p[:,2]<b[:,2].max());folga=min(folga,(round(float(p[k,1].min()-b[:,1].max()),3),f))
        if f in(0,N):topo=round(float(p[:,2].max()),3);print(c,f,'topo',topo,'x Idle0',round(float(abs(p-I0).max()),5),'x DefIdle0',round(float(abs(p-D0).max()),5),'x q0',round(float(abs(p-P0).max()),5))
        ant=p.copy()
    print(' CHAO',chao,'DESLIZE',desl,'FOLGA',folga,'ESTICA',est);print(' CRUZ',{k:(max(v,key=lambda t:t[1]),len(v)) for k,v in cr.items()})
