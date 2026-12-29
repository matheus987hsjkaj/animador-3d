# rotulos das pecas: corpo, cabelo, ombreiras, fogo da espada
import sys;sys.path[:0]=['/root/w/s','/root/w']
from cls import *
o,co,E,col,hu,sa,va=abre_('/root/w/dfs/a.blend');me=o.data;n=len(co);x,y,z=co.T;ax=abs(x)
isl=comps(E,np.ones(n,bool));FE=isl==np.bincount(isl).argmin()
nrm=np.zeros(n*3);me.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1);el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml
pele=(hu>8)&(hu<30)&(sa>.42)&(sa<.75);loiro=(hu>36)&(hu<54)&(sa>.45)&(sa<.78)&(va>.42);tira=(hu>190)&(hu<250)&(z>.5)
esc=(sa<.5)&(va<.36)&~tira;verm=((hu<9)|(hu>340))&(sa>.60)&(va<.75)
pd=(ax>.068)&(z>.70)&(z<.84)&(esc|verm)&(y>-.07)
sd={'Corpo':~FE&((pele&(z<.80)&(z>.55)&(ax<.10)|tira|pele&(z<.72))|(z<.55)|~loiro&~verm&~esc&(z<.835)&(z>.76)&(ax<.095)&(ax>.045)&(nrm[:,2]>.3)&(y<.06)),'Cab':loiro&(z>.70)&(ax<.13)|(z>.86)}
for s,q in(('L',1),('R',-1)):sd['Omb'+s]=pd&(x*q>0)
cl=np.where(loiro,0,np.where(esc|verm,1,2));pen=1+60*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.02,0,.5)+14*(cl[E[:,0]]!=cl[E[:,1]])
K,l,D=rotula(co,E,sd,pen);L=A(K)[l];L[FE]='Fogo'
print({k:int((L==k).sum()) for k in set(L)},'repetidas',int((sum(v.astype(int) for v in sd.values())>1).sum()))
