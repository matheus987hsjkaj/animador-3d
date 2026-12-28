# Time Magician: esqueleto novo (o .fbx veio sem ossos). uso: python rig_tempo.py [ver]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='tempo/a.blend');o=bpy.data.objects['Time_Magician']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T
nrm=np.zeros(n*3);o.data.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml;pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)
# ---- cores: cada peca do modelo tem a sua
verm=(r>.3)&(g<r*.42)&(b<r*.55);ouro=(r>.25)&(g>r*.38)&(b<r*.45);bran=(r>.4)&(g>r*.85)&(b>r*.85);tec=(b>r*1.05)&~bran
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x, cajado na direita)
SHL,ELL,WRL,HTL=A([.246,-.020,.675]),A([.284,.006,.570]),A([.330,.026,.478]),A([.392,.135,.350])
SHR,ELR,WRR,HTR=A([-.205,.010,.640]),A([-.282,-.030,.425]),A([-.298,-.100,.500]),A([-.305,-.226,.560])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(.028,.05,.20),(.028,.04,.42)),('Chest','Hips',(.028,.03,.60),(.028,.0,.74)),('Head','Chest',(.028,-.045,.775),(.028,-.045,.93))]
for s,SH,EL,WR,HT in(('L',SHL,ELL,WRL,HTL),('R',SHR,ELR,WRR,HTR)):
    q=1 if s=='L' else -1;cx=.028
    m=nz_=None
    B+=[('Shoulder.'+s,'Chest',(cx+.135*q,-.03,.69),(cx+.235*q,-.05,.695)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL)),('Elbow.'+s,'UpperArm.'+s,tuple(EL),tuple(EL+(WR-EL)*.4)),('Forearm.'+s,'UpperArm.'+s,tuple(EL),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',(cx+.115*q,.06,.245),(cx+.150*q,.080,.150)),('Foot.'+s,'Thigh.'+s,(cx+.150*q,.085,.150),(cx+.270*q,.035,.05)),('Toes.'+s,'Foot.'+s,(cx+.325*q,.015,.095),(cx+.345*q,.005,.185)),
        ('Cape1.'+s,'Chest',(cx+.115*q,.125,.700),(cx+.235*q,.145,.720)),('Cape2.'+s,'Cape1.'+s,(cx+.235*q,.145,.720),(cx+.370*q,.160,.665)),('Cape3.'+s,'Cape2.'+s,(cx+.370*q,.160,.665),(cx+.480*q,.150,.520))]
B+=[('Collar','Chest',(.028,.150,.700),(.028,.245,.87)),('Staff','Hand.R',(-.325,-.227,.500),(-.252,-.231,.706))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};par={q[0]:q[1] for q in B}
sd={}
sd['Hips']=(z<.60)&(z>.17)&(np.hypot(x-.028,(z-.40)*1.)<.17)&(y<.17)&~((tec)&(y>0))|(verm&(abs(x-.028)<.12)&(z<.55)&(z>.18))
rc=np.hypot(x-.028,y+.047)
sd['Chest']=ouro&(z>.62)&(rc<.150)
sd['Head']=verm&(z>.80)&(rc<.10)
for s,q in(('L',1),('R',-1)):
    cx=(x-.028)*q;arm=comps(E,verm)
    sd['Shoulder.'+s]=ouro&(z>.58)&(cx>.19)&(y<.07)&(y>-.185)
    lado=verm&(cx>.10)&(z<.70)
    tubo=np.zeros(n,bool)
    for k in np.unique(arm[lado]):
        w=lado&(arm==k)
        if 180<w.sum()<420 and cx[w].mean()>.2:tubo|=w
    print('tubo',s,tubo.sum());sd['UpperArm.'+s]=tubo
    sd['Hand.'+s]=bran&(cx>.18)&((z<.56) if s=='L' else (y<-.07))
    sd['Thigh.'+s]=ouro&(z<.32)&(cx>.02)&(y>-.07);sd['Foot.'+s]=tec&(z<.21)&(cx>.03)
sd['Staff']=(x<-.2)&(y<-.19)&~bran&~((z>.46)&(z<.60)&~tec)
sd['Collar']=tec&(y>.045)&(z>.42)
for k in sd:
    if sd[k].sum()<8:print('POUCA SEMENTE',k,sd[k].sum())
ov=sum(v.astype(int) for v in sd.values());print('sementes repetidas',(ov>1).sum(),[(k,int((sd[k]&(ov>1)).sum())) for k in sd if (sd[k]&(ov>1)).any()])
for k in sd:sd[k]=sd[k]&(ov<2)
K,lb,_=rotula(co,E,sd,pen);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in lb]]=1;W=limpa(E,W,mn=25)
is_=lambda k:W[:,ix[k]]>.5
# ---- partes que dobram: peso pela posicao ao longo da peca
st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def reparte(m,ks,p):  # ks: ossos; p: pesos por vertice
    W[m]=0
    for k,v in zip(ks,p):W[m,ix[k]]+=v
