# cruzamento entre partes, rapido: python colr.py SAIDA.blend passo [clipes] ; um processo por pedaco de quadros
import sys,json,re,os,numpy as np,subprocess as sp
if sys.argv[1]!='_':
    F,PS=sys.argv[1:3];CS=sys.argv[3].split(',') if len(sys.argv)>3 else ['Attack','Idle','Destroy','Summon','Defense_Idle','Damage','Defense'];K=4
    ps=[sp.Popen([sys.executable,__file__,'_',F,PS,','.join(CS),str(k),str(K)],stdout=sp.PIPE,stderr=sp.DEVNULL,text=True) for k in range(K)];R={}
    for p in ps:
        for l in p.communicate()[0].splitlines():
            if l.startswith('@'):
                c,f,b,d=json.loads(l[1:])
                for k,v in d.items():R.setdefault(c,{}).setdefault(k,[]).append((f,v,b.get(k,0)))
    for c in CS:
        o=[]
        for k,l in R.get(c,{}).items():
            l.sort();m=max(l,key=lambda q:q[1])
            if m[1]>m[2]+6:o.append((m[1]-m[2],f"  {k}: max {m[1]} q{m[0]} (repouso {m[2]}) quadros {[q[0] for q in l if q[1]>q[2]+6]}"))
        print('COL',c,'limpo' if not o else '');[print(t) for _,t in sorted(o)[::-1]]
    sys.exit()
_,F,PS,CS,k,K=sys.argv[1:];PS,k,K=int(PS),int(k),int(K)
import bpy;from mathutils.bvhtree import BVHTree
s=open('/root/w/colcc.sh').read();G=json.loads(re.search(r"G='(.*?)'",s)[1]);PR=json.loads(re.search(r"P='(.*?)'",s)[1])
bpy.ops.wm.open_mainfile(filepath=F);sc=bpy.context.scene;o=bpy.data.objects['Copycat'];rg=bpy.data.objects['Copycat_Rig'];n=len(o.data.vertices)
for x in list(bpy.data.objects):
    if x not in(o,rg):bpy.data.objects.remove(x)
gn=[g.name for g in o.vertex_groups];J=np.zeros((n,4),int);W=np.zeros((n,4));co=np.ones((n,4))
for v in o.data.vertices:
    co[v.index,:3]=v.co
    for i,g in enumerate(sorted(v.groups,key=lambda g:-g.weight)[:4]):J[v.index,i]=g.group;W[v.index,i]=g.weight
dm=np.array(gn)[J[:,0]];FC=np.array([p.vertices[:] for p in o.data.polygons]);S={}
for q in {a for p in PR for a in p}:f=FC[np.isin(dm,G[q])[FC].all(1)];u,i=np.unique(f,return_inverse=True);S[q]=(u,i.reshape(-1,3).tolist())
INV=[np.array(rg.data.bones[g].matrix_local.inverted()) for g in gn]
def conta():
    M=np.stack([(np.array(rg.pose.bones[g].matrix)@INV[i])[:3] for i,g in enumerate(gn)]);p=np.einsum('nk,nkij,nj->ni',W,M[J],co);T={q:BVHTree.FromPolygons(p[u].tolist(),f) for q,(u,f) in S.items()};r={}
    for a,b in PR:
        l=len(T[a].overlap(T[b]))
        if l:r[f'{a}x{b}']=l
    return r
rg.animation_data.action=None
for b in rg.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update();b0=conta()
for c in CS.split(','):
    ac=bpy.data.actions[c];rg.animation_data.action=ac;rg.animation_data.action_slot=ac.slots[0]
    for f in list(range(0,int(ac.frame_range[1])+1,PS))[k::K]:sc.frame_set(f);print('@'+json.dumps([c,f,b0,conta()]),flush=True)
