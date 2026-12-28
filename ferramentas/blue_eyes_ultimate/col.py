# mede por clipe: chao, pes, escudo e cruzamento entre pecas distantes (contra a pose de repouso)
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);nm=sys.argv[2];sc=bpy.context.scene;rg=bpy.data.objects['Rig'];o=bpy.data.objects['BlueEyesUltimate'];me=o.data;gn=[g.name for g in o.vertex_groups]
dm=np.array([gn[max(v.groups,key=lambda g:g.weight).group] for v in me.vertices]);F=[tuple(p.vertices) for p in me.polygons]
def sel(fn):ok=np.array([fn(x) for x in dm]);return [f for f in F if ok[list(f)].all()],ok
G={'asaE':sel(lambda x:x.startswith('Wing') and x[-1]=='L' and x[4]>'1'),'asaD':sel(lambda x:x.startswith('Wing') and x[-1]=='R' and x[4]>'1'),
 'cabC':sel(lambda x:x in('HeadC','JawC')),'cabE':sel(lambda x:x in('HeadL','JawL')),'cabD':sel(lambda x:x in('HeadR','JawR')),
 'bracoE':sel(lambda x:x in('Forearm.L','Hand.L')),'bracoD':sel(lambda x:x in('Forearm.R','Hand.R')),'pernas':sel(lambda x:x[:4] in('Thig','Shin','Foot')),'cauda':sel(lambda x:x.startswith('Tail') and int(x[4:])>3),
 'tronco':sel(lambda x:x in('Hips','Spine','Chest')),'pescE':sel(lambda x:x[:5]=='NeckL' and x[5]>'2'),'pescC':sel(lambda x:x[:5]=='NeckC' and x[5]>'2'),'pescD':sel(lambda x:x[:5]=='NeckR' and x[5]>'2')}
P=[('asaE','asaD'),('asaE','cabE'),('asaE','cabC'),('asaE','bracoE'),('asaE','pernas'),('asaE','cauda'),('asaE','pescE'),('asaD','cabD'),('asaD','cabC'),('asaD','bracoD'),('asaD','pernas'),('asaD','cauda'),('asaD','pescD'),
 ('cabC','cabE'),('cabC','cabD'),('cabE','cabD'),('cabE','pescC'),('cabD','pescC'),('cabE','tronco'),('cabD','tronco'),('cabC','tronco'),('cabE','bracoE'),('cabD','bracoD'),('bracoE','tronco'),('bracoD','tronco'),('bracoE','pernas'),('bracoD','pernas'),('cauda','pernas'),('cauda','tronco')]
ac=bpy.data.actions[nm];rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0];N=int(ac.frame_range[1]);res={};zz=[];ft=[];ym=[]
fL,fR=[np.isin(dm,['Foot.'+s]) for s in'LR'];st=max(2,N//24)
for f in range(0,N+1,st):
    sc.frame_set(f);ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh();c=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',c);c=c.reshape(-1,3);ob.to_mesh_clear()
    i=c[:,2].argmin();zz.append((round(float(c[i,2]),3),f,dm[i]));ft.append([*c[fL].mean(0),*c[fR].mean(0)])
    if nm.startswith('Defense'):
        k=(abs(c[:,0])<.225)&(c[:,2]>.2)&(c[:,2]<.8);j=np.where(k)[0][c[k][:,1].argmin()];ym.append((round(float(c[j,1]),3),f,dm[j]))
    T={k:BVHTree.FromPolygons(c.tolist(),v[0]) for k,v in G.items()}
    for a,b in P:
        n=len(T[a].overlap(T[b]))
        if n:res.setdefault(a+'x'+b,[]).append((f,n))
ft=np.array(ft);print('##',nm,'chao min',min([z for z in zz if not(nm=='Destroy' and z[1]>74 or nm=='Summon' and z[1]<80)]),'| pes andam (mm/1000)',(np.ptp(ft,axis=0)).max().round(4),'| escudo em y=-0.74, corpo min y',min(ym) if ym else '');print('  cruz',{k:(max(v,key=lambda q:q[1]),'quadros',v[0][0],v[-1][0]) for k,v in res.items()})
