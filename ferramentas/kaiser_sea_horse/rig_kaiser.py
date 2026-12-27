import sys;sys.path.insert(0,'/root/w')
from riglib import *
FASE=sys.argv[1] if len(sys.argv)>1 else ''
bpy.ops.wm.open_mainfile(filepath='kaiser/a.blend');o=bpy.data.objects['Kaiser_Sea_Horse']
P0,P1=A([.2695,-.170,.066]),A([.2903,.178,.905]);U=(P1-P0)/np.linalg.norm(P1-P0)
EL,WL=A([.228,.0,.604]),A([.272,-.030,.478]);ER,WR=A([-.222,-.008,.604]),A([-.224,-.062,.484])
def mask():
    co,E=arr(o);col=color(o);x,y,z=co.T;r,g,b=col.T;t=(co-P0)@U;ds=np.linalg.norm(co-P0-np.outer(t,U),axis=1)
    gold=(g>b*1.25)&(r>b*1.1)&(x>.19)&(ds<.095)
    low=((t<.325)|((t<.37)&(ds>.045)))&(ds<.115)&(x>.2)&(y>-.2);tip=np.argmin(np.linalg.norm(co-P0,axis=1));l=comps(E,low);low&=l==l[tip]
    shaft=(ds<.0205)&(t>.30)&(t<.56)&(x>.2)&((z>.485)|(z<.365))
    fd,_=seg(co,EL,WL);up=(t>.535)&(ds<.08)&(x>.2)&(gold|(ds<.022)|(t>.66)|(ds<fd*.62));tp=np.argmin(np.linalg.norm(co-P1,axis=1));l=comps(E,up|shaft);up&=l==l[tp]
    L=low|shaft|up
    M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(co),)*2).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
    for _ in range(3):
        f=M@L.astype(float)/dg;L=(L&(f>.3))|((~L)&(f>.6)&~((z>.365)&(z<.475)&(t<.5)))
    l=comps(E,L);u,c=np.unique(l[L],return_counts=True)
    for q,k in zip(u,c):
        if k<15:L[l==q]=False
    return co,E,col,L,t,ds

from scipy.sparse.csgraph import maximum_flow,breadth_first_order
def mincut(co,E,a,b,reg):
    """menor contorno que separa a de b dentro de reg; devolve mascara do lado de a"""
    n=len(co);e=E[reg[E[:,0]]&reg[E[:,1]]];c=np.maximum((np.linalg.norm(co[e[:,0]]-co[e[:,1]],axis=1)*1e5).astype(np.int32),1);S,T=n,n+1;ia,ib=np.where(a&reg)[0],np.where(b&reg)[0];big=2*10**8
    r=np.r_[e[:,0],e[:,1],np.full(len(ia),S),ib];q=np.r_[e[:,1],e[:,0],ia,np.full(len(ib),T)];w=np.r_[c,c,np.full(len(ia)+len(ib),big)].astype(np.int32)
    G=coo_matrix((w,(r,q)),(n+2,n+2)).tocsr();f=maximum_flow(G,S,T);R=(G-f.flow).tocsr();R.data[R.data<0]=0;R.eliminate_zeros();o_,_=breadth_first_order(R,S);m=np.zeros(n+2,bool);m[o_]=True;print('corte minimo',f.flow_value/1e5);return m[:n]
