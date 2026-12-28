import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
co,E=arr(o);n=len(co);x,y,z=co.T
me=o.data;col=np.zeros((n,3));k=np.zeros(n);mt=np.zeros(n,int)
uv=me.uv_layers.active.data
IM={}
for i,m in enumerate(me.materials):
    im=[q.image for q in m.node_tree.nodes if q.type=='TEX_IMAGE'][0];w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px);IM[i]=px.reshape(h,w,4)
for p in me.polygons:
    us=A([uv[l].uv[:] for l in p.loop_indices]);c=us.mean(0);P=IM[p.material_index];h,w=P.shape[:2]
    for l,u in zip(p.loop_indices,us):
        q=u*.8+c*.2;v=me.loops[l].vertex_index;col[v]+=P[int(q[1]*h)%h,int(q[0]*w)%w,:3];k[v]+=1;mt[v]|=1<<p.material_index
col/=np.maximum(k,1)[:,None]
_,pc=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),False)
np.savez(sys.argv[2],co=co,E=E,col=col,mt=mt,pc=pc)
