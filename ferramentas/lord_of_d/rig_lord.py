# Lord of D.: esqueleto refeito (pesos do Tripo misturavam ombreiras com a capa e o peito com o ombro). uso: python rig_lord.py [ver]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='lord/a.blend');o=bpy.data.objects['Lord_of_D']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T
gnT=[q.name for q in o.vertex_groups];WT=np.zeros((n,len(gnT)))
for v in o.data.vertices:
    for q in v.groups:WT[v.index,q.group]=q.weight
dmT=A(gnT)[WT.argmax(1)].astype(str);capeT=np.char.startswith(dmT,'Cape')
nz_=lambda v:v/np.linalg.norm(v)
# ---- regioes
claro=(r>.22)&(r>b*1.12)&(g>r*.55)   # dourado/osso; a gola vermelha fica de fora
padR=capeT&claro&(z>.62)&(x<-.08)&(y<.17);padL=capeT&claro&(z>.62)&(x>.08)&(y<.17)
def cresce(m,reg,it=2):
    M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr()
    for _ in range(it):m=m|((M@m.astype(float))>0)&reg
    return m
def maior(m):
    l=comps(E,m);u,c=np.unique(l[m],return_counts=True);k=np.zeros(n,bool)
    for q,cc_ in zip(u,c):
        if cc_>=40:k|=l==q
    return k
padR=maior(cresce(padR,capeT&(z>.6)&(x<-.06)&(y<.17)&claro,3));padL=maior(cresce(padL,capeT&(z>.6)&(x>.06)&(y<.17)&claro,3))
cape=capeT&~padR&~padL;body=~capeT
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x)
HL,KL,AL,TL,EL=A([.06,.03,.47]),A([.097,.03,.30]),A([.135,.07,.088]),A([.17,-.01,.03]),A([.205,-.06,.01])
HR,KR,AR,TR,ER=A([-.075,.02,.47]),A([-.11,.005,.30]),A([-.155,.045,.088]),A([-.19,-.03,.03]),A([-.215,-.085,.01])
SHL,ELB_L,WRL,HTL=A([.135,.05,.72]),A([.172,.064,.622]),A([.19,.025,.48]),A([.195,.012,.39])
SHR,ELB_R,WRR,HTR=A([-.142,.02,.72]),A([-.175,-.038,.655]),A([-.160,-.168,.703]),A([-.142,-.29,.72])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,.03,.49),(0,.025,.575)),('Spine','Hips',(0,.025,.575),(0,.02,.66)),('Chest','Spine',(0,.02,.66),(0,.03,.775)),
   ('Neck','Chest',(0,.03,.775),(0,.025,.815)),('Head','Neck',(0,.025,.815),(0,.03,.95))]