co,E,col,L,t,ds=mask();x,y,z=co.T
hand=(x>.2)&(z>.36)&(z<.47)&~L&(ds<.065)&(t<.47)
nb=np.zeros(len(co),bool);LL=L|hand
corta(o,L,~L&~hand)                          # lanca solta do antebraco (fica presa so na mao)
co,E=arr(o);x,y,z=co.T
fr,_=seg(co,ER,WR)
a=(((fr<.05)&(z<.60)&(z>.50))|((x<-.27)&(z>.40)&(z<.75))|((x<-.19)&(z<.46)&(z>.40)&(y<-.07)&(y>-.13)&(x>-.26)))
b=((abs(x)<.07)&(z<.62))|((z<.36)&(x>-.21)&(x<.0))|((x>-.13)&(x<0)&(z<.60)&(y<-.09)&(z>.5))
m=mincut(co,E,a,b,(z<.625)&(x<.02));e=E[m[E[:,0]]!=m[E[:,1]]];e=e[(co[e][:,:,2]<.62).all(1)];ce=co[e].mean(1);print('arestas da ponte',len(e),ce.mean(0).round(3) if len(e) else '',ce.std(0).round(3) if len(e) else '')
reg=(z<.625)&(x<.02);corta(o,m&reg,~m&reg)
co,E,col,L,t,ds=mask();x,y,z=co.T;r,g,b=col.T;n=len(co)
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,-.02,.46),(0,-.015,.54)),('Spine','Hips',(0,-.012,.555),(0,-.01,.64)),('Chest','Spine',(0,-.01,.65),(0,-.01,.76)),('Neck','Chest',(0,-.035,.785),(0,-.05,.83)),('Head','Neck',(0,-.05,.835),(0,-.07,.93))]
for s,q in(('L',1),('R',-1)):
    el,wr=(EL,WL) if s=='L' else (ER,WR)
    B+=[('Shoulder.'+s,'Chest',(.04*q,-.009,.715),(.15*q,-.009,.715)),('Pad.'+s,'Shoulder.'+s,(.15*q,-.009,.715),(.21*q,-.009,.80)),('UpperArm.'+s,'Shoulder.'+s,(.152*q,-.009,.712),tuple(el)),('Forearm.'+s,'UpperArm.'+s,tuple(el),tuple(wr)),
     ('Hand.'+s,'Forearm.'+s,tuple(wr),(.274,-.04,.41) if s=='L' else (-.208,-.09,.415)),('Thigh.'+s,'Hips',(.083*q,-.02,.43),(.106*q,-.032,.288)),('Shin.'+s,'Thigh.'+s,(.106*q,-.032,.288),(.145*q,.002,.07)),('Foot.'+s,'Shin.'+s,(.145*q,.002,.07),(.183*q,-.055,.022)),('Toes.'+s,'Foot.'+s,(.183*q,-.055,.022),(.205*q,-.11,.01)),
     ('Skirt.'+s,'Hips',(.085*q,-.07,.55),(.145*q,-.085,.44))]
B+=[('Lance','Hand.L',tuple(P0+U*.40),tuple(P0+U*.30)),('Buckler','Forearm.R',(-.27,-.03,.53),(-.32,-.03,.53)),('SkirtF','Hips',(0,-.095,.54),(0,-.12,.38)),('SkirtB','Hips',(0,.05,.53),(0,.10,.38))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B}
l=comps(E,np.ones(n,bool));u,c=np.unique(l,return_counts=True)
for q,k in zip(u,c):print('ilha',k,co[l==q].min(0).round(2),co[l==q].max(0).round(2))
pad={s:np.zeros(n,bool) for s in'LR'}
for q,k in zip(u,c):
    m=l==q
    if 300<k<2000 and co[m][:,2].min()>.6 and not L[m].any():pad['L' if co[m][:,0].mean()>0 else 'R']|=m
P_=pad['L']|pad['R'];rest=~(P_|L);D=lambda k:seg(co,H[k],T[k])
reg=(z<.615);l=comps(E,reg);ar_={}
for s_,p_ in(('L',WL),('R',WR)):
    d_=np.where(reg&~L,np.linalg.norm(co-p_,axis=1),9);q=l[d_.argmin()];ar_[s_]=reg&(l==q);print('braco',s_,ar_[s_].sum(),co[ar_[s_]].min(0).round(2),co[ar_[s_]].max(0).round(2))
