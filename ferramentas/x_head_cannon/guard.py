import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial.transform import Rotation as R
bpy.ops.wm.open_mainfile(filepath='rig.blend');o=bpy.data.objects['X_Head_Cannon'];rg=bpy.data.objects['X_Head_Cannon_Rig'];A=np.array
H={b.name:A(b.head_local) for b in rg.data.bones};me=o.data;gn=[g.name for g in o.vertex_groups];dm=[gn[max(v.groups,key=lambda g:g.weight).group] for v in me.vertices];co=A([v.co for v in me.vertices])
def part(n):
    f=[p.vertices[:] for p in me.polygons if all(dm[i] in n for i in p.vertices)];ids=sorted({i for q in f for i in q});m={i:k for k,i in enumerate(ids)};return co[ids],[tuple(m[i] for i in q) for q in f]
E3=lambda e:R.from_euler('ZXY',[e[2],e[0],e[1]],degrees=True)
fv,ff=part(['Forearm.L']);uv,uf=part(['UpperArm.L']);bt={k:BVHTree.FromPolygons([Vector(x) for x in part([k])[0]],part([k])[1]) for k in('Body','Head','Ball')}
tip=A([.262,-.11,.07]);tg=A([.105,-.27,.50]);rng=np.random.default_rng(1)
def cost(p,full=0):
    u,f=E3(p[:3]),E3(p[3:]);el=H['UpperArm.L']+u.apply(H['Forearm.L']-H['UpperArm.L']);q=u*f
    F=el+q.apply(fv-H['Forearm.L']);U=H['UpperArm.L']+u.apply(uv-H['UpperArm.L']);t=el+q.apply(tip-H['Forearm.L'])
    tf=BVHTree.FromPolygons([Vector(x) for x in F],ff);tu=BVHTree.FromPolygons([Vector(x) for x in U],uf)
    c=[len(tf.overlap(bt[k])) for k in bt]+[len(tu.overlap(bt[k])) for k in('Body','Ball')]+[len(tf.overlap(tu))]
    xm=max(0,.012-F[:,0].min());j=.8*sum(c[:3])+.3*max(0,c[3]-CB)+.8*c[4]+.1*max(0,c[5]-CU)+4000*xm+900*((t-tg)**2).sum()**.5*1.+.004*(p[1]**2*4+p[4]**2+p[2]**2+p[5]**2)
    return (j,c,F[:,0].min(),t) if full else j
CB=CU=0;_,c0,_,_=cost(A([0.]*6),1);CB,CU=c0[3],c0[5];print('base',c0)
best=None
for s in range(6):
    p=A([-44,2,-10,-55,0,-10.])+rng.normal(size=6)*[15,3,8,20,10,15];c=cost(p);st=A([10,3,8,12,8,12.])
    for it in range(330):
        q=p+rng.normal(size=6)*st;q=np.clip(q,[-80,-10,-25,-115,-40,-60],[10,8,15,0,40,40]);d=cost(q)
        if d<c:p,c=q,d
        if it%60==59:st*=.65
    if best is None or c<best[0]:best=(c,p)
    print(round(c,1),p.round(1),cost(p,1)[1:])
