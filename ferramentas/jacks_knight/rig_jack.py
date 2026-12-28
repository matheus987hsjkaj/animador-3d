# Jack's Knight: esqueleto refeito sobre a malha ja separada em pecas. uso: python rig_jack.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='jack/b.blend');o=bpy.data.objects['Jack'];co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=np.maximum(col.T,.01);ax=abs(x)
nz_=lambda v:A(v,float)/np.linalg.norm(v);ss=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
pele=(g<r*.76)&(b<r*.62)&(r>.16)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
for _ in range(2):pele=((M@pele.astype(float))/dg*.5+pele*.5)>.5
l=comps(E,np.ones(n,bool));PC_={}
for i in range(l.max()+1):
    m=l==i;c=co[m];s='L' if c[:,0].mean()>0 else 'R';lo,hi=c.min(0),c.max(0)
    k='Forro' if m.sum()<40 else 'Cabo' if m.sum()<200 and hi[2]<.57 else 'Perna'+s if lo[2]<.05 else 'Cab' if hi[2]>.9 else 'Braco'+s if lo[2]<.33 and abs(c[:,0].mean())>.1 else 'Omb'+s if lo[2]>.55 and m.sum()<700 else 'Tronco'
    assert k not in PC_,k;PC_[k]=m
print({k:int(m.sum()) for k,m in PC_.items()})
EL,WR={},{}
for s,q in(('L',1),('R',-1)):
    m=PC_['Braco'+s]&pele&(abs(z-.606)<.012);EL[s]=co[m].mean(0);EL[s][2]=.600
    m=PC_['Braco'+s]&(abs(z-.478)<.008)&(np.linalg.norm(co[:,:2]-A([.187*q,-.012]),axis=1)<.034);WR[s]=co[m].mean(0);WR[s][2]=.476
HT={'L':A([.182,-.050,.436]),'R':A([-.186,-.026,.436])};S_=A([-1,1,1]);SH=A([.124,.030,.712])
HP,KN,AN,TO,EN=A([.062,.006,.452]),A([.081,.004,.284]),A([.103,.030,.092]),A([.133,-.030,.024]),A([.168,-.090,.008])
print('cotovelos',EL,'pulsos',WR)
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,.006,.480),(0,.006,.555)),('Spine','Hips',(0,.006,.568),(0,.006,.603)),('Chest','Spine',(0,.006,.608),(0,.006,.725)),('Neck','Chest',(0,.008,.748),(0,.004,.778)),('Head','Neck',(0,.002,.782),(0,.0,.95)),
   ('Hair1','Head',(0,.066,.808),(0,.084,.748)),('Hair2','Hair1',(0,.084,.748),(0,.100,.682)),('Mecha.L','Head',(.052,-.018,.800),(.036,-.055,.715)),('Mecha.R','Head',(-.052,-.018,.800),(-.036,-.055,.715))]
for s,q in(('L',A([1,1,1])),('R',S_)):
    B+=[('Shoulder.'+s,'Chest',tuple(A([.045,.020,.712])*q),tuple(SH*q)),('Pad.'+s,'Shoulder.'+s,tuple(SH*q),tuple(A([.205,.03,.665])*q)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH*q),tuple(EL[s])),('Forearm.'+s,'UpperArm.'+s,tuple(EL[s]),tuple(WR[s])),('Hand.'+s,'Forearm.'+s,tuple(WR[s]),tuple(HT[s])),
        ('Thigh.'+s,'Hips',tuple(HP*q),tuple(KN*q)),('Shin.'+s,'Thigh.'+s,tuple(KN*q),tuple(AN*q)),('Foot.'+s,'Shin.'+s,tuple(AN*q),tuple(TO*q)),('Toes.'+s,'Foot.'+s,tuple(TO*q),tuple(EN*q))]
NS=10;ang=[-np.pi/2+2*np.pi*k/NS for k in range(NS)];P0=[A([.088*np.cos(a),.004+.062*np.sin(a),.476]) for a in ang];P1=[A([.120*np.cos(a),.004+.086*np.sin(a),.384]) for a in ang]
for k in range(NS):B.append((f'Saia{k}','Hips',tuple(P0[k]),tuple(P1[k])))
B+=[('Sword','Hand.R',(-.205,-.040,.405),(-.255,-.062,.310)),('Shield','Hand.L',(.215,-.075,.44),(.215,-.075,.56))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B};W=np.zeros((n,len(BN)))
def poe(m,**k):
    for b_,v in k.items():W[m,ix[b_.replace('_','.')]]+=np.broadcast_to(v,(n,))[m]
