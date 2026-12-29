# procura braco sem cruzamento numa pose: python busca_baby.py NOME_DA_POSE (GUARD, LOW, SENTA...) -> melhores (a, cotovelo) perto do atual
import sys,re,json,itertools;alvo_=sys.argv[1];sys.argv=['anim_baby.py','baby/x','sem_fx','sem_glb'];exec(open('/root/w/anim_baby.py').read().replace("if __name__=='__main__':","if 0:"))
from mathutils.bvhtree import BVHTree
s_=open('colbaby.sh').read();G=json.loads(re.search(r"G='(.*?)'",s_).group(1));n=len(co);Wm=np.zeros((n,len(gn)))
for v in o.data.vertices:
    for g in v.groups:Wm[v.index,g.group]=g.weight
FC=A([p.vertices[:] for p in o.data.polygons]);S_={k:FC[np.isin(dm,b)[FC].all(1)] for k,b in G.items()}
def pos(P):
    Q,X,S=solve(P)
    for b,p,*_ in SEC:X[b]=X[p]+Q[p].apply(H[b]-H[p]);Q[b]=Q[p]*S.get(b,I)
    r=np.zeros((n,3))
    for i,g in enumerate(gn):
        k=Wm[:,i]>0
        if k.any():r[k]+=Wm[k,i,None]*(X[g]+Q[g].apply(co[k]-H[g]))
    return r
base={**globals()[alvo_]};R_=[]
a0,e0=A(base['aL'],float),base['eL'][0];print('atual',a0,e0)
for da in itertools.product((-12,-6,0,6),(-6,0,6,12),(-24,-12,0,12,24),(-20,-10,0)):
    a=a0+da[:3];e=e0+da[3];P=curve([(0,{**base,'aL':tuple(a),'aR':tuple(a),'eL':(e,),'eR':(e,)}),(1,base)])(0);p=pos(P).tolist();T_={k:BVHTree.FromPolygons(p,S_[k].tolist()) for k in('bracoL','cabeca','torso','bracoR','pernaL','peL')};c=[len(T_['bracoL'].overlap(T_[k])) for k in('cabeca','torso','bracoR','pernaL','peL')]
    R_.append((sum(c),float(np.linalg.norm(da)),a.tolist(),e,c))
R_.sort(key=lambda r:(r[0]>4,r[0] if r[0]>4 else r[1]));[print(r) for r in R_[:7]]
