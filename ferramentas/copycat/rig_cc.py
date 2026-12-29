# Copycat: esqueleto novo (o .fbx veio sem ossos). uso: python rig_cc.py corta ; python rig_cc.py [ver [pec]]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
CORTA='corta' in sys.argv
bpy.ops.wm.open_mainfile(filepath='cc/a.blend' if CORTA else 'cc/c.blend');o=bpy.data.objects['Copycat']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T
nrm=np.zeros(n*3);o.data.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml;dc=np.linalg.norm(col[E[:,0]]-col[E[:,1]],axis=1)
pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)+25*np.clip(dc-.10,0,.5)   # rugas e trocas de cor seguram o rotulo
azul=(b>r*1.7)&(b>g*1.7)&(b>.3);amar=(r>.45)&(g>r*.55)&(b<r*.45);verde=(g>r*1.25)&(g>.15)
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x, espelho na direita)
SHR,ELR,WRR,HTR=A([-.135,.040,.545]),A([-.243,.030,.368]),A([-.108,-.088,.428]),A([-.020,-.118,.480])
SHL,ELL,WRL,HTL=A([.135,.040,.545]),A([.152,.045,.350]),A([.160,-.092,.428]),A([.200,-.215,.480])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,.045,.335),(0,.045,.405)),('Spine','Hips',(0,.045,.405),(0,.042,.480)),('Chest','Spine',(0,.042,.480),(0,.045,.595)),('Head','Chest',(0,.055,.605),(0,.075,.86)),
   ('Hat1','Head',(.070,.074,.905),(.148,.064,.930)),('Hat2','Hat1',(.148,.064,.930),(.212,.066,.905)),('Hat3','Hat2',(.212,.066,.905),(.225,.115,.775)),
   ('Band.R','Head',(-.100,-.050,.855),(-.168,-.010,.880)),('BandT.R','Band.R',(-.168,-.010,.880),(-.196,.030,.945)),('Ring.R','Band.R',(-.170,-.008,.868),(-.180,-.008,.815)),
   ('Band.L','Head',(.135,-.070,.735),(.205,-.010,.702)),('BandT.L','Band.L',(.205,-.010,.702),(.268,.013,.742)),('Ring.L','Band.L',(.200,-.010,.695),(.204,-.008,.645))]
