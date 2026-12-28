# Versago the Destroyer: a.blend + d.npz -> rig.blend. bracos (com garras), asas (membrana, painel de tras e vela que liga a ponta da asa ao pulso), faixas soltas e barra rasgada
import bpy,sys;sys.path.insert(0,'/root/w')
from riglib import *
NM='Versago_the_Destroyer';bpy.ops.wm.open_mainfile(filepath='versago/a.blend');o=bpy.data.objects[NM];z=np.load('versago/d.npz');co,E,col=z['co'],z['E'],z['col'];n=len(co);r,g,b=col.T;X,Y,Z=co.T
roxo=(r>g*1.5)&(b>g*1.3)&(r>.12);verde=(g>r*1.25)&(g>b*1.15)&(g>.15);cab=(Z>.6)&(((b>r*1.25)&(b>g*1.2)&(b>.08)&~roxo)|((b>r*1.2)&(b>.3)&~verde))
V=lambda *a:A(a,float);sgn={'L':1,'R':-1}
J={'L':dict(WR=V(.045,.05,.745),P=V(.205,-.045,.885),SM=V(.300,-.115,.655),W=V(.245,-.135,.430),SH=V(.140,-.005,.590),EL=V(.165,.000,.400),PALM=V(.292,-.225,.265),RD=V(.345,.215,.665),RU=V(.300,.232,.915),P2=V(.395,.265,.400),TP=V(.250,.155,.090),tips=[(.211,-.301,.151),(.331,-.336,.180),(.360,-.312,.136),(.338,-.232,.052)]),
 'R':dict(WR=V(-.045,.05,.745),P=V(-.200,-.045,.885),SM=V(-.300,-.110,.655),W=V(-.225,-.130,.435),SH=V(-.135,-.005,.590),EL=V(-.150,.000,.400),PALM=V(-.275,-.215,.265),RD=V(-.345,.215,.665),RU=V(-.300,.232,.915),P2=V(-.390,.260,.400),TP=V(-.250,.155,.090),tips=[(-.175,-.292,.151),(-.354,-.337,.184),(-.378,-.264,.112),(-.296,-.232,.049)])}
HZ=.42   # quadril no meio do corpo, ele flutua
B=[('Root',None,(0,0,0),(0,0,.1)),('Hips','Root',(0,-.045,HZ),(0,-.045,HZ+.08)),('Spine','Hips',(0,-.045,.50),(0,-.045,.58)),('Chest','Spine',(0,-.045,.58),(0,-.06,.70)),('Neck','Chest',(0,-.085,.70),(0,-.105,.745)),('Head','Neck',(0,-.105,.745),(0,-.13,.90))]
# tufos do cabelo: um osso so para as pontas
B+=[('Hair','Head',(0,-.135,.835),(0,-.135,.93))]
GE=graph(co,E);lab=np.full(n,'',object);DT={}
seedsL={}
from scipy.spatial import cKDTree
tree=cKDTree(co)
lE=comps(E,roxo);sz=np.bincount(lE[roxo],minlength=lE.max()+1)
W=np.zeros((n,0));cols={}
def poe(nm,w):cols[nm]=cols.get(nm,0)+w
membro={}
for s in 'LR':
    q=sgn[s];j=J[s];k=[k for k in np.argsort(-sz)[:4] if co[(lE==k)&roxo][:,0].mean()*q>0][0]
    # o membro cresce so por arestas roxas; o que e roxo e pequeno na borda entra junto
    membro[s]=(lE==k)&roxo
    B+=[(f'Wing1.{s}','Chest',j['WR'],j['P']),(f'Wing2.{s}',f'Wing1.{s}',j['RD'],j['P2']),(f'Wing3.{s}',f'Wing2.{s}',j['P2'],j['TP']),(f'Sail1.{s}',f'Wing1.{s}',j['P'],j['SM']),(f'Shoulder.{s}','Chest',V(q*.05,-.03,.62),j['SH']),(f'UpperArm.{s}',f'Shoulder.{s}',j['SH'],j['EL']),(f'Forearm.{s}',f'UpperArm.{s}',j['EL'],j['W']),(f'Sail2.{s}',f'Forearm.{s}',j['W'],j['SM']),(f'Hand.{s}',f'Forearm.{s}',j['W'],j['PALM'])]
