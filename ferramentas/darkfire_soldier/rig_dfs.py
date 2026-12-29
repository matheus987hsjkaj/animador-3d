# Darkfire Soldier: esqueleto e pesos do zero (o FBX veio sem ossos). uso: python rig_dfs.py
import sys;sys.path[:0]=['/root/w/s','/root/w']
from cls import *
o,co,E,col,hu,sa,va=abre_('/root/w/dfs/b.blend');n=len(co);x,y,z=co.T;ax=abs(x);pz=np.load('/root/w/dfs/pecas.npz');PC,dome=pz['peca'],pz['dome']
nz_=lambda v:A(v,float)/np.linalg.norm(v);ss=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1));S_=A([-1,1,1]);UM=A([1,1,1])
pele=(hu>8)&(hu<30)&(sa>.42)&(sa<.75);C=PC=='Corpo';CB=PC=='Cab';FE=PC=='Fogo'
# ---- juntas medidas em fatias da malha (z para cima, frente = -y; esquerda dele = +x; espada na mao esquerda)
SH,EL,WR,HT=A([.128,.020,.765]),A([.196,.031,.634]),A([.2400,-.004,.517]),A([.254,-.018,.462])
HP,KN,AN,TO,EN=A([.066,.000,.492]),A([.100,-.002,.312]),A([.127,.044,.080]),A([.163,-.022,.020]),A([.182,-.066,.010])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,.004,.500),(0,.004,.555)),('Spine','Hips',(0,.010,.585),(0,.012,.640)),('Chest','Spine',(0,.012,.650),(0,.014,.760)),('Neck','Chest',(0,.020,.795),(0,.014,.835)),('Head','Neck',(0,.008,.848),(0,-.004,.94))]
for s,q in(('L',UM),('R',S_)):
    B+=[('Shoulder.'+s,'Chest',tuple(A([.030,.016,.770])*q),tuple(SH*q)),('Pad.'+s,'Shoulder.'+s,tuple(A([.108,.016,.775])*q),tuple(A([.165,.012,.815])*q)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH*q),tuple(EL*q)),('Forearm.'+s,'UpperArm.'+s,tuple(EL*q),tuple(WR*q)),('Hand.'+s,'Forearm.'+s,tuple(WR*q),tuple(HT*q)),
        ('Thigh.'+s,'Hips',tuple(HP*q),tuple(KN*q)),('Shin.'+s,'Thigh.'+s,tuple(KN*q),tuple(AN*q)),('Foot.'+s,'Shin.'+s,tuple(AN*q),tuple(TO*q)),('Toes.'+s,'Foot.'+s,tuple(TO*q),tuple(EN*q))]
B+=[('Sword','Hand.L',(.255,-.022,.470),(.262,-.075,.420))]
SF=A([(.272,-.045,.420),(.295,-.060,.330),(.300,-.085,.235),(.270,-.115,.140)])
for i in range(3):B.append((f'SwFire{i+1}','Sword' if i==0 else f'SwFire{i}',tuple(SF[i]),tuple(SF[i+1])))
DD={'Index':((-.272,-.030,.467),(-.0,0,0),1788),'Middle':((-.274,-.014,.467),0,1960),'Ring':((-.270,.001,.467),0,304),'Pinky':((-.262,.014,.471),0,2249),'Thumb':((-.2245,-.018,.488),0,6449)};DP={}
for k,(b,_,t) in DD.items():
    b,t=A(b),co[t];m=(b+t)/2+(A([-.0045,0,0]) if k!='Thumb' else A([.003,-.002,0]));DP[k]=(b,m,t);B+=[(k+'1','Hand.R',tuple(b),tuple(m)),(k+'2',k+'1',tuple(m),tuple(t))]
# cabelo: tres cadeias atras e duas mechas na frente
HC={'HairC':A([(0,.098,.870),(0,.122,.820),(0,.128,.770),(.001,.133,.720)]),'HairL':A([(.050,.092,.862),(.068,.108,.818),(.066,.120,.778),(.050,.126,.742)]),'HairR':A([(-.050,.092,.862),(-.068,.108,.818),(-.066,.120,.778),(-.050,.126,.742)]),
    'LockL':A([(.050,-.030,.868),(.051,-.048,.825),(.044,-.058,.785)]),'LockR':A([(-.048,-.030,.868),(-.049,-.048,.825),(-.042,-.058,.785)])}
