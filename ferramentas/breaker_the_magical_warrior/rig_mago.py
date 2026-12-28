# Breaker the Magical Warrior (Magician Warrior): esqueleto refeito. uso: python rig_mago.py [ver]
# os pesos do Tripo punham a mao esquerda no osso do escudo, a barriga na saia e as ombreiras no peito
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='mago/a.blend');o=bpy.data.objects['Breaker']
nz_=lambda v:A(v,float)/np.linalg.norm(v)
co,E=arr(o);n=len(co)
def tripo():
    gnT=[q.name for q in o.vertex_groups];w=np.zeros((len(o.data.vertices),len(gnT)))
    for v in o.data.vertices:
        for q in v.groups:w[v.index,q.group]=q.weight
    return A(gnT)[w.argmax(1)].astype(str)
l=comps(E,np.ones(n,bool));esc=l==np.bincount(l).argsort()[-2]
# o escudo flutuava a 0,039 da mao: encosta no punho sem mudar de forma nem de lado
SHD=A([.010,.034,0.]);me=o.data;co[esc]+=SHD;me.vertices.foreach_set('co',co.ravel());me.update()
PT,PM=A([-.3407,-.2341,.0763]),A([-.1166,-.018,.500]);
def regioes():
    global co,E,n,col,x,y,z,r,g,b,M,dg,dmT,capeT,esc,ds,ts,verde,U
    co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T;l=comps(E,np.ones(n,bool));esc=l==np.bincount(l).argsort()[-2]
    M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
    dmT=tripo();capeT=np.char.find(dmT,'Cape')>=0;U=nz_(PT-PM);d=co-PM;ts=d@U;ds=np.linalg.norm(d-np.outer(ts,U),axis=1);verde=(g>r*1.12)&(g>b*1.15)
regioes()
viz=lambda m:(M@m.astype(float))/dg
# espada: guarda, lamina, e o cabo ate o pomo
lam=(dmT=='Sword')&(ds<.075);CC,CD=A([-.1322,-.0118,.4708]),None   # eixo do cabo, medido nos vertices verdes
def cab():
    m=verde&(x<-.10)&(x>-.165)&(z>.415)&(z<.515)&(y<.02)&(y>-.06);p=co[m];c=p.mean(0);v=np.linalg.svd(p-c)[2][0];v*=np.sign(v[2]);t=(co-c)@v;d=np.linalg.norm(co-c-np.outer(t,v),axis=1);return (d<.0128)&(t>-.036)&(t<.06),t
