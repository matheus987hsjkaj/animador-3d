# separa lingua, dentes, boca por dentro, cabo e folhas (na malha original, antes de arredondar). grava tomate/p.npz e, com "ver", um .blend colorido
import sys;sys.path.insert(0,'/root/w')
from riglib import *
def partes(co,col,E,F):
    n=len(co);r,g,b=col.T;x,y,z=co.T
    fn=np.cross(co[F[:,1]]-co[F[:,0]],co[F[:,2]]-co[F[:,0]]);nrm=np.zeros((n,3))
    for k in range(3):np.add.at(nrm,F[:,k],fn)
    nrm/=np.maximum(np.linalg.norm(nrm,axis=1),1e-12)[:,None]
    M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
    el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
    conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml;pen=1+30*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.04,0,.5)
    sd={}
    dente=(b>r*.85)&(g>r*.6)&(y<0)&(z<.50)&(z>.12)
    sd['dente']=dente
    sd['lingua']=((b>r*.42)&(g<r*.35)&(r>.2)&(z<.45)&(y<-.12))|((y<-.345)&(z<.34))
    sd['cabo']=(g>r*.95)&(b<g*.6)&(z>.74)
    sd['folha']=(g>r*1.15)&(b<g*.6)&(z<.715)&(z>.55)
    dentro=(np.einsum('ij,ij->i',nrm,co-A([0,.1,.35]))<0)&(y<.05)&(z<.45)&(z>.12)&(abs(x)<.34)&(r<.32)&(b<r*.5)&(g<r*.5)
    sd['boca']=dentro&~sd['lingua']
    sd['pele']=((y>.0)&(g<r*.8))|((z<.10)&(y>-.33))|((z>.47)&(y<0)&(r>.35)&(g<r*.5))|((r>.42)&(b<r*.3)&(g<r*.45)&(y>-.34))
    sd['pele']&=~(sd['lingua']|sd['boca'])
    K,l,_=rotula(co,E,sd,pen);W=np.eye(len(K))[l];W=limpa(E,W,mn=30);return K,W.argmax(1),nrm,M,dg
if __name__=='__main__':
    d=np.load('tomate/d.npz');co,col,E,F=[d[k] for k in('co','col','E','F')];K,l,nrm,M,dg=partes(co,col,E,F);print(K,np.bincount(l));np.savez('tomate/p.npz',K=K,l=l,nrm=nrm)
    bpy.ops.wm.open_mainfile(filepath='tomate/a0.blend');o=bpy.data.objects['Mystic_Tomato'];PAL=A([[.8,.8,.9],[1,.1,.8],[.1,.6,.1],[.6,.9,.1],[.1,.1,.5],[.8,.25,.1]]);ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((len(co),4));c[:,:3]=PAL[l];ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='tomate/ver.blend')