for k,P in HC.items():
    for i in range(len(P)-1):B.append((f'{k}{i+1}','Head' if i==0 else f'{k}{i}',tuple(P[i]),tuple(P[i+1])))
# linguas de fogo das pernas e da cintura: pontas salientes da malha
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1);M=diags(1/dg)@M;s_=co.copy()
for _ in range(60):s_=.5*s_+.5*(M@s_)
v_=co-s_;sal=np.linalg.norm(v_,axis=1);f=C&(z<.66)&(hu<60)&(sa>.7)&~((ax>.175)&(z>.4)&(sa<.8));conv=np.einsum('ij,ij->i',co-M@co,v_)>0
q=[i for i in np.where(f&conv&(sal>.0165)&(v_[:,2]>.007)&(z>.045))[0]];q.sort(key=lambda i:-sal[i]);TP=[]
nr=np.zeros(n*3);o.data.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3);G=graph(co,E);dq=dijkstra(G,False,q,limit=.020);q=[i for i,d_ in zip(q,dq) if np.linalg.norm(nr[d_<.020].mean(0))<.62]   # so pontas finas
for i in q:
    if all(np.linalg.norm(co[i]-co[j])>.034 for j in TP) and len(TP)<30:TP.append(i)
DT=dijkstra(G,False,TP);print('linguas',len(TP));LG=[]
for k,i in enumerate(TP):
    m=(DT[k]<.050)&C;d=nz_(v_[i]);p=(co-co[i])@d;L_=min(max(.030,1.25*sal[i]),.055);LG.append((co[i]-d*L_,co[i].copy(),i));print(k,co[i].round(3),'dir',d.round(2),'L',round(L_,3))
BN0=[b[0] for b in B];
for k,(b,t,i) in enumerate(LG):B.append((f'Flame{k:02d}',None,tuple(b),tuple(t)))   # o pai entra depois dos pesos
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
def poe(m,**k):
    W[m]=0
    for b_,v in k.items():W[m,ix[b_.replace('_','.')]]+=np.broadcast_to(v,(n,))[m]
def cadeia(m,P,nomes,pai,larg,W=W):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];D=[];S=[]
    for i in range(len(P)-1):d,t=seg(co,P[i],P[i+1]);tl=((co-P[i])@(P[i+1]-P[i]))/((P[i+1]-P[i])@(P[i+1]-P[i]));t=np.where((i==0)&(tl<0),tl,t);D.append(d);S.append(L[i]+t*(L[i+1]-L[i]))
    D=A(D);k=np.exp(-(D-D.min(0))/.006);s=(k*A(S)).sum(0)/k.sum(0);c=[ss((s-L[i]+larg)/(2*larg)) for i in range(len(nomes))]+[np.zeros(n)];R=np.zeros((n,len(BN)));R[:,ix[pai]]=1-c[0]
    for i,k_ in enumerate(nomes):R[:,ix[k_]]=np.clip(c[i]-c[i+1],0,1)
    return R,D.min(0)
# ---- corpo: tronco x bracos x pernas por distancia na pele
sm=E[C[E[:,0]]&C[E[:,1]]];azul=(hu>190)&(hu<250)
lam=C&(x>.12)&(z<.47)&(y<.02)&(((azul|(sa<.25))&(va>.35)));ouro=C&(hu>36)&(hu<60)&(x>.2)&(z<.50)&(sa<.72)&(z>.40);cabo=C&(x>.17)&(z<.60)&(y>.012)&(z>.47)&(va<.32)&(seg(co,A([.240,.0,.480]),A([.205,.085,.545]))[0]<.022)|C&(x>.175)&(y>.045)&(z>.49)
cabo&=z<.51+.78*np.clip(y,0,1)
sd={'Tr':C&(ax<.085)&(z>.60)&(z<.80)&~dome,'Sw':lam|ouro|cabo}
for s,q in(('L',UM),('R',S_)):
    sd['B'+s]=C&(seg(co,SH*q+(EL-SH)*q*.42,EL*q)[0]<.055)&(x*q[0]>.150)&(z<.71)|C&(z>.58)&(z<.63)&(x*q[0]>.17);sd['F'+s]=C&(seg(co,EL*q,WR*q)[0]<.05)&(z<.60)&(z>.53)&(x*q[0]>.195)&~cabo
    sd['M'+s]=C&pele&(x*q[0]>.215)&(z<.51)&(z>.40)&~lam&~ouro