# o avesso escuro das asas nao e roxo: entra no membro pela distancia na malha
fora=membro['L']|membro['R'];tronco=~fora&(verde|cab|(abs(X)<.10)|((Z<.44)&(abs(X)<.175)&(abs(Y+.045)<.15)));D3=np.stack([dijkstra(GE,False,np.where(m)[0],min_only=True) for m in(membro['L'],membro['R'],tronco)]);q3=D3.argmin(0)
for i,s in enumerate('LR'):membro[s]=membro[s]|((q3==i)&~tronco)
print('escuros longe do tronco que sobraram',int((~(membro['L']|membro['R']|verde|cab)&(abs(X)>.17)&(Z>.44)).sum()))
# pele da faixa/tecido vizinha da raiz do membro continua no tronco
def seglab(m,S,pen=None):
    """rotula os vertices de m pelo osso mais perto andando pela malha; S: nome -> sementes"""
    ix=np.where(m)[0];mp=-np.ones(n,int);mp[ix]=np.arange(len(ix));e=E[m[E[:,0]]&m[E[:,1]]];K,l,D=rotula(co[ix],mp[e],{k:v[ix] for k,v in S.items()});return ix,K,l,D
print('membros',{s:int(m.sum()) for s,m in membro.items()})
LB=np.full(n,'Chest',object)
for s in 'LR':
    q=sgn[s];j=J[s];m=membro[s];S={};C=lambda a,b,r_:(lambda dt:(dt[0]<r_)&m)(seg(co,a,b))
    ridge,_=seg(co,j['RU'],j['RD']);S[f'Wing1.{s}']=(C(j['WR'],j['P'],.035)|C(j['WR'],j['RD'],.05)|C(j['WR'],j['RU'],.05))&(Y<.205)
    S[f'Wing2.{s}']=m&(Y>.235)&(Z>.42)&(Z<.82)&(abs(X)>.35);S[f'Wing3.{s}']=m&(Y>.13)&(Z<.36)
    mid=j['SM'];S[f'Sail1.{s}']=m&(Y<-.05)&(Z>.68)&(Z<.84);S[f'Sail2.{s}']=m&(Y<-.05)&(Z>.49)&(Z<.62)&(abs(X)>.18)
    S[f'UpperArm.{s}']=m&(Y>-.06)&(Y<.06)&(Z>.44)&(Z<.62)&(abs(X)<.22);S[f'Forearm.{s}']=C(j['EL']*.6+j['W']*.4,j['EL']*.3+j['W']*.7,.05)&(Y>-.10)
    S[f'Hand.{s}']=C(j['W']*.6+j['PALM']*.4,j['PALM'],.055)
    ix0=np.where(m)[0];e=E[m[E[:,0]]&m[E[:,1]]];Gm=graph(co,e)
    ts=[ix0[np.argmin(np.linalg.norm(co[ix0]-t,axis=1))] for t in j['tips']];DD=np.stack([dijkstra(Gm,False,t) for t in ts])
    for i in range(4):S[f'Finger{i+1}.{s}']=m&(DD[i]<.055)&(DD.argmin(0)==i)
    ix,K,l,D=seglab(m,S)
    for i,k in enumerate(K):LB[ix[l==i]]=k
    print(s,{k:int((LB==k).sum()) for k in K})
    for i in range(4):
        k=f'Finger{i+1}.{s}';h=(LB==k)&(DD[i]>np.percentile(DD[i][LB==k],80));hd=co[h].mean(0);B.append((k,f'Hand.{s}',hd,co[ts[i]]))