for s,SH,EL_,WR,HT,HP,KN,AN,TO,EN,q in(('L',SHL,ELB_L,WRL,HTL,HL,KL,AL,TL,EL,1),('R',SHR,ELB_R,WRR,HTR,HR,KR,AR,TR,ER,-1)):
    B+=[('Shoulder.'+s,'Chest',(.03*q,.035,.725),tuple(SH)),('Pad.'+s,'Shoulder.'+s,tuple(SH),tuple(SH+[.06*q,0,.07])),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL_)),('Forearm.'+s,'UpperArm.'+s,tuple(EL_),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',tuple(HP),tuple(KN)),('Shin.'+s,'Thigh.'+s,tuple(KN),tuple(AN)),('Foot.'+s,'Shin.'+s,tuple(AN),tuple(TO)),('Toes.'+s,'Foot.'+s,tuple(TO),tuple(EN))]
# capa: 5 colunas (angulo em volta do corpo, 0 = costas) x 3 segmentos
YC=.05;th=np.degrees(np.arctan2(x,y-YC))
CA=[-105,-55,0,55,105];CZ=[.76,.56,.37,.15];CN='ABCDE'
J={}
for k,a in enumerate(CA):
    for j,zz in enumerate(CZ):
        m=cape&(abs(z-zz)<.03)&(abs(th-a)<14)
        if m.sum()<5:m=cape&(abs(z-zz)<.05)&(abs(th-a)<25)
        J[k,j]=co[m].mean(0)
    for j in range(3):B.append((f'Cape{CN[k]}{j+1}','Chest' if j==0 else f'Cape{CN[k]}{j}',tuple(J[k,j]),tuple(J[k,j+1])))
# dedos: um osso por dedo (garras ja curvas); cada dedo vai da ponta ate onde se separa dos outros. ordem: polegar, indicador, medio, anelar, minimo
PONTA={'L':[(.153,-.025,.431),(.179,.007,.385),(.170,.040,.392),(.178,.062,.405),(.174,.075,.427)],'R':[(-.080,-.225,.690),(-.120,-.283,.723),(-.150,-.281,.701),(-.154,-.260,.678),(-.174,-.241,.662)]}
DEDO={};EIXO={}
for s,WR,EL_,HT in(('L',WRL,ELB_L,HTL),('R',WRR,ELB_R,HTR)):
    d_,t_=seg(co,WR,HT+(HT-WR)*.5);hd=body&(d_<.09)&((co-EL_)@(WR-EL_)/np.linalg.norm(WR-EL_)>np.linalg.norm(WR-EL_)-.03)
    hd&=(np.linalg.norm(co-WR,axis=1)<.13)&((x>.135) if s=='L' else (y<-.13));l=comps(E,hd);hd&=l==l[np.where(hd)[0][np.linalg.norm(co[hd]-HT,axis=1).argmin()]]
    e=E[hd[E[:,0]]&hd[E[:,1]]];g=dijkstra(graph(co,e),False,np.where(hd&(np.linalg.norm(co-WR,axis=1)<.03))[0],min_only=True);g[~hd]=-1;g[np.isinf(g)]=-1
    tip=[]
    for p in PONTA[s]:c_=hd&(np.linalg.norm(co-A(p),axis=1)<.007);i_=np.where(c_)[0];tip.append(i_[g[i_].argmax()])
    for k,i_ in enumerate(tip):
        for t0 in np.arange(.0,.12,.003):
            if g[i_]<=t0:print('SEM DEDO',s,k);break
            m=hd&(g>t0);l=comps(E,m)
            if not any(l[j_]==l[i_] for j_ in tip if j_!=i_):break
        m=m&(l==l[i_]);nome=f'Dedo{k}.{s}';DEDO[nome]=m;b0=co[m&(g<t0+.010)].mean(0);tp=co[i_];ch=nz_(tp-b0);q_=co[m]-b0;h_=q_-np.outer(q_@ch,ch);meio=co[m&(abs(g-(t0+g[i_])/2)<.008)].mean(0)
        EIXO[nome]=nz_(np.cross(meio-b0,tp-meio));B.append((nome,'Hand.'+s,tuple(b0),tuple(tp)));print(nome,m.sum(),'base',b0.round(3),'ponta',tp.round(3),'eixo',EIXO[nome].round(2),'t0',round(t0,3))
np.savez('lord/dedos.npz',**{k.replace('.','_'):v for k,v in EIXO.items()})
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B}
for k in range(5):print('capa',CN[k],[np.round(J[k,j],3) for j in range(4)])
# ---- pesos do corpo: sementes perto do meio de cada osso, rotulo geodesico so dentro do corpo
D=lambda k:seg(co,H[k],T[k])
def f(k,rad,a=.2,bb=.8):d,t=D(k);return (d<rad)&(t>a)&(t<bb)&body
sd={}
sd['Hips']=body&(abs(x)<.06)&(z>.46)&(z<.54);sd['Spine']=body&(abs(x)<.07)&(z>.58)&(z<.64)&(y>-.09)
sd['Chest']=body&(abs(x)<.085)&(z>.67)&(z<.77)&(y>-.07)&(y<.1);sd['Neck']=body&(abs(x)<.04)&(z>.775)&(z<.80)&(y>-.004);sd['Head']=body&(((z>.83)&(abs(x)<.11))|((z>.768)&(y<-.022)&(abs(x)<.055)))
for s in'LR':
    sd['UpperArm.'+s]=f('UpperArm.'+s,.045,.3,.8);sd['Forearm.'+s]=f('Forearm.'+s,.045,.25,.8);sd['Hand.'+s]=f('Hand.'+s,.07,.3,1.4)
    sd['Thigh.'+s]=f('Thigh.'+s,.06,.3,.75);sd['Shin.'+s]=f('Shin.'+s,.06,.25,.75);sd['Foot.'+s]=f('Foot.'+s,.05,.0,.9)&(z>.03);sd['Toes.'+s]=f('Toes.'+s,.05,.3,1.5)&(z<.035)
    sd['Shoulder.'+s]=f('Shoulder.'+s,.04,.5,1.)&(z>.7)
