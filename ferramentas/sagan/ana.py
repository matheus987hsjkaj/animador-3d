import numpy as np
exec(open('w/plot.py').read().split("c=co[F].mean(1)")[0])
c=co[F].mean(1);col=d['col'];E=d['E']
lim=((fc[:,1]>fc[:,0]*1.15)|((fc[:,2]>fc[:,1]*1.5)&(fc[:,2]>fc[:,0]*1.05)))
print('faces membro',lim.sum())
vl=np.zeros(len(co));np.add.at(vl,F.ravel(),np.repeat(lim,3));k=np.bincount(F.ravel(),minlength=len(co));vl=vl/k>.5
m=vl&(co[:,0]>.18)&(co[:,1]<-.02)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components as cc
L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);G=coo_matrix((L,(E[:,0],E[:,1])),(len(co),)*2).tocsr()
e=E[vl[E].all(1)];n,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(co),)*2),False);sz=np.bincount(l)
for q in np.argsort(-sz)[:6]:i=l==q;print('comp',sz[q],co[i].min(0).round(3),co[i].max(0).round(3))
np.savez('w/seg.npz',vl=vl,l=l)
def linha(q,seed,st):
    i=np.where(l==q)[0];s=i[np.argmin(np.linalg.norm(co[i]-seed,axis=1))];D=dijkstra(G,False,s)[i]
    for a in np.arange(0,D.max(),st):
        b=i[(D>=a)&(D<a+st)]
        if len(b):print(round(a,3),len(b),co[b].mean(0).round(3),(np.ptp(co[b],axis=0)/2).round(3))
o=np.argsort(-sz)[:4]
for q in o:
    b=co[l==q].mean(0);print('---',b.round(2));linha(q,[.25*np.sign(b[0]),-.09,.57] if b[2]>.25 else [.12*np.sign(b[0]),0,.28],.03)
S=[view((0,2,1),-1,((-.33,.33),(.2,.8)),c[:,1]<0),view((1,2,0),1,((-.3,-.0),(.2,.48)),c[:,0]<0),view((0,2,1),-1,((.17,.5),(.1,.65))),view((0,2,1),-1,((0,.33),(0,.3)),(c[:,2]<.3)&lim)]
from PIL import Image
W=Image.new('RGB',(1800,1700));[W.paste(s.resize((900,int(s.height))),(i%2*900,i//2*850)) for i,s in enumerate(S)];W.save('w/seg.png')