cabo,tc=cab()
perto=(x<-.10)&(z>.42)&(z<.53)&(y<.03)&~capeT&(dmT!='Sword')&(np.linalg.norm(co-A([-.14,-.02,.47]),axis=1)<.07)
corta(o,cabo&(tc>-.028),perto&~cabo&(tc>-.028),0);regioes();cabo,tc=cab();lam=(dmT=='Sword')&(ds<.075);
espada=lam|cabo;print('espada',lam.sum(),'cabo',cabo.sum(),co[cabo].min(0).round(3),co[cabo].max(0).round(3))
tab=(abs(x)<.045+.0*z)&(y<-.028)&(z<.475)&(z>.10)&~capeT&~espada&~esc&np.isin(dmT,['LeftSkirt01','LeftSkirt02','RightSkirt01','RightSkirt02'])
print('tabardo',tab.sum(),co[tab].min(0).round(3),co[tab].max(0).round(3))
cape=capeT&~((z>.60)&(abs(x)<.028));
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x)
SH=A([.112,.004,.685]);EL=A([.150,.006,.572]);WRL,HTL=A([.169,-.044,.470]),A([.170,-.066,.418]);WRR,HTR=A([-.160,-.026,.462]),A([-.166,-.050,.405])
HP,KN,AN,TO,EN=A([.056,.006,.448]),A([.083,-.010,.275]),A([.105,.016,.075]),A([.128,-.042,.022]),A([.160,-.095,.006]);S_=A([-1,1,1])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,.006,.470),(0,.004,.545)),('Spine','Hips',(0,.004,.550),(0,.004,.612)),('Chest','Spine',(0,.004,.615),(0,.004,.725)),('Neck','Chest',(0,.000,.735),(0,-.010,.768)),('Head','Neck',(0,-.012,.772),(0,-.015,.95))]
for s,q in(('L',A([1,1,1])),('R',S_)):
    WR,HT=(WRL,HTL) if s=='L' else (WRR,HTR)
    B+=[('Shoulder.'+s,'Chest',tuple(A([.035,.004,.690])*q),tuple(SH*q)),('Pad.'+s,'Shoulder.'+s,tuple(A([.088,.004,.715])*q),tuple(A([.200,.01,.800])*q)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH*q),tuple(EL*q)),('Forearm.'+s,'UpperArm.'+s,tuple(EL*q),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',tuple(HP*q),tuple(KN*q)),('Shin.'+s,'Thigh.'+s,tuple(KN*q),tuple(AN*q)),('Foot.'+s,'Shin.'+s,tuple(AN*q),tuple(TO*q)),('Toes.'+s,'Foot.'+s,tuple(TO*q),tuple(EN*q))]
B+=[('Sword','Hand.R',tuple(PM+U*.10),tuple(PM+U*.25)),('Shield','Hand.L',(.205,-.075,.44),(.205,-.075,.56)),('Tab1','Hips',(0,-.045,.430),(0,-.055,.300)),('Tab2','Tab1',(0,-.055,.300),(0,-.058,.140))]
# capa: 3 colunas por metade x 3 segmentos (a,b,c = direita dele de fora para dentro; d,e,f = esquerda de dentro para fora)
th=np.degrees(np.arctan2(x,y));CA=[-70,-47,-20,20,47,70];CZ=[.70,.50,.32,.12];CN='ABCDEF';J={}
for k,a in enumerate(CA):
    for j,zz in enumerate(CZ):
        t_=.03
        while True:
            m=cape&(abs(z-zz)<t_)&(abs(th-a)<(12 if abs(a)>20 else 16));t_+=.015
            if m.sum()>4:break
        J[k,j]=co[m].mean(0)
    J[k,0][2]=.70
    for j in range(3):B.append((f'Cape{CN[k]}{j+1}','Chest' if j==0 else f'Cape{CN[k]}{j}',tuple(J[k,j]),tuple(J[k,j+1])))
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B}
nrm=np.zeros(n*3);me.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3);el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml;pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)
D=lambda k:seg(co,H[k],T[k]);body=~cape&~esc&~espada&~tab
def f(k,rad,a=.2,bb=.8):d,t=D(k);return (d<rad)&(t>a)&(t<bb)&body
ouro=(r>.3)&(g>r*.5)&(b<r*.45);sd={}
sd['Hips']=body&(abs(x)<.055)&(z>.475)&(z<.535);sd['Spine']=body&(abs(x)<.06)&(z>.56)&(z<.585);sd['Chest']=body&(abs(x)<.075)&(z>.61)&(z<.725)
sd['Chest']|=body&(abs(x)<.09)&(z>.60)&(z<.70)&(y<-.045);sd['Neck']=body&(abs(x)<.055)&(z>.742)&(z<.756)&(y>-.04);sd['Head']=body&((z>.785)&(abs(x)<.125)&(z>.80-.0)|((z>.775)&(abs(x)<.06))|((r<.08)&(z>.75)&(y<-.05)&(abs(x)<.04)))
for s,q in(('L',1),('R',-1)):
    X=x*q;sd['Pad.'+s]=body&(((X>.115)&(z>.735))|((X>.165)&(z>.69)));sd['UpperArm.'+s]=f('UpperArm.'+s,.046,.25,.72)&(y<.045);sd['Forearm.'+s]=f('Forearm.'+s,.062,.12,.85)&(z<.585)&(X>.10)
    sd['Forearm.'+s]|=body&ouro&(X>.165)&(z>.49)&(z<.64);sd['Hand.'+s]=f('Hand.'+s,.05,.35,1.6)
    sd['Thigh.'+s]=f('Thigh.'+s,.06,.35,.72);sd['Shin.'+s]=f('Shin.'+s,.06,.12,.85);sd['Foot.'+s]=f('Foot.'+s,.05,.1,.75);sd['Toes.'+s]=f('Toes.'+s,.05,.25,1.6)&(z<.04)
    sd['Shin.'+s]|=body&ouro&(X>.03)&(y<-.045)&(z>.25)&(z<.36)   # joelheira de ponta: vai com a canela
for k in sd:
    if sd[k].sum()<6:print('POUCA SEMENTE',k,sd[k].sum())
