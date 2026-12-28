# Magician of Faith: solta a mao direita da saia, cria o esqueleto e os pesos. uso: python rig_fe.py fe   (le fe/a.blend, grava fe/rig.blend)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.spatial import cKDTree
D=sys.argv[1];NM='Magician_of_Faith';bpy.ops.wm.open_mainfile(filepath=D+'/a.blend');o=bpy.data.objects[NM]
d0=np.load(D+'/d.npz');T0=cKDTree(d0['co'])
def dados():
    co,E=arr(o);return co,E,d0['col'][T0.query(co)[1]]
def classes(co,col):
    r,g,b=col.T;x,y,z=co.T;return (r>.75)&(g>.55)&(b>.45),(b>r+.03)&(b>g),(r>g*1.5)&(b>g+.08)&(z>.6)
st=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
# --- mao direita colada na saia
co,E,col=dados();pele,azul,cab=classes(co,col);x,y,z=co.T;red=(col[:,0]>col[:,2]+.02)&(col[:,0]>col[:,1]*1.6)
G=graph(co,E)
def limpa_m(m,E,it=6):
    M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(m),)*2).tocsr();k=np.maximum(A(M.sum(1)).ravel(),1)
    for _ in range(it):m=(M@m.astype(float))/k+.02*(m-.5)>.5
    return m
eixo=np.minimum(seg(co,A([-.106,-.018,.62]),A([-.117,-.028,.484]))[0],seg(co,A([-.117,-.028,.484]),A([-.116,-.026,.385]))[0])
zona=(z<.585)&(x<-.05);roupa=(col[:,2]>col[:,0]-.02)&~pele   # o azul da saia, contra vermelho da manga e pele da mao
b_=zona&(eixo<.047)&~roupa;b_=np.where(zona,limpa_m(b_,E,2),False)
e=E[b_[E].all(1)];l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(co),)*2),False)[1];k=np.bincount(l[b_]).argmax();b_&=l==k;print('braco R solto',b_.sum())
corta(o,b_,~b_&(z<.585),liso=3)
co,E,col=dados();n=len(co);x,y,z=co.T;pele,azul,cab=classes(co,col);red=(col[:,0]>col[:,2]+.02)&(col[:,0]>col[:,1]*1.6);G=graph(co,E)
geo=lambda m:dijkstra(G,False,np.where(m)[0],min_only=True)
nuc=pele&(x<-.10)&(z<.46);g=geo(nuc);sa=azul&(z<.5)&(z>.35)&(abs(x)<.09);print('mao R -> saia agora',g[sa].min().round(3))
bx=(z<.585)&(x<.05);e=E[bx[E].all(1)];l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1];soltoR=bx&np.isin(l,np.setdiff1d(np.unique(l[nuc&(np.hypot(x+.116,y+.028)<.025)]),np.unique(l[bx&((abs(x)<.03)|(z<.36))])));print('peca do braco R',soltoR.sum(),co[soltoR].min(0).round(3),co[soltoR].max(0).round(3))
# --- ossos
SH,EL,WR={'L':(.095,.004,.738),'R':(-.095,-.004,.738)},{'L':(.121,.026,.605),'R':(-.106,-.018,.603)},{'L':(.176,-.052,.572),'R':(-.117,-.028,.484)}
HD={'L':(.203,-.092,.580),'R':(-.116,-.028,.408)};c=np.load(D+'/eixo.npz');eu=c['u'];ec=c['c']+[.028,.03,0]
# eixo.npz foi medido antes do deslocamento de prep_fe
pt=lambda zz:tuple(ec+eu*((zz-ec[2])/eu[2]))
B=[('Root',None,(0,0,0),(0,0,.1)),('Hips','Root',(0,-.018,.545),(0,-.018,.60)),('Spine','Hips',(0,-.018,.60),(0,-.016,.68)),('Chest','Spine',(0,-.016,.68),(0,.005,.785)),('Neck','Chest',(0,.005,.785),(0,.0,.825)),('Head','Neck',(0,.0,.825),(0,.0,.96)),
 ('Hair1','Head',(-.008,.075,.945),(-.022,.100,.865)),('Hair2','Hair1',(-.022,.100,.865),(-.052,.104,.795)),('Hair3','Hair2',(-.052,.104,.795),(-.095,.110,.725))]