for s,q,SH,EL,WR,HT in(('L',1,SHL,ELL,WRL,HTL),('R',-1,SHR,ELR,WRR,HTR)):
    hp_,kn_,ak=A([.066*q,.045,.315]),A([.079*q,.038,.215]),A([.088*q,.062,.112])
    B+=[('Shoulder.'+s,'Chest',(.045*q,.045,.555),tuple(SH)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL)),('Forearm.'+s,'UpperArm.'+s,tuple(EL),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',tuple(hp_),tuple(kn_)),('Shin.'+s,'Thigh.'+s,tuple(kn_),tuple(ak)),('Foot.'+s,'Shin.'+s,tuple(ak),tuple(ak*[1,1,0]+[.095*q,-.060,.020]))]
B+=[('Mirror','Hand.R',(0,-.119,.470),(0,-.119,.735))]
exec(open('/root/w/dedos_cc.py').read())
for k,(a_,b_,c_) in DD.items():B+=[(k+'1.L','Hand.L',a_,b_),(k+'2.L',k+'1.L',b_,c_)]
B+=[('Tail','Hips',(0,.108,.315),(0,.120,.185))]
CTH=np.radians([-96,-50,0,50,96]);CZ=(.560,.425,.290,.175);cb=azul&(z<.60)&(z>.12)&(np.hypot(x,y-.05)>np.where(z<.36,.16,0))&~((abs(x)<.125)&(y<.137)&(z<.35))&~((abs(x)<.125)&(y<0));th=np.arctan2(x,y-.02)
CP=[]
for i,t in enumerate(CTH):
    p=[]
    for h in CZ:
        for lar in(1,1.4,1.9,2.6):
            q=cb&(abs(z-h)<.025*lar)&(abs(th-t)<np.radians(14*lar))
            if q.sum()>5:break
        p.append((float(np.median(x[q])) if i!=2 else 0.,float(np.median(y[q])),h))
    CP.append(p)
    for j in range(3):B+=[(f'Cape{i}{"abc"[j]}','Chest' if j==0 else f'Cape{i}{"abc"[j-1]}',p[j],p[j+1])]
if not CORTA:print('capa',[[tuple(round(v,3) for v in q) for q in p] for p in CP])
# ---- pecas
sd={};esp_y=(y<-.088)&(y>-.150)
sd['espelho']=(esp_y&(abs(x)<.155)&(z>.575)&(z<.905)&~azul&~amar&~verde)|((abs(x)<.045)&(y<-.098)&(z>.335)&(z<.392)&~verde&~azul&~amar)
sd['maoR']=amar&(x<.075)&(x>-.125)&(y<-.06)&(z>.40)&(z<.56);sd['maoL']=amar&(x>.09)&(y<-.075)&(z<.585)&(z>.365)
up=verde&(abs(x)>.112)&(z>.42)&(z<.535)&(y>-.02)&(y<.09)&(abs(x)<.21)
sd['bracoR']=(up&(x<0))|verde&((x<-.180)|((x<-.105)&(y<-.03)))&(z>.32)&(z<.50);sd['bracoL']=(up&(x>0))|verde&(((x>.118)&(z<.50))|((x>.10)&(y<-.045)))&(z>.32)
sd['tronco']=verde&(abs(x)<.085)&(y>-.05)&(z>.30)&(z<.56)
atras=azul&(abs(x)<.115)&(y<.136)&(y>.07)&(z<.26)&(z>.165);sd['aba']=atras&(z<.30);sd['pernaL']=verde&(x>.03)&(z<.255)&(y<.10);sd['pernaR']=verde&(x<-.03)&(z<.255)&(y<.10)
sd['botaL']=(x>.02)&(z<.125)&(x<.23)&(y<.127)&(amar|(z<.06));sd['botaR']=(x<-.02)&(z<.125)&(x>-.23)&(y<.127)&(amar|(z<.06))
cano=azul&(z<.142)&(z>.085)&(abs(x)<.142)&(y<.127);sd['botaL']|=cano&(x>0);sd['botaR']|=cano&(x<0)
sd['capa']=azul&~atras&~cano&~((abs(x)<.12)&(y<.136)&(z<.35))&(z<.585)&(z>.15)&~esp_y&((abs(x)>.09)|(y>.10));claro=(r>.4)&(b>.35)&(z>.70)&(y>-.05)
sd['bola']=(claro|((r>.45)&(g>.25)&(z>.86)&(y>-.02)&(x>-.02)&(x<.13)))&~amar|((z>.655)&(z<.72)&(y<-.02)&(y>-.075)&(np.hypot(x,(z-.74))<.085))
sd['gola']=azul&(z>.640)&(z<.735)&(y>.0)&(np.hypot(x,y-.08)>.10)&(x<.19)
sd['chapeu']=azul&(z>.86)&(y>.0)&(x>.05)|(azul&(x>.198)&(y>.03)&(z>.76))
sd['faixa']=azul&(y<-.068)&(z>.765)&(y>-.115)&~((abs(x)<.10)&(y<-.112))|(azul&(x<-.12)&(y<.03)&(z>.85))|(azul&(x>.19)&(y<.02)&(z<.745)&(z>.67));sd['anelR']=amar&(x<-.145)&(z>.79);sd['anelL']=amar&(x>.165)&(z>.635)
for k,v in sd.items():
    if v.sum()<15:print('POUCA SEMENTE',k,v.sum())
ov=sum(v.astype(int) for v in sd.values());print('repetidas',int((ov>1).sum()))
for k in sd:sd[k]=sd[k]&(ov<2)
K,lb,_=rotula(co,E,sd,pen);kx={k:i for i,k in enumerate(K)};W1=np.zeros((n,len(K)));W1[np.arange(n),lb]=1;W1=limpa(E,W1,mn=20);is_=lambda k:W1[:,kx[k]]>.5
print({k:int(is_(k).sum()) for k in K})
from collections import Counter
L1=W1.argmax(1);c=Counter(tuple(sorted((K[L1[i]],K[L1[j]]))) for i,j in E if L1[i]!=L1[j]);print('ligacoes entre pecas',dict(c))
def pinta_lab(saida,C):
    ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=C;ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath=saida)
PAL=np.random.default_rng(7).random((60,3))*.9+.08
if 'pec' in sys.argv:pinta_lab('cc/ver.blend',PAL[L1]);sys.exit()
exec(open('/root/w/rig_cc2.py').read())
