# Battle Ox (Touro Guerreiro): esqueleto refeito (os pesos do Tripo misturavam peito, ombreiras e quadril). uso: python rig_touro.py [ver]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='touro/a.blend');o=bpy.data.objects['Battle_Ox']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T
nrm=np.zeros(n*3);o.data.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml   # >0 = vinco (concavo)
pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)
# ---- cores
pele=(r<.30)&(g>r*.5)&(g<r*.95)&(b<r*.85);ouro=(r>.35)&(g>r*.55)&(b<r*.45);verm=(r>.25)&(g<r*.3);verde=(g>r*1.12)&(g>b*1.12)&(r<.3);aco=(b>r*.98)&(b>g*.95)&(b>.18)
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x, a mao do machado)
SHL,ELL,WRL,HTL=A([.232,.004,.735]),A([.276,-.072,.553]),A([.148,-.192,.526]),A([.045,-.218,.537])
SHR,ELR,WRR,HTR=A([-.158,.092,.735]),A([-.212,.124,.543]),A([-.266,.048,.414]),A([-.285,.015,.325])
HL,KL,AL,TL=A([.102,.022,.405]),A([.172,-.042,.250]),A([.217,.036,.098]),A([.258,-.090,.008])
HR,KR,AR,TR=A([-.062,.038,.405]),A([-.147,-.010,.250]),A([-.148,.079,.098]),A([-.215,-.030,.008])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(.022,.042,.43),(.028,.040,.51)),('Spine','Hips',(.030,.038,.525),(.034,.036,.61)),('Chest','Spine',(.034,.036,.62),(.034,.045,.76)),
   ('Neck','Chest',(.030,.030,.775),(.024,.018,.825)),('Head','Neck',(.024,.012,.835),(.020,-.02,.95))]
for s,SH,EL,WR,HT,HP,KN,AN,TO,cl in(('L',SHL,ELL,WRL,HTL,HL,KL,AL,TL,(.085,.02,.725)),('R',SHR,ELR,WRR,HTR,HR,KR,AR,TR,(-.030,.075,.725))):
    q=1 if s=='L' else -1
    B+=[('Shoulder.'+s,'Chest',cl,tuple(SH)),('Pad.'+s,'Shoulder.'+s,tuple(SH),tuple(SH+[.03*q,0,.13])),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL)),('Forearm.'+s,'UpperArm.'+s,tuple(EL),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',tuple(HP),tuple(KN)),('Shin.'+s,'Thigh.'+s,tuple(KN),tuple(AN)),('Foot.'+s,'Shin.'+s,tuple(AN),tuple(TO))]
B.append(('Axe','Hand.L',(.052,-.215,.545),(-.02,-.205,.62)))
RB=A([(.02,.132,.385),(.028,.178,.29),(.060,.213,.235),(.125,.253,.209),(.200,.264,.230),(.275,.253,.235),(.345,.245,.17)])
for i in range(6):B.append((f'Tail{i+1}','Hips' if i==0 else f'Tail{i}',tuple(RB[i]),tuple(RB[i+1])))
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B}
D=lambda k:seg(co,H[k],T[k])
def f(k,rad,a=.2,bb=.8):d,t=D(k);return (d<rad)&(t>a)&(t<bb)
sd={};fr=y<.02
sd['Hips']=(z>.40)&(z<.475)&(abs(x-.025)<.13)&(verm|ouro)&(y>-.09)
sd['Spine']=(z>.545)&(z<.585)&(abs(x-.03)<.10)&pele&(y>-.075)&(y<.16)
sd['Chest']=((z>.63)&(z<.72)&(x>-.06)&(x<.11)&(y>-.115)&(y<-.02)&(verm|ouro))|((z>.62)&(z<.78)&(x>-.03)&(x<.14)&(y>.09)&pele)|((z>.755)&(z<.80)&(abs(x-.022)<.07)&ouro&(y<-.03)&(y>-.115)&(nrm[:,2]>-.2)&(z<.77))
sd['Chest']|=pele&(z>.60)&(z<.66)&(x>-.105)&(x<.165)&(y>-.08)&(y<.17)|(pele&(z>.66)&(z<.80)&(x>-.045)&(x<.15)&(y>.09));sd['Spine']|=pele&(z>.53)&(z<.585)&(x>-.09)&(x<.155)&(y>-.075)&(y<.14)
sd['Neck']=pele&(z>.79)&(z<.83)&(y>.01)&(y<.07)&(abs(x-.02)<.06)
sd['Head']=((z>.865)&(abs(x-.02)<.19)&(y<.08)&(verm|ouro))|(pele&(z>.77)&(z<.85)&(y<-.085)&(abs(x-.02)<.04))
for s,q in(('L',1),('R',-1)):
    cx=(x-.02)*q
    sd['Pad.'+s]=(z>.75)&(cx>.155)&(verm|ouro)
    us=((x-.037)*.9755+(y-.048)*-.2198)*q;sd['Pad.'+s]|=ouro&(us>.118)&(z>.675)
    sd['UpperArm.'+s]=f('UpperArm.'+s,.085,.45,.80)&pele;sd['Forearm.'+s]=f('Forearm.'+s,.085,.35,.85)&(verm|ouro)
    sd['Hand.'+s]=f('Hand.'+s,.075,.25,1.1)&pele
    sd['Thigh.'+s]=f('Thigh.'+s,.10,.50,.80)&pele;sd['Shin.'+s]=f('Shin.'+s,.08,.25,.80);sd['Foot.'+s]=(z<.055)&(x*q>.08)