def ao_longo(m,pts):  # comprimento de arco na linha central
    P=A(pts);L=np.linalg.norm(np.diff(P,axis=0),axis=1);C=np.r_[0,np.cumsum(L)];best=np.full(m.sum(),9.);s=np.zeros(m.sum())
    for i in range(len(L)):
        d,t=seg(co[m],P[i],P[i+1]);h=d<best;best[h]=d[h];s[h]=C[i]+t[h]*L[i]
    return s
LCR=[(-.172,-.022,.665),(-.205,.010,.625),(-.224,.022,.579),(-.247,.022,.507),(-.262,.007,.460),(-.276,-.020,.427),(-.289,-.063,.432),(-.298,-.090,.480),(-.300,-.105,.510)]
LCL=[(.246,-.024,.690),(.255,-.005,.640),(.271,.012,.594),(.286,.006,.564),(.301,.010,.539),(.313,.010,.510),(.330,.026,.475)]
for s,LC,EL in(('L',LCL,ELL),('R',LCR,ELR)):
    m=is_('UpperArm.'+s);a=ao_longo(m,LC);C=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A(LC),axis=0),axis=1))]
    ce=C[3] if s=='L' else (C[5]+.004);w=.045 if s=='L' else .050;fim=C[-1]
    u1=1-st((a-ce+w)/w);u3=st((a-ce)/w);e_=1-u1-u3;hd=st((a-fim+.012)/.024)*.5*(1 if s=='L' else 1);u0=1-st((a+.004)/.040)
    reparte(m,['Shoulder.'+s,'UpperArm.'+s,'Elbow.'+s,'Forearm.'+s,'Hand.'+s],[u0,u1*(1-u0),e_,u3*(1-hd),u3*hd])
    h=is_('Hand.'+s);WR,HT=(WRL,HTL) if s=='L' else (WRR,HTR);d=nz_=(HT-WR)/np.linalg.norm(HT-WR);t=(co[h]-WR)@d;k=.5*(1-st((t+.010)/.045));reparte(h,['Forearm.'+s,'Hand.'+s],[k,1-k])
rig=np.zeros(n,bool);dm=W.argmax(1)
# capa: gola em pe e duas abas de 3 ossos
cp=is_('Collar');cx=abs(x-.028);aba=cp&~((cx<.215)&((z>.80)|((z>.60)&(y>.165)&(cx<.135))))
w1=st((cx-.10)/.09);w2=st((cx-.20)/.10);w3=st((cx-.33)/.10);sobe=st((z-.72)/.12)
gola=cp&~aba
for s,q in(('L',1),('R',-1)):
    m=aba&((x-.028)*q>=0);a1,a2,a3=w1[m],w2[m],w3[m];reparte(m,['Chest','Cape1.'+s,'Cape2.'+s,'Cape3.'+s],[1-a1,a1*(1-a2),a2*(1-a3),a3])
q=sobe[gola];reparte(gola,['Chest','Collar'],[1-q,q])
# bico dos sapatos
for s in'LR':m=is_('Foot.'+s)&((x-.028)*(1 if s=='L' else -1)>.25);k=st((z[m]-.09)/.07);reparte(m,['Foot.'+s,'Toes.'+s],[1-k,k])
# corpo: rigido embaixo, o topo acompanha as engrenagens do pescoco
m=is_('Hips');k=st((z[m]-.555)/.085);reparte(m,['Hips','Chest'],[1-k,k])
dm=W.argmax(1);base=W.copy()
for k in('Head','Staff','Shoulder.L','Shoulder.R','Thigh.L','Thigh.R'):rig|=W[:,ix[k]]>.99
rig|=ouro&(W[:,ix['Chest']]>.99);rig|=(W[:,ix['Hips']]>.99)&~(M@((W[:,ix['Hips']]<.99).astype(float))>0)
rig|=(W[:,ix['Hand.R']]>.99)&(y<-.18)|(W[:,ix['Hand.L']]>.99)&(y>.09)
it=np.full(n,4);it[cp]=6
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.save('tempo/lab.npy',dm);np.savez('tempo/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
from collections import Counter
c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes entre pecas que nao sao pai e filho',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0]})
if 'ver' in sys.argv:
    PAL=np.random.default_rng(7).random((60,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=W@(PAL[:len(BN)]**1.6);ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='tempo/ver.blend')
else:monta(o,B,W,BN,'Time_Magician','tempo/rig.blend')
