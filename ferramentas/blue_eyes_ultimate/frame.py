import numpy as np,json,sys
from scipy.spatial import cKDTree
from scipy.optimize import minimize
S=sys.argv[1];d=np.load(S+'/w/d.npz');co=d['co'];nm=list(d['names']);dm=d['W'].argmax(1)
nz=lambda v:v/np.linalg.norm(v)
HB={'C':('Head','Jaw','Neck'),'L':('LeftHead','LeftHeadJaw','LeftNeck'),'R':('RightHead','RightHeadJaw','RightNeck')}
P0={'C':(.066,-.148,.44),'L':(.181,-.16,.372),'R':(-.035,-.16,.369)}
FR={};L=[]
for k,(a,b,_) in HB.items():
    m=(dm==nm.index(a));p=co[m];t=cKDTree(p);f0=nz(p[np.argmax(np.linalg.norm(p-P0[k],axis=1))]-P0[k])
    best=None
    for ang in np.linspace(-1,1,9):
        l0=nz(np.cross(f0,[0,0,1]));u0=np.cross(l0,f0);n0=l0*np.cos(ang)+u0*np.sin(ang)
        def J(x):
            n=nz(np.array(x[:3]));c=x[3];r=p-2*((p@n)-c)[:,None]*n;q=t.query(r)[0];return np.minimum(q,.01).mean()
        r=minimize(J,[*n0,p.mean(0)@n0],method='Nelder-Mead',options=dict(maxiter=500,xatol=1e-5,fatol=1e-8,initial_simplex=None))
        if best is None or r.fun<best[0]:best=(r.fun,r.x)
    n=nz(best[1][:3]);c=best[1][3]
    if n[0]<0:n=-n;c=-c           # lat = +x (esquerda do monstro)
    f=nz(f0-(f0@n)*n);u=np.cross(f,n);
    if u[2]<0:u=-u
    # origem no plano
    o=np.array(P0[k]);o=o-((o@n)-c)*n
    FR[k]=dict(o=o.tolist(),f=f.tolist(),l=n.tolist(),u=u.tolist());print(k,'simetria',round(best[0],5),'f',f.round(2),'l',n.round(2),'u',u.round(2))
    ce=p.mean(0)+f*.03-u*.02
    for nme,v,up in(('frente',f*.9-u*.25,u),('frente cima',f*.6+u*.7,u),('baixo',f*.5-u*.9,u),('lado+',n*.9+f*.4,u),('lado-',-n*.9+f*.4,u)):
        g=lambda q:[float(q[0]),float(q[2]),float(-q[1])]
        L.append(dict(n=k+' '+nme,cam=g(ce+nz(v)*.26),t=g(ce),upv=g(up)))
json.dump(FR,open(S+'/w/fr.json','w'));json.dump(dict(k=sys.argv[2] if len(sys.argv)>2 else 'b',cols=5,list=L),open(S+'/j3.json','w'))