sd={}
f=lambda k,rad,a=.25,b=.75:(lambda d,t:(d<rad)&(t>a)&(t<b)&rest)(*D(k))
sd['Hips']=rest&(abs(x)<.055)&(z>.43)&(z<.52)&(y>-.075)&(y<.04)
sd['Spine']=rest&(abs(x)<.06)&(z>.565)&(z<.63);sd['Chest']=rest&((abs(x)<.09)&(z>.67)&(z<.76)|((y>.03)&(z>.68)))
sd['Neck']=rest&(abs(x)<.03)&(z>.785)&(z<.81)&(y<-.05)&(y>-.1);sd['Head']=rest&(z>.845)&(abs(x)<.07)&(y<-.045)
for s,q in(('L',1),('R',-1)):
    X=x*q;sd['UpperArm.'+s]=f('UpperArm.'+s,.055,.35,.75);sd['Forearm.'+s]=f('Forearm.'+s,.05,.2,.7);sd['Hand.'+s]=f('Hand.'+s,.06,.35,1.1)&(z<.445);sd['Thigh.'+s]=f('Thigh.'+s,.06,.45,.8);sd['Shin.'+s]=rest&(X>.06)&(z>.10)&(z<.26);sd['Foot.'+s]=f('Foot.'+s,.05,.3,.8);sd['Toes.'+s]=f('Toes.'+s,.05,.35,1.1)
    sd['Skirt.'+s]=rest&(X>.10)&(X<.2)&(y<-.075)&(z>.45)&(z<.585)
for k in list(sd):
    s_=k[-1]
    if k[:-2] in('Forearm','Hand'):sd[k]&=ar_[s_]
    elif k[:-2]!='UpperArm':sd[k]&=~(ar_['L']|ar_['R'])
bg=(z>.825)&(y<-.02)&(abs(x)>.075)&(abs(x)<.2)&(b>g*1.25);sd['Head']|=rest&bg;sd['Chest']|=rest&(abs(x)>.055)&(z>.775)&~bg&~((y<-.02)&(z>.82));sd['Chest']|=rest&(z>.80)&(y>-.02)&(abs(x)<.2);sd['Neck']&=y<-.04
sd['Buckler']=rest&((ar_['R']&(D('Forearm.R')[0]>.058)&(D('Hand.R')[0]>.062)&~((x>-.235)&(y<-.05)&(z>.385)))|((x<-.285)&(z>.38)));sd['UpperArm.R']&=~sd['Buckler']
sd['SkirtF']=rest&(abs(x)<.03)&(y<-.085)&(z>.37)&(z<.53);sd['SkirtB']=rest&(abs(x)<.15)&(y>.04)&(z>.33)&(z<.497)&~ar_['R']
for k in sd:
    if sd[k].sum()<8:print('POUCA SEMENTE',k,sd[k].sum())
E3_=E[rest[E[:,0]]&rest[E[:,1]]];K,lb,_=rotula(co,E3_,sd);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in lb]]=1
W[L]=0;W[L,ix['Lance']]=1
for s in'LR':W[pad[s]]=0;W[pad[s],ix['Pad.'+s]]=1
W=limpa(E,W,mn=20);dm=W.argmax(1);rig=np.zeros(n,bool)
for k in('Lance','Pad.L','Pad.R','Buckler','Head'):rig|=dm==ix[k]
it=np.full(n,6)
for k,v in {'Hand.L':3,'Hand.R':3,'Skirt.L':5,'Skirt.R':5,'SkirtF':5,'SkirtB':5,'Spine':10,'Neck':8,'Toes.L':4,'Toes.R':4,'UpperArm.L':6,'UpperArm.R':6}.items():it[dm==ix[k]]=v
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.save('kaiser/lab.npy',dm);np.savez('kaiser/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
from collections import Counter
par={b_[0]:b_[1] for b_ in B};c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes estranhas',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0]})
monta(o,B,W,BN,'Kaiser_Sea_Horse','kaiser/rig.blend')