for s in'LR':
    q=1 if s=='L' else -1
    B+=[('Shoulder.'+s,'Chest',(.03*q,0,.75),SH[s]),('UpperArm.'+s,'Shoulder.'+s,SH[s],EL[s]),('Forearm.'+s,'UpperArm.'+s,EL[s],WR[s]),('Hand.'+s,'Forearm.'+s,WR[s],HD[s]),
     ('Thigh.'+s,'Hips',(.055*q,-.012,.50),(.066*q,-.030,.285)),('Shin.'+s,'Thigh.'+s,(.066*q,-.030,.285),(.083*q,.018,.060)),('Foot.'+s,'Shin.'+s,(.083*q,.018,.060),(.130*q,-.062,.012))]
B+=[('Staff','Hand.L',pt(.575),pt(.80))]
NS=8;cx,cy=0.,-.018
xs=lambda a,zz:None
hem=(abs(z-.075)<.05)&~((x>.16)&(col[:,2]<.35)&(y<-.02));an=np.arctan2(x-cx,-(y-cy))
def raio(a,z0,h=.03):
    m=(abs(z-z0)<h)&(np.cos(an-a)>.93)&(np.hypot(x-cx,y-cy)<.27)&~pele&~((x>.155)&(y<-.03))
    if z0>.42:m&=np.hypot(x-cx,y-cy)<.11
    return np.percentile(np.hypot(x-cx,y-cy)[m],80)
for i in range(NS):
    a=2*np.pi*i/NS;u=A([np.sin(a),-np.cos(a),0]);p=[A([cx,cy,zz])+u*raio(a,zz)*k for zz,k in((.50,.85),(.28,.9),(.06,.92))];print('saia',i,[q.round(3).tolist() for q in p])
    B+=[(f'Skirt{i}a','Hips',tuple(p[0]),tuple(p[1])),(f'Skirt{i}b',f'Skirt{i}a',tuple(p[1]),tuple(p[2]))]
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
# --- partes
dax=np.linalg.norm((co-ec)-((co-ec)@eu)[:,None]*eu,axis=1)
caj=((dax<.0205)&(x>.12)&~pele&((z<.533)|(z>.605)))|((x>.158)&(z>.79))
caj=limpa_m(caj,E,1)|((x>.158)&(z>.79))|((dax<.0205)&(x>.12)&((z<.53)|(z>.61)))
seg_=lambda b:seg(co,A(b[2],float),A(b[3],float))
bd={b[0]:b for b in B}
# braco: manga azul curta + manga vermelha + mao, por distancia geodesica
braco={}
torso=(abs(x)<.045)&(z>.45)&(z<.80)|(z<.52)&(abs(x)<.09)|(z>.80)&(abs(x)<.1)
DT=geo(torso&~caj)
for s in'LR':
    q=1 if s=='L' else -1;xx=x*q
    barra=(azul&(xx>.108)&(z<.70)&(z>.58))|(red&(xx>.098)&(z>.53)&(z<.70)&~caj)|(pele&(xx>.095)&(z<.61)&(z>.38))
    if s=='R':barra&=(z>=.585)|soltoR
    DA=geo(barra&~caj);r=DA/(DA+DT+1e-9);braco[s]=1-st((r-.22)/.32);braco[s][(DA>DT*1.4)|caj]=0
    if s=='R':braco[s]=np.where(z<.585,soltoR*1.,braco[s]);DT=DT
    # ombro: a dobra segue tambem a posicao
    k=azul&(z>.69);braco[s]=np.where(k,np.minimum(1,st((xx-.050)/.062)),braco[s])*(xx>0)
    print(s,'braco',(braco[s]>.5).sum())