BN=[x[0] for x in B]
# --- tronco: peso pela altura, igual para tecido e faixas, para as faixas nao descolarem do corpo
resto=~(membro['L']|membro['R'])
# --- faixas soltas: quatro pontas compridas
lv=comps(E,verde&(Z<.345));sv=np.bincount(lv[verde&(Z<.345)],minlength=lv.max()+1);fx={}
for k in np.argsort(-sv)[:4]:
    m=(lv==k)&verde&(Z<.345);c=co[m];nm='Band'+('F' if c[:,1].mean()<-.05 else 'B')+'.'+('L' if c[:,0].mean()>0 else 'R');fx[nm]=m
print('faixas',{k:(int(m.sum()),co[m].min(0).round(2).tolist()) for k,m in fx.items()})
assert len(fx)==4
# manchas escuras no meio das faixas sao faixa, nao barra
esc_=resto&~verde&~cab&(Z<.345);le=comps(E,esc_)
for k in np.unique(le[esc_]):
    m=(le==k)&esc_
    if co[m][:,2].max()<.325:
        nm=min(fx,key=lambda q:cKDTree(co[fx[q]]).query(co[m])[0].mean());d=cKDTree(co[fx[nm]]).query(co[m])[0].mean()
        if d<.03:fx[nm]=fx[nm]|m;print('mancha',int(m.sum()),co[m].mean(0).round(2),'->',nm)
FXV=np.any(list(fx.values()),0)
faixa={}
for nm,m in fx.items():
    a,s=nm.split('.');c=co[m];top=c[c[:,2]>.325].mean(0) if (c[:,2]>.325).any() else c[c[:,2].argmax()];lo=c[c[:,2]<c[:,2].min()+.03].mean(0);zs=np.linspace(top[2],lo[2],4);p=[top]+[c[abs(c[:,2]-v)<.022].mean(0) for v in zs[1:3]]+[lo]
    for i in range(3):B.append((f'{a}{i+1}.{s}','Hips' if i==0 else f'{a}{i}.{s}',p[i],p[i+1]))
    faixa[nm]=(m,p)
# --- barra rasgada: 6 gomos em volta, 2 ossos cada
AN=np.radians([-90,-30,30,90,150,210]);CB=V(0,-.045,0);RG=[]
for i,a in enumerate(AN):
    d=V(np.cos(a)*.135,np.sin(a)*.10,0);p0,p1,p2=CB+d*.9+[0,0,.32],CB+d*1.0+[0,0,.21],CB+d*1.02+[0,0,.09];B+=[(f'Rag{i+1}a','Hips',p0,p1),(f'Rag{i+1}b',f'Rag{i+1}a',p1,p2)]
