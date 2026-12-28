# rig do Z-Metal Tank: canhoes separados no pescoco (tampa), corpo e as duas laterais (esteira+para-lama) rigidos,
# conexoes corpo-lateral com peso suave. uso (em /root/w): python rig_tank.py  -> tank/rig.blend
import bpy,sys,numpy as np
sys.path.insert(0,'/root/w')
from riglib import arr,corta,comps,monta
A=np.array
bpy.ops.wm.open_mainfile(filepath='tank/a.blend')
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices))
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def eixo(q):
    p=A([.086*q,.008,.371]);a=A([.036*q,.055,.101]);a/=np.linalg.norm(a);return p,a
T0=-.015  # pescoco (raio ~1 cm)
def canhao(co,q,folga=0.):
    p,a=eixo(q);v=co-p;t=v@a;r=np.linalg.norm(v-t[:,None]*a,axis=1);return (t>T0+folga)&(r<.05)&(t<.30)
co,E=arr(o);g=canhao(co,1)|canhao(co,-1);print('canhao',g.sum())
corta(o,g,~g,liso=2)
co,E=arr(o);n=len(co);x,y,z=co.T;ax=abs(x)
# canhao = componente conexo que tem o pescoco para cima
lab=np.zeros(n,int);cl=comps(E,np.ones(n,bool))
for q,k in((1,3),(-1,4)):
    m=canhao(co,q,-.004);ids,ct=np.unique(cl[m],return_counts=True)
    for i,c in zip(ids,ct):
        if c>.5*(cl==i).sum():lab[cl==i]=k
    print('canhao',q,(lab==k).sum())
BN=['Root','Body','Pod.L','Pod.R','Gun.L','Gun.R'];W=np.zeros((n,len(BN)))
for k,b in((3,4),(4,5)):W[lab==k,b]=1
rest=lab==0
w=ss(ax,.118,.152)  # 0 = corpo, 1 = lateral
w[(z<.11)&(ax>.13)]=1
W[rest,1]=1-w[rest];W[rest&(x>0),2]=w[rest&(x>0)];W[rest&(x<=0),3]=w[rest&(x<=0)]
print('mistos',((W[:,1]>.02)&(W[:,1]<.98)).sum())
NZ={}
for q,s in((1,'L'),(-1,'R')):
    p,a=eixo(q);pv=p+a*T0;m=lab==(3 if q==1 else 4);t=(co[m]-p)@a;NZ[s]=(pv,a,t.max()-T0)
    print(s,'pivo',pv.round(3),'comprimento',round(t.max()-T0,3))
B=[('Root',None,(0,0,0),(0,0,.08)),('Body','Root',(0,-.02,.21),(0,-.02,.31)),('Pod.L','Root',(.30,0,.13),(.30,0,.23)),('Pod.R','Root',(-.30,0,.13),(-.30,0,.23))]
for s in'LR':pv,a,L=NZ[s];B.append(('Gun.'+s,'Body',tuple(pv),tuple(pv+a*L)))
monta(o,B,W,BN,'Z_Metal_Tank','tank/rig.blend')
np.save('tank/lab.npy',np.where(lab>0,lab-1,(W[:,1]<.5).astype(int)))