sd['Axe']=(aco&(x<.06)&(y<-.12)&(z>.5))|(verde&(y<-.12))
for i in range(6):sd[f'Tail{i+1}']=f(f'Tail{i+1}',.06 if i>4 else .03,.25,.9 if i<5 else 1.6)&pele&(y>.12)&((z<.36) if i==0 else True)
for k in sd:
    if sd[k].sum()<8:print('POUCA SEMENTE',k,sd[k].sum())
ov=sum(v.astype(int) for v in sd.values());print('sementes repetidas',(ov>1).sum(),[ (k,int((sd[k]&(ov>1)).sum())) for k in sd if (sd[k]&(ov>1)).any()])
K,lb,_=rotula(co,E,sd,pen);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in lb]]=1
W=limpa(E,W,mn=20)
is_=lambda k:W[:,ix[k]]>.5
def poe(m,k):W[m]=0;W[m,ix[k]]=1
# elmo x gola: a gola e a parte dourada separada do elmo pela pele do pescoco
met=~pele&(z>.70)&(r>.22)&(b<r*.6);
for _ in range(3):
    lm=comps(E,met);u,c=np.unique(lm[met],return_counts=True);top=lm[np.argmax(np.where(met,z,-1))]
    if not (lm[np.where(met&(abs(x-.022)<.02)&(z<.76)&(y<-.09))[0]]==top).any():break
    q=(M@(~met).astype(float))/dg;met&=q<.34
elmo=met&(lm==top);print('elmo',elmo.sum(),co[elmo].min(0).round(2),co[elmo].max(0).round(2))
em=(M@elmo.astype(float))>0;elmo|=em&~(z<.74)
sg={'Head':elmo|(pele&(y<-.085)&(z>.76)&(abs(x-.02)<.05)),'Chest':(ouro|verm)&~elmo&(z>.7)&(abs(x-.022)<.11)&~is_('Pad.L')&~is_('Pad.R')&(M@elmo.astype(float)==0)}
gola=(is_('Head')|is_('Neck'))&~elmo&(ouro|verm)&(z>.70)
K2,l2,_=rotula(co,E,sg,pen);poe(gola&(l2==1),'Chest');poe(gola&(l2==0),'Head')
poe(is_('Chest')&(x>-.068)&(x<-.018)&(y<-.045)&(z>.762),'Head')   # aba direita do elmo
# ombreira: aro dourado inteiro rigido; o cinto que desce para a axila fica no peito
for s,q in(('L',1),('R',-1)):
    cx=(x-.02)*q;u_=is_('UpperArm.'+s)&(ouro|verm)&(z>.6)
    K3,l3,_=rotula(co,E,{'P':is_('Pad.'+s)&(ouro|verm)&(z>.72),'C':is_('Chest')&(ouro|verm)|((ouro)&(z<.625)&(z>.58)&(cx>.08)&(cx<.19))},pen)
    poe(u_&(l3==0),'Pad.'+s);poe(u_&(l3==1),'Chest')
    K4,l4,_=rotula(co,E,{'C':is_('Chest'),'U':is_('UpperArm.'+s)},pen);v_=is_('Pad.'+s)&pele&(((M@pele.astype(float))/dg)>.75);poe(v_&(l4==0),'Chest');poe(v_&(l4==1),'UpperArm.'+s)
W=limpa(E,W,mn=12)
# machado: o cabo entra no punho; cor e distancia ao eixo do cabo decidem
dm=W.argmax(1);rig=np.zeros(n,bool)
for k in('Axe','Hand.L','Pad.L','Pad.R','Head','Foot.L','Foot.R'):rig|=dm==ix[k]
u_ax=abs((x-.037)*.9755+(y-.048)*-.2198);peca=(dm==ix['Chest'])&ouro&(((u_ax>.075)&(z>.57))|(z>.70))   # gola e cinto da axila: metal nao estica, quem estica e a pele
q=(M@peca.astype(float))/dg;peca|=(dm==ix['Chest'])&(q>.5);rig|=peca;anel=((M@peca.astype(float))>0)&~rig;W[anel]=0;W[anel,ix['Chest']]=1;rig|=anel
for s in'LR':k_=(dm==ix['Pad.'+s])&(ouro|verm);an=((M@k_.astype(float))>0)&~rig&~verm&~((dm==ix['Chest'])&(ouro|(r>.2)));W[an]=0;W[an,ix['Pad.'+s]]=1;rig|=an
print('pecas rigidas do peito',peca.sum())
it=np.full(n,10)
for k,v in {'Hand.R':3,'Hand.L':2,'Neck':8,'Spine':14,'Hips':12,'Thigh.L':12,'Thigh.R':12,'Chest':9,'Shin.L':9,'Shin.R':9,'UpperArm.L':10,'UpperArm.R':10,'Forearm.L':8,'Forearm.R':8}.items():it[dm==ix[k]]=v
for i in range(6):it[dm==ix[f'Tail{i+1}']]=6
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.save('touro/lab.npy',dm);np.savez('touro/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
from collections import Counter
par={b_[0]:b_[1] for b_ in B};c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes estranhas',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0]})
if 'ver' in sys.argv:
    PAL=np.random.default_rng(5).random((60,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=W@(PAL[:len(BN)]**1.6);ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='touro/ver.blend')
else:monta(o,B,W,BN,'Battle_Ox','touro/rig.blend')