BN=[x[0] for x in B];ID={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
h1,h2,h3=ss(.40,.54,Z),ss(.50,.64,Z),ss(.695,.75,Z)
W[:,ID['Hips']]=1-h1;W[:,ID['Spine']]=h1*(1-h2);W[:,ID['Chest']]=h1*h2
# cabeca e pescoco: cresce da mascara e do cabelo; o tecido escuro por dentro da gola faz a passagem
ixr=np.where(resto)[0];S={'Head':cab&resto,'Corpo':resto&~cab&((Z<.66)|verde)};ix,K,l,D=seglab(resto,S);hd=np.zeros(n);hd[ix[l==0]]=1
nk=resto&(hd==0)&~verde&(Z>.66)&(abs(X)<.085)&(Y<-.02);t=np.zeros(n);t[nk]=ss(.66,.735,Z)[nk]
print('cabeca',int(hd.sum()),'pescoco',int(nk.sum()))
W*= (1-t)[:,None];W[:,ID['Neck']]+=t
hh=hd>0;W[hh]=0;hr=ss(.80,.90,Z)*(b<.3)*hh;W[hh,ID['Head']]=1-hr[hh];W[hh,ID['Hair']]=hr[hh]
# barra
bz=resto&~FXV&(Z<.34)&(~verde|(Z<.30))
sa=1-ss(.24,.34,Z);sb=1-ss(.13,.23,Z);an=np.arctan2(co[:,1]-CB[1],(co[:,0]-CB[0])*.75);w6=np.stack([np.maximum(np.cos((an-a)),0)**6 for a in AN],1);w6/=w6.sum(1,keepdims=True)
for i in range(6):W[bz,ID[f'Rag{i+1}a']]=(sa*(1-sb)*w6[:,i])[bz];W[bz,ID[f'Rag{i+1}b']]=(sa*sb*w6[:,i])[bz]
W[bz,ID['Hips']]*=(1-sa)[bz];W[bz,ID['Spine']]*=(1-sa)[bz]
# cada fiapo mexe inteiro: media por ilha abaixo de z=.235
lr=comps(E,bz&(Z<.235))
for k in np.unique(lr[bz&(Z<.235)]):
    m=(lr==k)&bz&(Z<.235);ra=[ID[f'Rag{i+1}{c}'] for i in range(6) for c in 'ab'];w=w6[m].mean(0)
    for i in range(6):W[m,ID[f'Rag{i+1}a']]=(sa*(1-sb))[m]*w[i];W[m,ID[f'Rag{i+1}b']]=(sa*sb)[m]*w[i]
# faixas soltas
for nm,(m,p) in faixa.items():
    a,s=nm.split('.');zz=[q[2] for q in p];u=np.interp(-Z[m],[-v for v in zz],[0,1,2,3]);e_=ss(0,.6,u);w=np.stack([np.clip(1-abs(u-c),0,1) for c in(.5,1.5,2.5)],1);w[:,0]+=(u<.5)*(1-w.sum(1));w[:,2]+=(u>2.5)*(1-w.sum(1));old=W[m]*(1-e_)[:,None];W[m]=old
    for i in range(3):W[m,ID[f'{a}{i+1}.{s}']]+=w[:,i]*e_
# membros
for s in 'LR':
    m=membro[s];W[m]=0
    for k in np.unique(LB[m].astype(str)):W[m&(LB==k),ID[k]]=1
hm=membro['L']|membro['R'];e=E[hm[E[:,0]]&hm[E[:,1]]];ix=np.where(hm)[0];mp=-np.ones(n,int);mp[ix]=np.arange(len(ix));Wm=W[ix].copy();Wm=limpa(mp[e],Wm,None,8)
it=np.full(len(ix),5);lb=A(BN)[Wm.argmax(1)];it[[k.startswith('Finger') for k in lb]]=2;it[[k.startswith('Hand') for k in lb]]=3;it[[k.startswith(('Wing2','Wing1')) for k in lb]]=3
W[ix]=suaviza(mp[e],Wm,it,np.zeros(len(ix),bool))
# onde o membro encosta no tronco (axila, raiz da asa): mistura suave com o peito
Gt=graph(co,E);bd=np.unique(E[hm[E[:,0]]!=hm[E[:,1]]]);bd=bd[~hm[bd]];Dt=dijkstra(Gt,False,bd,min_only=True);k=(1-ss(0,.10,Dt))*hm;alt=np.zeros((n,len(BN)));alt[:,ID['Hips']]=1-h1;alt[:,ID['Spine']]=h1*(1-h2);alt[:,ID['Chest']]=h1*h2
W=W*(1-k)[:,None]+alt*k[:,None]
W/=W.sum(1,keepdims=True);W=quatro(W);assert np.isfinite(W).all()
np.savez('versago/w.npz',W=W,BN=A(BN),LB=A(BN)[W.argmax(1)]);print('ossos',len(BN));monta(o,B,W,BN,NM,'versago/rig.blend')