for k in sd:
    if sd[k].sum()<8:print('POUCA SEMENTE',k,sd[k].sum())
eb=E[body[E[:,0]]&body[E[:,1]]];K,lb,_=rotula(co,eb,sd);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in lb]]=1;W[~body]=0
W[padL,ix['Pad.L']]=1;W[padR,ix['Pad.R']]=1
# capa: interpolacao em (angulo, altura) entre as colunas e os segmentos; topo e gola presos no peito
ci=np.clip(np.interp(th,CA,np.arange(5)),0,4);c0=np.floor(ci).astype(int);c1=np.minimum(c0+1,4);fc=ci-c0
hz=np.zeros((n,4))  # Chest, seg1, seg2, seg3
mid=[(CZ[0]+CZ[1])/2,(CZ[1]+CZ[2])/2,(CZ[2]+CZ[3])/2]
zz=z.copy();hz[:,0]=np.clip((zz-mid[0])/(CZ[0]+.06-mid[0]),0,1)
for j in range(3):
    lo=mid[j-1] if j else None;hi=mid[j+1] if j<2 else None
    up=np.clip((zz-mid[j])/((CZ[0]+.06 if j==0 else mid[j-1])-mid[j]),0,1);dn=np.clip((mid[j]-zz)/(mid[j]-(mid[j+1] if j<2 else -1)),0,1)
    hz[:,j+1]=np.where(zz>=mid[j],1-up,1-dn) if j<2 else np.where(zz>=mid[j],1-up,1.)
hz[:,0]=np.where(zz>=mid[0],np.clip((zz-mid[0])/(CZ[0]+.06-mid[0]),0,1),0);hz/=hz.sum(1,keepdims=True)
for i in np.where(cape)[0]:
    W[i,ix['Chest']]+=hz[i,0]
    for j in range(3):
        W[i,ix[f'Cape{CN[c0[i]]}{j+1}']]+=hz[i,j+1]*(1-fc[i]);W[i,ix[f'Cape{CN[c1[i]]}{j+1}']]+=hz[i,j+1]*fc[i]
cb=body.copy()
W[cb]=limpa(E,W.copy(),mn=20)[cb] if 0 else W[cb]
Wb=limpa(E,np.where(body[:,None],W,0),mn=20);W[body]=Wb[body]
for s,WR,EL_ in(('L',WRL,ELB_L),('R',WRR,ELB_R)):   # punho: plano no fim do bracelete
    q=(W[:,ix['Forearm.'+s]]+W[:,ix['Hand.'+s]])>.5;m=((co-WR)@nz_(WR-EL_))>0;W[q]=0;W[q&m,ix['Hand.'+s]]=1;W[q&~m,ix['Forearm.'+s]]=1
gola=body&(W[:,ix['Head']]>.5)&(((r>g*1.8)&(r>.12)&(abs(x)>.05))|((abs(x)>.062)&(z<.822))|(y>.085));W[gola]=0;W[gola,ix['Chest']]=1
for k,m in DEDO.items():W[m]=0;W[m,ix[k]]=1
dm=W.argmax(1);rig=padL|padR|(dm==ix['Head'])
it=np.full(n,6)
for k,v in {'Hand.L':3,'Hand.R':3,'Spine':10,'Neck':8,'Toes.L':4,'Toes.R':4,'Hips':8,'Chest':6}.items():it[(dm==ix[k])&body]=v
it[cape]=2
for k,m in DEDO.items():it[m]=2
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1)
np.save('lord/lab.npy',dm);np.savez('lord/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
from collections import Counter
par={b_[0]:b_[1] for b_ in B};c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes estranhas',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0] and not (k[0].startswith('Cape') and k[1].startswith('Cape'))})
F=np.array([p.vertices[:] for p in o.data.polygons]);np.savez('/root/w/v2.npz',co=co,F=F,lab=dm,names=np.array(BN))
if 'ver' not in sys.argv:monta(o,B,W,BN,'Lord_of_D','lord/rig.blend')