bt=np.maximum(braco['L'],braco['R'])
# tronco por altura
h1,h2,h3,h4=[st((z-a)/b) for a,b in((.545,.075),(.63,.08),(.765,.035),(.805,.03))]
pel=pele&(z>.79)|cab
T={'Hips':1-h1,'Spine':h1*(1-h2),'Chest':h2*(1-h3),'Neck':h3*(1-h4),'Head':h4}
for k,v in T.items():W[:,ix[k]]=v
# cabeca: tudo que e pele do rosto e cabelo segue rigido; mechas da frente soltam o peso na ponta, sobre o peito
Cb=geo((z>.86)&(abs(x)<.12)&~caj);m=(z>.765)&~caj&((cab&(Cb<.30))|(pele&(z>.80)))
kH=np.where(m,st((z-.755)/.05),0);kH=np.where(pele&(z>.80)&~caj,np.maximum(kH,st((z-.795)/.025)),kH)
W*=(1-kH)[:,None];W[:,ix['Head']]+=kH
# rabo de cavalo
rabo=cab&((y>.082)|((y>.06)&(z<.80)&(x<-.05)))&(Cb<.45)&~caj;cand=cab&(y>.045)&~caj
s1=st((y-.062)/.028)*cand;s1=np.where(rabo,np.maximum(s1,st((y-.070)/.02)),s1)
P=[seg_(bd[k]) for k in('Hair1','Hair2','Hair3')];tz=z
w1=1-st((.885-tz)/.05);w3=st((.815-tz)/.05);w2=np.clip(1-w1-w3,0,1)
W*=(1-s1)[:,None]
for k,w in(('Hair1',w1),('Hair2',w2),('Hair3',w3)):W[:,ix[k]]+=s1*w
print('rabo',(s1>.5).sum())
# saia
sk=st((.545-z)/.075)*(bt<.5)*(~caj);W*=(1-sk)[:,None];a=(np.arctan2(x-cx,-(y-cy))/(2*np.pi)*NS)%NS;i0=np.floor(a).astype(int);f=a-i0;f=f*f*(3-2*f);lo=1-st((z-.215)/.13)
for i in range(NS):
    w=np.where(i0==i,1-f,0)+np.where((i0+1)%NS==i,f,0);W[:,ix[f'Skirt{i}a']]+=sk*w*(1-lo);W[:,ix[f'Skirt{i}b']]+=sk*w*lo
# botas
cz=(abs(col[:,0]-col[:,2])<.10)&(col[:,2]<.75)&(z<.085)&~azul&~caj
for s in'LR':
    q=1 if s=='L' else -1;m=cz&(x*q>.02);W[m]=0;W[m,ix['Foot.'+s]]=1;print('bota',s,m.sum())
# braços
for s in'LR':
    eb,wr=A(EL[s]),A(WR[s]);u1=(eb-A(SH[s]));u1/=np.linalg.norm(u1);u2=(wr-eb);u2/=np.linalg.norm(u2)
    q=1 if s=='L' else -1;bi=(u1+u2);bi/=np.linalg.norm(bi);tE=(co-eb)@bi;fo=st((tE+.024)/.048);fo=np.where(azul&(z>.58),fo*.0,fo)
    tW=(co-wr)@u2;ha=np.where(pele,st((tW+.012)/.022),0);uu=(1-fo);w=braco[s]
    W*=(1-w)[:,None];W[:,ix['UpperArm.'+s]]+=w*uu;W[:,ix['Forearm.'+s]]+=w*fo*(1-ha);W[:,ix['Hand.'+s]]+=w*fo*ha
    k=azul&(z>.70)&(x*q>.02);sh=st((x*q-.02)/.05)*k*.6*(1-w)*W[:,ix['Chest']];W[:,ix['Chest']]-=sh;W[:,ix['Shoulder.'+s]]+=sh
rig=caj|(pele&(z<.62))|cz|(z>.84)&(s1<.02)
W=suaviza(E,W,np.where(azul&(z>.58),4,3),rig)
# a mao que segura o cajado e o cajado sao uma peca so
caj|=(dax<.0205)&(x>.14)&~pele;W[caj]=0;W[caj,ix['Staff']]=1
mR=pele&soltoR&(z<.475);W[mR]=0;W[mR,ix['Hand.R']]=1
mL=pele&(x>.12)&(z<.62)&(dax<.045)&~caj;W[mL]=0;W[mL,ix['Hand.L']]=1
W=quatro(W);dm=A(BN)[W.argmax(1)];print({k:int((dm==k).sum()) for k in BN})
m=o.data.materials[0];b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.85;b.inputs['Metallic'].default_value=0
monta(o,B,W,BN,NM,D+'/rig.blend')
