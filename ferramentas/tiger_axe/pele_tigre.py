# pele em numpy + cruzamentos (usado por pose_tigre.py e cruza_tigre.py)
import sys;_av=sys.argv;sys.argv=['x','/tmp/z'];exec(open('/root/w/anim_tigre.py').read().split("if __name__=='__main__'")[0]);sys.argv=_av
from mathutils.bvhtree import BVHTree
_z=np.load('/root/w/tigre/w.npz');W_=_z['W'];BN_=[str(k) for k in _z['BN']]
FC=A([p.vertices[:] for p in o.data.polygons])
def pele(P,f=0,N=1,sec=None):
    Q,X,S=solve({k:np.atleast_1d(A(v,float)) for k,v in P.items()},f,N)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*(sec[b] if sec else S.get(b,I))
    r=np.zeros((len(co),3))
    for i,b in enumerate(BN_):
        m=W_[:,i]>0
        if m.any():r[m]+=W_[m,i,None]*(X[b]+Q[b].apply(co[m]-H[b]))
    return r
GR=dict(machado=['Axe'],maoR=['Hand.R'],anteR=['Forearm.R'],bicR=['UpperArm.R'],padR=['Pad.R'],maoL=['Hand.L','Fingers.L','Thumb.L'],anteL=['Forearm.L'],bicL=['UpperArm.L'],padL=['Pad.L'],cabeca=['Head','Jaw'],tronco=['Spine','Chest','Hips'],saia=['SkirtF1','SkirtF2','SkirtB1','SkirtB2'],pL=['Thigh.L','Shin.L','Foot.L','Toes.L'],pR=['Thigh.R','Shin.R','Foot.R','Toes.R'])
PRS=[(a,b) for a,b in (l.split('-') for l in 'machado-maoL machado-anteL machado-bicL machado-padL machado-cabeca machado-tronco machado-saia machado-pL machado-pR machado-padR machado-bicR machado-anteR maoR-tronco maoR-cabeca maoR-pR maoR-saia maoR-padR maoR-padL maoR-pL anteR-tronco anteR-cabeca anteR-padR anteR-saia anteR-pR bicR-tronco bicR-padR maoL-tronco maoL-cabeca maoL-padL maoL-padR maoL-pL maoL-pR maoL-saia maoL-maoR maoL-anteR anteL-tronco anteL-cabeca anteL-padL anteL-saia anteL-pL bicL-tronco bicL-padL padL-cabeca padR-cabeca cabeca-tronco pL-pR'.split())]
ST={}
for k,b in GR.items():
    f_=FC[np.isin(dm,b)[FC].all(1)];u_,iv_=np.unique(f_,return_inverse=True);ST[k]=(u_,iv_.reshape(-1,3).tolist())
def cruz(p):
    T_={k:BVHTree.FromPolygons(p[u].tolist(),f) for k,(u,f) in ST.items()};return A([len(T_[a].overlap(T_[b])) for a,b in PRS],int)
C0_=cruz(co)
