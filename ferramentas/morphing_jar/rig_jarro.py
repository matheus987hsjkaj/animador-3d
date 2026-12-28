# Morphing Jar: esqueleto novo (o .fbx veio sem ossos). O pote e um corpo so, de barro que deforma; o rosto (olho e dentes) sobe e afunda na boca do pote. python rig_jarro.py [ver]
import sys;sys.path.insert(0,'/root/w')
from prep_jarro import *
bpy.ops.wm.open_mainfile(filepath='jarro/a.blend');o=bpy.data.objects['Morphing_Jar'];d=np.load('jarro/d1.npz');co,col,E,F,L,N,h0=[d[k] for k in('co','col','E','F','L','N','h0')];n=len(co);x,y,z=co.T
st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));U,V,Hh,r,a=eixos(co,N,h0);VD=A([0,-N[2],N[1]]);P3=lambda u,v,h:A([1.,0,0])*u+VD*v+N*(h+h0)
nrm=np.zeros_like(co);fn=np.cross(co[F[:,1]]-co[F[:,0]],co[F[:,2]]-co[F[:,0]])
for k in range(3):np.add.at(nrm,F[:,k],fn)
nrm/=np.linalg.norm(nrm,axis=1)[:,None]
EV,EH=-.193,.026;DOB=P3(0,-.100,.034);OLHO=P3(0,EV,EH)   # centro do globo; dobradica dos cantos da boca
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,0,.20),(0,0,.28)),('Base','Hips',(0,0,.07),(0,0,.0)),('Head','Hips',(0,.02,.27),(0,-.04,.55)),
   ('Front','Hips',(0,-.36,.19),(0,-.50,.19)),('Back','Hips',(0,.40,.24),(0,.54,.24)),('Side.L','Hips',(.38,.02,.22),(.52,.02,.22)),('Side.R','Hips',(-.38,.02,.22),(-.52,.02,.22))]
RC=P3(0,-.095,.05)
for k,u in(('F',VD),('B',-VD),('L',A([1.,0,0])),('R',A([-1.,0,0]))):B+=[('Rim.'+k,'Head',tuple(RC+u*.30),tuple(RC+u*.38))]
B+=[('Face','Head',tuple(P3(0,-.10,0)),tuple(P3(0,-.10,.10))),('Teeth','Face',tuple(DOB),tuple(DOB+VD*.12)),('Jaw','Face',tuple(DOB),tuple(DOB+VD*.20-N*.02)),
    ('Eye','Face',tuple(OLHO),tuple(OLHO+N*.14)),('Iris','Eye',tuple(OLHO),tuple(OLHO+N*.13+VD*.03)),('Globo','Eye',tuple(OLHO),tuple(OLHO+N*.10)),('Lid.T','Eye',tuple(OLHO),tuple(OLHO-VD*.12+N*.08)),('Lid.B','Eye',tuple(OLHO),tuple(OLHO+VD*.13+N*.06))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
# ---- casca: quanto da base (0) ate o pescoco (1); no meio, quatro ossos que so transladam para o barro inchar
s=np.clip(z/np.maximum(z-Hh,1e-6),0,1);s[Hh>=0]=1
fundo=(nrm[:,2]<.15)&(np.hypot(x,y-.01)<.44)&(z<(h0-N[1]*y)/N[2]-.05)&(np.hypot(x,y)<.45)&((nrm[:,0]*x+nrm[:,1]*y)<.12)
wt=st((s-.38)/.52);wb=1-st((s-.12)/.34);wm=np.clip(1-wt-wb,0,1);W[:,ix['Head']],W[:,ix['Base']]=wt,wb;az=np.arctan2(x,-y)
for k,c in(('Front',0),('Side.L',np.pi/2),('Back',np.pi),('Side.R',-np.pi/2)):W[:,ix[k]]=.85*wm*np.maximum(np.cos(az-c),0)**2
W[:,ix['Hips']]=.15*wm;W[fundo]=0;fu=.62*st(z/.20)[fundo];W[fundo,ix['Base']]=1-fu;W[fundo,ix['Head']]=fu   # o fundo oco acompanha a casca quando o pote achata
# ---- boca do pote: aro que ovaliza
aro=(L==0)&(r>.262)&(Hh>-.03);k=.85*st((Hh+.03)/.06)*st((r-.262)/.014)*(L==0)*(Hh>-.03);t=np.arctan2(U,V+.095);W*=(1-k)[:,None]
for q,c in(('F',0),('L',np.pi/2),('B',np.pi),('R',-np.pi/2)):W[:,ix['Rim.'+q]]+=k*np.maximum(np.cos(t-c),0)**2
# ---- fundo preto da bandeja: atras sobe com o rosto, na frente segue o queixo
dentro=(L==0)&(r<.279)&(Hh>-.006)&(Hh<.17);wf=1-st((r-.195)/.080);j=st((V+.040)/.085);m=dentro
B0=W[m].copy();W[m]=B0*(1-wf[m])[:,None];W[m,ix['Face']]+=(wf*(1-j))[m];W[m,ix['Jaw']]+=(wf*j)[m]
# ---- olho: globo, iris e palpebras
olho=dentro&(np.hypot(U/.232,(V+.175)/np.where(V<-.175,.172,.150))<1)&(Hh>.004);ce=st((Hh-.004)/.020)*olho;W*=(1-ce)[:,None];W[:,ix['Eye']]+=ce
th=np.degrees(np.arctan2(V-EV,Hh-EH));lado=1-st((abs(U)-.095)/.085);pd=st((Hh-.006)/.026)
kb=st((th-37)/22)*lado*pd*olho;kt=st((-th-17)/22)*lado*pd*olho
dv=np.c_[U*.8,V-EV,Hh-EH];dv/=np.linalg.norm(dv,axis=1)[:,None];ax=A([0,np.sin(np.radians(12.5)),np.cos(np.radians(12.5))]);an=np.degrees(np.arccos(np.clip(dv@ax,-1,1)));ki=(1-st((an-23)/20))*olho
rosa=olho&(col[:,0]>.70)&(col[:,1]>.40)&(col[:,2]>.33)&(th>-42)&(th<58);W[rosa,ix['Globo']]=W[rosa,ix['Eye']];W[rosa,ix['Eye']]=0
for q,k in(('Lid.B',kb),('Lid.T',kt),('Iris',ki)):W*=(1-k)[:,None];W[:,ix[q]]+=k
# ---- dentes: cada fileira e dura
for q,c in((1,'Teeth'),(2,'Jaw')):W[L==q]=0;W[L==q,ix[c]]=1
dura=(L>0)|(ki>.98);casca=(L==0)&~dentro
W=suaviza(E,W,np.where(casca,5,np.where(olho,1,3)),dura);W=quatro(W);dm=W.argmax(1);np.savez('jarro/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)});print('cabecas',{q[0]:np.round(q[2],3).tolist() for q in B})
if 'ver' in sys.argv:
    PAL=np.random.default_rng(5).random((60,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=W@(PAL[:len(BN)]**1.6);ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;q=m.node_tree.nodes.new('ShaderNodeAttribute');q.attribute_name='lab';m.node_tree.links.new(q.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='jarro/ver.blend')
else:monta(o,B,W,BN,'Morphing_Jar','jarro/rig.blend')