ov=sum(v.astype(int) for v in sd.values());print('sementes repetidas',(ov>1).sum(),[(k,int((sd[k]&(ov>1)).sum())) for k in sd if (sd[k]&(ov>1)).any()])
eb=body[E[:,0]]&body[E[:,1]];K,lb,_=rotula(co,E[eb],sd,pen[eb]);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in lb]]=1;W[~body]=0
Wb=limpa(E,np.where(body[:,None],W,0),mn=20);W[body]=Wb[body]
q_=(W[:,ix['Forearm.R']]+W[:,ix['Hand.R']])>.5;m=((co-WRR)@nz_(WRR-EL*S_))>-.004;W[q_]=0;W[q_&m,ix['Hand.R']]=1;W[q_&~m,ix['Forearm.R']]=1   # punho reto, logo acima de onde o cabo se funde
W[espada]=0;W[espada,ix['Sword']]=1;W[esc]=0;W[esc,ix['Shield']]=1
# tabardo: topo no quadril
def faixa(zz,pts):  # pesos lineares entre alturas centrais; pts=[(osso,z)]
    return
t1=np.clip((.440-z)/.07,0,1);t2=np.clip((.335-z)/.07,0,1);W[tab]=0;W[tab,ix['Hips']]=(1-t1)[tab];W[tab,ix['Tab1']]=(t1*(1-t2))[tab];W[tab,ix['Tab2']]=(t1*t2)[tab]
# capa: interpolacao em (angulo, altura), sem misturar as metades
lado=x>0;ci=np.where(lado,np.interp(th,CA[3:],[3,4,5]),np.interp(th,CA[:3],[0,1,2]));c0=np.minimum(np.floor(ci).astype(int),np.where(lado,4,1));fc=ci-c0;c1=c0+1
mid=[(CZ[j]+CZ[j+1])/2 for j in range(3)];hz=np.zeros((n,4));TOP=.655
hz[:,0]=np.clip((z-mid[0])/(TOP-mid[0]),0,1);hz[:,1]=np.where(z>=mid[0],1-hz[:,0],np.clip((z-mid[1])/(mid[0]-mid[1]),0,1));hz[:,2]=np.where(z>=mid[1],np.clip((mid[0]-z)/(mid[0]-mid[1]),0,1),np.clip((z-mid[2])/(mid[1]-mid[2]),0,1));hz[:,3]=np.where(z>=mid[1],0,1-hz[:,2])
W[cape]=0
for i in np.where(cape)[0]:
    W[i,ix['Chest']]+=hz[i,0]
    for j in range(3):W[i,ix[f'Cape{CN[c0[i]]}{j+1}']]+=hz[i,j+1]*(1-fc[i]);W[i,ix[f'Cape{CN[c1[i]]}{j+1}']]+=hz[i,j+1]*fc[i]
dm=W.argmax(1);rig=esc|espada
for k in('Head','Pad.L','Pad.R','Hand.R'):rig|=dm==ix[k]
# a faixa dourada do peitoral passa por baixo da axila: metal fica rigido no peito, quem estica e a pele vermelha do braco
met=(r>.3)&(g>r*.45)&(b<r*.5);faixa_=body&met&(abs(x)<.0965)&(z>.592)&(z<.700);k_=viz(faixa_);faixa_|=body&(k_>.45)&(abs(x)<.0965)&(z>.592)&(z<.70)
an=(viz(faixa_)>0)&body&~faixa_&(abs(x)<.104)&(z<.70);W[faixa_|an]=0;W[faixa_|an,ix['Chest']]=1;rig|=faixa_|an;dm=W.argmax(1);print('faixa do peitoral',faixa_.sum(),'anel',an.sum())
it=np.full(n,5)
for k,v in {'Hand.L':3,'Neck':6,'Spine':10,'Hips':8,'Chest':4,'Thigh.L':7,'Thigh.R':7,'Shin.L':4,'Shin.R':4,'Foot.L':4,'Foot.R':4,'Toes.L':4,'Toes.R':4,'UpperArm.L':8,'UpperArm.R':8,'Forearm.L':3,'Forearm.R':3}.items():it[(dm==ix[k])&body]=v
it[cape|tab]=2;it[(abs(x)<.06)&(y<-.02)&(z>.36)&(z<.45)&~cape]=6
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.save('mago/lab.npy',dm);np.savez('mago/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
from collections import Counter
par={b_[0]:b_[1] for b_ in B};c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes estranhas',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0] and not(k[0][:4]=='Cape' and k[1][:4]=='Cape')})
if 'ver' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath='mago/ver.blend')
else:monta(o,B,W,BN,'Breaker','mago/rig.blend')