# tronco: cinto rigido, barriga dobra, couraca rigida; saiote em 10 gomos
m=PC_['Tronco'];met=m&~pele;t=ss((z-.566)/.052);wS=4*t*(1-t)*.6;wC=t*(1-wS);wH=(1-t)*(1-wS)
bico=met&(y>.055)&(z>.580);rigH=met&(z<.598)&~bico|m&(z<.560);rigC=met&(z>=.598)|m&(z>.632)|bico   # bico: ponta de tras da couraca
poe(m&~rigH&~rigC,Hips=wH,Spine=wS,Chest=wC);poe(rigC,Chest=1.)
th=np.arctan2((y-.004)/.086,x/.120);kk=((th+np.pi/2)%(2*np.pi))/(2*np.pi/NS);k0=np.floor(kk).astype(int)%NS;f=ss(kk-np.floor(kk));ts=ss((.480-z)/.045)
poe(rigH,Hips=1-ts)
for i in np.where(rigH)[0]:W[i,ix[f'Saia{k0[i]}']]+=ts[i]*(1-f[i]);W[i,ix[f'Saia{(k0[i]+1)%NS}']]+=ts[i]*f[i]
poe(PC_['Forro'],Hips=1.);poe(PC_['OmbL'],Pad_L=1.);poe(PC_['OmbR'],Pad_R=1.);poe(PC_['Cabo'],Hand_R=1.)
# cabeca: elmo e rosto rigidos; cabelo desce em 2 trechos atras e 1 mecha de cada lado
m=PC_['Cab'];h=ss((.806-z)/.05);h2=ss((.752-z)/.05);fr=ss((.020-y)/.045);nuca=m&(ax<.030)&(y<.045)&(z<.79)&(y>-.045)
ouro=(g>r*.66)&(b<r*.75)&(r>.10);cen=nuca&~ouro|m&(np.bincount(np.r_[E[:,0],E[:,1]],minlength=n)>60)
poe(m,Head=1-h,Hair1=h*(1-fr)*(1-h2),Hair2=h*(1-fr)*h2,Mecha_L=h*fr*(x>0),Mecha_R=h*fr*(x<=0))
W[cen]=0;t=ss((z-.745)/.045);poe(cen,Neck=1-t,Head=t)
# bracos
DB={}
for s in 'LR':
    m=PC_['Braco'+s];u=nz_(EL[s]-SH*(1 if s=='L' else S_));f_=nz_(WR[s]-EL[s]);bi=nz_(u+f_);d=(co-EL[s])@bi;t=ss((d+.018)/.036)
    dw=(co-WR[s])@f_;ra=np.linalg.norm(co-EL[s]-np.outer((co-EL[s])@f_,f_),axis=1)
    sf=m&(z<.585)&(z>.495)&(ra<.040);sm=m&((z<.42)|(ra>.090)&(z<.57));K,lb,_=rotula(co,E[m[E[:,0]]&m[E[:,1]]],{'f':sf,'m':sm});lb=A(K)[lb]
    mao=m&((dw>0)&(ra<.075)|(lb=='m')&((ra>.050)|(dw>0)));DB[s]=mao;ant=m&~mao;metal=ant&~pele&(z<.612)
    poe(ant&~metal,**{'UpperArm_'+s:1-t,'Forearm_'+s:t});poe(metal,**{'Forearm_'+s:1.});poe(mao,**{'Hand_'+s:1.})
    if s=='R':
        e=mao&(z<.428)&~pele&((x<-.205)|(z<.416));W[e]=0;poe(e,Sword=1.)
    else:
        K,lb,_=rotula(co,E[m[E[:,0]]&m[E[:,1]]],{'e':m&((ra>.075)&(z>.50)|(z<.40)),'m':m&(np.linalg.norm(co-HT['L'],axis=1)<.030)&pele});e=mao&(A(K)[lb]=='e');W[e]=0;poe(e,Shield=1.)
for s in 'LR':
    q=1 if s=='L' else S_;m=PC_['Perna'+s];kn,an,to=KN*q,AN*q,TO*q
    u=nz_(nz_(HP*q-kn)-nz_(an-kn));t=ss(((co-kn)@u+.022)/.044);bota=m&~pele&(z<.262);t=np.where(bota,0,t);ta=ss((.106-z)/.034);tt=ss((((co-to)@nz_((EN-TO)*q*A([1,1,0])))+.012)/.024)*(z<.07)
    poe(m,**{'Thigh_'+s:t,'Shin_'+s:(1-t)*(1-ta),'Foot_'+s:(1-t)*ta*(1-tt),'Toes_'+s:(1-t)*ta*tt})
print('sem peso',int((W.sum(1)<.5).sum()),'soma',W.sum(1).min(),W.sum(1).max())
W/=np.maximum(W.sum(1),1e-9)[:,None];dm=W.argmax(1);rig=np.zeros(n,bool)
for k in('Shield','Sword','Pad.L','Pad.R'):rig|=dm==ix[k]
rig|=PC_['Cabo']|(PC_['Tronco']&~pele&(z>.48))|(PC_['Cab']&(z>.815))|PC_['Forro']
it=np.full(n,2);W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.save('jack/lab.npy',dm);np.savez('jack/w.npz',W=W,BN=BN,parte=l)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
SHP=co[dm==ix['Shield']];c=SHP.mean(0);v=np.linalg.svd(SHP-c)[2];sn=v[2]*-np.sign(v[2][1]);print('escudo centro',c.round(3),'normal',sn.round(3),'eixo',v[0].round(3),SHP.min(0).round(3),SHP.max(0).round(3))
SWP=co[dm==ix['Sword']];c=SWP.mean(0);v=np.linalg.svd(SWP-c)[2];lam=SWP[SWP[:,2]<.33];v2=np.linalg.svd(lam-lam.mean(0))[2];print('espada',c.round(3),'eixo',v2[0].round(3),'largura(fio)',v2[1].round(3),'fina',v2[2].round(3),'ponta',SWP[SWP[:,2].argmin()].round(3),'fundo lamina',lam.mean(0).round(3))
monta(o,B,W,BN,'Jack','jack/rig.blend')