sd['Qd']=C&(z<.55)&(ax<.175)&~lam&~cabo&~(x>.16)&~((ax>.17))
cl=np.where(azul&(z<.5)|(sa<.25),0,np.where(pele,1,np.where(hu>36,2,3)));pen=1+10*(cl[sm[:,0]]!=cl[sm[:,1]])
K,l,_=rotula(co,sm,sd,pen);R_=A(K)[l];R_[~C]='';print({k:int((R_==k).sum()) for k in K},'repetidas',int((sum(v.astype(int) for v in sd.values())>1).sum()))
from collections import Counter
print(Counter(tuple(sorted((R_[i],R_[j]))) for i,j in sm if R_[i]!=R_[j]))
T=C&np.isin(R_,['Tr','Qd'])
a=ss((z-.568)/.036);c=ss((z-.622)/.044);nk=ss((z-.785+.10*np.clip(y-.03,0,.1)-1.1*np.clip(ax-.042,0,1))/.040)
a=np.where(f&(z<.66),0,a);c=np.where(f&(z<.66),0,c);poe(T,Hips=1-a,Spine=a-c,Chest=c*(1-nk),Neck=nk)
arm={}
for s,q in(('L',UM),('R',S_)):
    m=C&np.isin(R_,['B'+s,'F'+s,'M'+s]);u=nz_(nz_(EL-SH)+nz_(WR-EL))*q;t=ss((((co-EL*q)@u)+.026)/.052);tw=ss((((co-WR*q)@nz_((HT-EL)*q))+.012)/.024)
    t=np.where((x*q[0]>.17)&(z<.615)&~pele&(z>.5),1,t);t=np.where(R_=='B'+s,np.where(z>.67,0,t),np.maximum(t,np.where(z<.58,1,0)))
    poe(m,**{'UpperArm_'+s:1-t,'Forearm_'+s:t*(1-tw),'Hand_'+s:t*tw});br=m&~pele&(z<.625)&(z>.505)&~(R_=='M'+s);poe(br,**{'Forearm_'+s:1.})
    dm_=C&dome&(x*q[0]>0);k=ss((((co-A([.075,.016,.775])*q)@nz_((EL-A([.075,.016,.80]))*q))+.0)/.085);poe(dm_,**{'Shoulder_'+s:1-k,'UpperArm_'+s:k})
    poe(PC=='Omb'+s,**{'Pad_'+s:1.})
sw=C&(R_=='Sw');poe(sw,Sword=1.)
# pernas
for s,q in(('L',UM),('R',S_)):
    m=C&(R_=='Qd')&(z<.545)&(x*q[0]>=0);nh=nz_(A([-.50,0,1.])*q);t=ss((-((co-A([.055,0,.466])*q)@nh)+.045)/.090)
    u=nz_(nz_(HP*q-KN*q)-nz_(AN*q-KN*q));tk=ss((-((co-KN*q)@u)+.044)/.088);ta=ss((-((co-AN*q)@nz_(nz_(KN*q-AN*q)-nz_(TO*q-AN*q)))+.018)/.036);tt=ss((((co-TO*q)@nz_((EN-TO)*q*A([1,1,0])))+.014)/.028)
    ta=np.where(z>.135,0,ta);tt=np.where(z<.07,tt,0);W0=W.copy();poe(m,**{'Hips':1-t,'Thigh_'+s:t*(1-tk),'Shin_'+s:t*tk*(1-ta),'Foot_'+s:t*tk*ta*(1-tt),'Toes_'+s:t*tk*ta*tt})
    b=np.clip((z-.525)/.02,0,1)[:,None];W[m]=(W*(1-b)+W0*b)[m]
