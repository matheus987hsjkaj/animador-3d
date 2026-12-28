# pesos e esqueleto do Inseto: a.blend + d.npz + seg.npz -> rig.blend. placas rigidas, so as juntas sao macias
import sys;sys.path.insert(0,'/root/w')
import bpy,numpy as np
from riglib import *
d=np.load('d.npz');co,E,col=d['co'],d['E'],d['col'];q=np.load('seg.npz');l,K=q['l'],[str(k) for k in q['K']];x,y,z=co.T;n=len(co)
st=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
B=[('Root',None,(0,0,0),(0,0,.1)),('Hips','Root',(0,.06,.43),(0,.07,.50)),('Spine','Hips',(0,.07,.50),(0,.065,.60)),('Chest','Spine',(0,.065,.60),(0,.03,.74)),
 ('Head','Chest',(0,.025,.745),(0,.0,.90)),('Jaw','Head',(0,-.045,.775),(0,-.14,.715)),('Flap.B','Chest',(0,.095,.735),(0,.155,.61))]
for S,m in(('L',1),('R',-1)):
    p=lambda *v:(v[0]*m,*v[1:])
    B+=[('Collar.'+S,'Chest',p(.115,.01,.765),p(.258,-.008,.848)),('Flap.'+S,'Chest',p(.080,-.055,.680),p(.047,-.075,.555))]
    el,wr,ti=((.272,.078,.578),(.343,.014,.452),(.360,-.005,.395)) if m>0 else ((.232,.118,.632),(.290,.028,.500),(.348,-.160,.190))
    B+=[('UpperArm.'+S,'Chest',p(.163,.020,.712),p(*el)),('Forearm.'+S,'UpperArm.'+S,p(*el),p(*wr)),('Hand.'+S,'Forearm.'+S,p(*wr),p(*ti)),
     ('Thigh.'+S,'Hips',p(.075,.055,.392),p(.218,.040,.335)),('Shin.'+S,'Thigh.'+S,p(.218,.040,.335),p(.238,.035,.112)),('Foot.'+S,'Shin.'+S,p(.238,.035,.112),p(.268,-.012,.055)),('Toes.'+S,'Foot.'+S,p(.268,-.012,.055),p(.315,-.09,.012))]
B+=[('Fingers.L','Hand.L',(.362,-.004,.397),(.385,-.006,.360)),('Tips.L','Fingers.L',(.380,-.006,.362),(.340,-.012,.328)),('Thumb.L','Hand.L',(.316,-.020,.420),(.308,-.03,.360))]
BN=[b[0] for b in B];ix={b:i for i,b in enumerate(BN)};W=np.zeros((n,len(BN)))
for i,k in enumerate(K):W[l==i,ix['Chest' if k=='Collar' else k]]=1
h=W[:,ix['Hand.L']]>.5;th=h&(x<.325)&(z<.42)&(z>.352);fi=h&~th&(z<.397);tp=fi&((z<.352)|((x<.352)&(z<.368)))
for m_,k in((th,'Thumb.L'),(fi,'Fingers.L'),(tp,'Tips.L')):W[m_]=0;W[m_,ix[k]]=1
print('polegar',th.sum(),'dedos',fi.sum(),'pontas',tp.sum())
lk=A(K)[l];it=np.full(n,2);it[np.isin(lk,('Head','Collar','Chest'))]=3;it[np.isin(lk,('Hand.L','Foot.L','Foot.R','Toes.L','Toes.R','Spine'))]=4
lam=(lk=='Hand.R')&(z<.47);W=suaviza(E,W,it,lam)
# abdome: dobra ao longo do tubo
sp=lk=='Spine';u=st((z-.485)/.10);W[sp]=0;W[sp,ix['Hips']]=(1-u[sp])*.6;W[sp,ix['Chest']]=u[sp]*.75;W[sp,ix['Spine']]=1-W[sp,ix['Hips']]-W[sp,ix['Chest']]
# gola: pontas dos ombros e abas soltas
co_=lk=='Collar';a=abs(x)
def move(k,w):
    W[:]*=(1-w)[:,None];W[:,ix[k]]+=w
for S,m in(('L',1),('R',-1)):
    move('Collar.'+S,co_*st((x*m-.105)/.075)*(z>.66));move('Flap.'+S,co_*(y<-.02)*st((.69-z)/.07)*(x*m>0)*st((.125-a)/.03))
move('Flap.B',co_*(y>.07)*st((.745-z)/.08)*st((.11-a)/.05))
# mandibula
cb=(lk=='Head')&(y<.0);dy,dz=-(y+.045),-(z-.775);an=np.degrees(np.arctan2(dz,dy));r=np.hypot(dy,dz);jw=st((an-4)/9)*(1-st((an-72)/35))*st((r-.012)/.045)*cb
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();M=diags(1/np.maximum(A(M.sum(1)).ravel(),1))@M
for _ in range(2):jw=.5*jw+.5*(M@jw)
de=cb&(col.min(1)>.22);c=comps(E,de)
for k in np.unique(c[de]):
    i=de&(c==k)
    if i.sum()<80:jw[i]=np.round(jw[i].mean())
move('Jaw',jw);print('mandibula',(jw>.5).sum())
W=quatro(W/W.sum(1)[:,None])
bpy.ops.wm.open_mainfile(filepath='/root/w/a.blend');o=bpy.data.objects['Inseto'];im=bpy.data.images['inseto_BaseColor'];im.scale(1024,1024);im.pack()
m=o.data.materials[0];b=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.75;b.inputs['Metallic'].default_value=0
print('links',[(k.from_node.type,k.to_socket.name) for k in m.node_tree.links])
monta(o,B,W,BN,'Inseto','/root/w/rig.blend')