# cabeca e cabelo
poe(CB,Head=1.);nu=CB&(z<.86)&(ax<.062)&(y>-.02)&(y<.105)&(co@A([0,-.35,1.])<.835)   # nuca e pescoco
hd=ss(((co-A([0,.012,.826]))@nz_([0,-.45,1.])+.024)/.044);poe(nu,Neck=1-hd,Head=hd)
queixo=CB&(y<-.0)&(ax<.045)&pele&(z>.825);poe(queixo&(z>.836)|CB&(y<-.03)&(ax<.045)&pele,Head=1.)
cab=CB&(hu>33)&~nu
tr=cab&(y>.055)&(z<.885);Rs=[];Ds=[]
for k in('HairC','HairL','HairR'):r_,d_=cadeia(tr,HC[k],[f'{k}{i+1}' for i in range(3)],'Head',.018);Rs.append(r_);Ds.append(d_)
Ds=A(Ds);k=np.exp(-(Ds-Ds.min(0))/.010);k/=k.sum(0);W[tr]=sum(k[i][:,None]*Rs[i] for i in range(3))[tr]
for s,q in(('L',1),('R',-1)):
    m=cab&(y<.02)&(z<.872)&(x*q>.028)&(seg(co,HC['Lock'+s][0],HC['Lock'+s][-1])[0]<.026);r_,_=cadeia(m,HC['Lock'+s],[f'Lock{s}1',f'Lock{s}2'],'Head',.014);W[m]=r_[m]
# fogo da espada
r_,_=cadeia(FE,SF,['SwFire1','SwFire2','SwFire3'],'Sword',.030);r_[:,ix['SwFire1']]+=r_[:,ix['Sword']];r_[:,ix['Sword']]=0;W[FE]=r_[FE]
# dedos da mao livre
m=C&(R_=='MR');e=E[m[E[:,0]]&m[E[:,1]]];Gm=graph(co,e);Kd=list(DP);D=dijkstra(Gm,False,[DD[k][2] for k in Kd]);wh=D.argmin(0)
for i,k in enumerate(Kd):
    b,md_,t=DP[k];d=nz_(t-b) if k=='Thumb' else nz_(md_-b);g=(co-b)@d;k1=ss((g+.006)/.012);k2=ss(((co-md_)@nz_(t-b)+.005)/.010);q=m&(wh==i)&(k1>0)&(np.linalg.norm(co-b,axis=1)<.09);H0_=1-k1
    W[q]=0;W[q,ix['Hand.R']]=H0_[q];W[q,ix[k+'1']]=(k1*(1-k2))[q];W[q,ix[k+'2']]=(k1*k2)[q]
print('sem peso',int((W.sum(1)<.5).sum()));W/=np.maximum(W.sum(1),1e-9)[:,None]
# suavizacao por regiao
rig=sw|(PC=='OmbL')|(PC=='OmbR')|(C&~pele&(ax>.17)&(z>.505)&(z<.63))|(CB&(W[:,ix['Head']]>.98))|(C&azul&(z<.5));it=np.full(n,4)
it[C&(z>.66)&(z<.83)&(ax>.055)]=12;it[C&(z<.56)&(z>.34)&(ax<.18)]=10;it[C&(z<.40)&(z>.22)&(ax<.18)]=14;it[CB]=3;it[FE]=3;it[C&(z<.10)]=2;it[m]=1;it[C&(R_=='ML')]=2
W=suaviza(E,W,it,rig)
# linguas de fogo: a ponta solta segue o osso dela, a base fica na perna
PAI={}
for k,(b,t,i) in enumerate(LG):
    d=t-b;L_=np.linalg.norm(d);d/=L_;g=((co-b)@d)/L_;rad=np.linalg.norm(co-b-((co-b)@d)[:,None]*d,axis=1);w=ss((g-.10)/.75)*np.clip(1.5-rad/.020,0,1)*(DT[k]<.060)*C;j=ix[f'Flame{k:02d}'];base=W[i,:len(BN0)];pai=BN0[int(base.argmax())];PAI[f'Flame{k:02d}']=pai
    W*=(1-w)[:,None];W[:,j]+=w
B=[(b[0],PAI.get(b[0],b[1]),b[2],b[3]) for b in B]
W=quatro(W);dm=W.argmax(1);np.savez('/root/w/dfs/w.npz',W=W,BN=BN,parte=PC,rot=R_);print({k:int((dm==i).sum()) for i,k in enumerate(BN)});print('pais do fogo',PAI)
par={q[0]:q[1] for q in B};c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes estranhas',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0] and not any('Flame' in q or 'Hair' in q for q in k)})
monta(o,B,W,BN,'Darkfire_Soldier','/root/w/dfs/rig.blend')
