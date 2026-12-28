# Mystic Tomato: esqueleto novo (o .fbx veio sem ossos e o bicho nao tem pernas). python rig_tomate.py [ver]
import sys;sys.path.insert(0,'/root/w');_a=sys.argv;sys.argv=['x','so_ver']
import prep_tomate as pt
sys.argv=_a
from riglib import *
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='tomate/a.blend');o=bpy.data.objects['Mystic_Tomato']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# rotulos da malha cheia passam para a reduzida pelo vertice mais perto
novo=np.load('tomate/novo.npy')*pt.ESC;L0=np.full(len(novo),'pele',dtype='<U8')
for k in('folha','cabo','boca'):L0[pt.l==pt.K.index(k)]=k
L0[pt.ling]='lingua';L0[pt.baixo]='baixo';L0[pt.cima]='cima';lab=L0[cKDTree(novo).query(co)[1]]
NB=[[] for _ in range(n)]
for a_,b_ in E:NB[a_].append(b_);NB[b_].append(a_)
for _ in range(6):   # vertice da tampa do corte que caiu no rotulo do vizinho
    for v in np.where((lab=='cima')|(lab=='lingua'))[0]:
        q=lab[NB[v]];c,g=(q=='cima').sum(),(q=='lingua').sum()
        if lab[v]=='cima' and g>c:lab[v]='lingua'
        elif lab[v]=='lingua' and c>g:lab[v]='cima'
e_=E[((lab[E[:,0]]=='cima')&(lab[E[:,1]]=='lingua'))|((lab[E[:,1]]=='cima')&(lab[E[:,0]]=='lingua'))];print('ligacoes dente x lingua que sobraram',len(e_))
eh=lambda k:lab==k;print({k:int(eh(k).sum()) for k in np.unique(lab)})
ZC=.470;CE=A([0,.05,.385])                      # altura do canto da boca, centro do corpo
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',tuple(CE),(0,.05,.50)),('Base','Hips',(0,.05,.16),(0,.05,.03)),('Head','Hips',(0,.17,.43),(0,.10,.66)),('Jaw','Hips',(0,.14,.40),(0,-.26,.15)),
   ('Side.L','Hips',(.20,.06,.38),(.42,.06,.38)),('Side.R','Hips',(-.20,.06,.38),(-.42,.06,.38)),('Back','Hips',(0,.28,.38),(0,.50,.38))]
cb=co[eh('cabo')];zs=np.linspace(cb[:,2].min(),cb[:,2].max(),7);cen=[cb[abs(cb[:,2]-q)<.02].mean(0) for q in zs];cen[-1]=cb[cb[:,2]>cb[:,2].max()-.02].mean(0)
SP=[cen[0],cen[2],cen[4],cen[6]];print('cabo',np.round(SP,3).tolist())
for i in range(3):B+=[(f'Stem{i+1}','Head' if i==0 else f'Stem{i}',tuple(SP[i]),tuple(SP[i+1]))]
TP=[(-.045,-.215,.292),(-.052,-.315,.306),(-.066,-.378,.262),(-.072,-.402,.195),(-.068,-.398,.112)]
B+=[('Tongue0','Jaw',(-.045,-.150,.285),tuple(TP[0]))]   # so desloca a lingua inteira, para os dentes nao atravessarem
for i in range(4):B+=[(f'Tongue{i+1}','Tongue0' if i==0 else f'Tongue{i}',tuple(TP[i]),tuple(TP[i+1]))]
SO={'L':A([.205,-.285,.660]),'R':A([-.215,-.270,.680])};BO={'L':A([.235,-.290,.560]),'R':A([-.235,-.285,.580])}
for s in'LR':B+=[('Brow.'+s,'Head',tuple(SO[s]),tuple(SO[s]+[0,-.05,0])),('Cheek.'+s,'Head',tuple(BO[s]),tuple(BO[s]+[0,-.05,0]))]
# pontas das folhas: afastadas do cabo
fo=eh('folha');c0=SP[0];rf=np.hypot(x-c0[0],y-c0[1]);af=np.degrees(np.arctan2(y-c0[1],x-c0[0]))
h,bi=np.histogram(af[fo],72,(-180,180));rm=np.array([rf[fo&(af>=bi[i])&(af<bi[i+1])].max(initial=0) for i in range(72)]);rs=np.convolve(np.r_[rm[-2:],rm,rm[:2]],[.1,.2,.4,.2,.1],'valid')
PT=[i for i in range(72) if rs[i]==max(rs[(i+k)%72] for k in range(-4,5)) and rs[i]>.15];print('folhas em',[(round(bi[i]+2.5),round(rm[i],3)) for i in PT])
LF=[]
for j,i in enumerate(PT):
    q=fo&(abs((af-bi[i]-2.5+180)%360-180)<16)&(rf>rm[i]-.035);tp=co[q].mean(0);u=(tp-c0)*[1,1,0];hd=c0+u*.45;hd[2]=co[fo&(abs((af-bi[i]-2.5+180)%360-180)<20)&(abs(rf-rm[i]*.45)<.03),2].mean();LF.append((hd,tp,bi[i]+2.5,rm[i]));B+=[(f'Leaf{j+1}','Head',tuple(hd),tuple(tp))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};par={q[0]:q[1] for q in B}
W=np.zeros((n,len(BN)))
# ---- corpo: cabeca em cima, base embaixo, meio no quadril; na frente a boca divide cabeca e queixo
az=np.degrees(np.arctan2(x,-(y-CE[1])));fz=1-st((abs(az)-48)/36)
wh=st((z-.40)/.24);wb=st((.34-z)/.26);wm=np.clip(1-wh-wb,0,1)
t=st((ZC+.012-z)/.20);phi=np.degrees(np.arctan2(CE[2]-z,np.maximum(CE[1]-y,1e-4)));ch=1-.85*st((phi-52)/34)   # queixo some para baixo
gH=(1-fz)*wh+fz*(1-t);gJ=fz*t*ch;gB=(1-fz)*wb+fz*t*(1-ch);gM=(1-fz)*wm
W[:,ix['Head']],W[:,ix['Jaw']],W[:,ix['Base']],W[:,ix['Hips']]=gH,gJ,gB,gM
# boca por dentro: teto com a cabeca, chao com o queixo, fundo com o quadril
m=eh('boca')|eh('lingua');q=st((y+.17)/.16);W[m]=0;W[m,ix['Head']]=((1-t)*(1-q))[m];W[m,ix['Jaw']]=(t*(1-q))[m];W[m,ix['Hips']]=q[m]
m=eh('cima');W[m]=0;W[m,ix['Head']]=1
m=eh('baixo');lb=comps(E,m)
for k in np.unique(lb[m]):
    d=m&(lb==k)
    if d.sum()<6:continue
    zb=co[d,2];sub=d
    if np.ptp(co[d,0])>.09:   # fileira da direita: tres dentes colados na base
        W[d]=0;tt=st((ZC+.012-np.interp(co[d,0],[co[d,0].min(),co[d,0].max()],[.215,.265]))/.20);W[d,ix['Jaw']]=tt;W[d,ix['Head']]=1-tt
    else:tt=t[d&(z<np.quantile(zb,.3))].mean();W[d]=0;W[d,ix['Jaw']]=tt;W[d,ix['Head']]=1-tt
# bojo: lados e costas so transladam, para o corpo inchar quando achata
dz=np.exp(-((z-.36)/.23)**2);pele=eh('pele');bs=.62*dz*pele
for s,a0 in(('L',90),('R',-90)):
    k=bs*np.exp(-((az-a0)/50)**2);W*=(1-k)[:,None];W[:,ix['Side.'+s]]+=k
k=bs*np.exp(-(((az+360)%360-180)/50)**2);W*=(1-k)[:,None];W[:,ix['Back']]+=k
rig=eh('cima')|eh('baixo')
W=suaviza(E,W,np.where(pele,6,3),rig)
# ---- cadeias: cabo, lingua, folhas, sobrancelhas
def cadeia(m,P,ks,pai,w,ent=.03):
    P=A(P);C=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];best=np.full(m.sum(),9.);s=np.zeros(m.sum())
    for i in range(len(P)-1):
        d,tt=seg(co[m],P[i],P[i+1]);h=d<best;best[h]=d[h];s[h]=C[i]+tt[h]*(C[i+1]-C[i])
    e=[st((s-C[i]+w/2)/w) if i else st((s+.006)/ent) for i in range(len(ks))];e.append(np.zeros_like(s));bs_=W[m].copy();W[m]=bs_*(1-e[0])[:,None]
    for i,k in enumerate(ks):W[m,ix[k]]+=e[i]-e[i+1]
    return s
cadeia(eh('cabo'),SP,['Stem1','Stem2','Stem3'],'Head',.07)
s=cadeia(eh('lingua'),TP,['Tongue1','Tongue2','Tongue3','Tongue4'],'Jaw',.08,.09)
for j,(hd,tp,a,rmx) in enumerate(LF):
    k=(fo&(abs((af-a+180)%360-180)<26))*st((rf-rmx*.50)/(rmx*.40));k=np.where(fo,k,0);W*=(1-k)[:,None];W[:,ix[f'Leaf{j+1}']]+=k
for s in'LR':
    for nm,P,sx,sz,g in(('Brow',SO,.085,.040,.95),('Cheek',BO,.080,.030,.80)):
        q=P[s];k=g*pele*np.exp(-((x-q[0])/sx)**2-((z-q[2])/sz)**2)*(y<-.12);k[k<.03]=0;W*=(1-k)[:,None];W[:,ix[f'{nm}.{s}']]+=k
W=suaviza(E,W,np.where(eh('lingua')|eh('folha')|eh('cabo')|pele,2,1),rig);W=quatro(W);dm=W.argmax(1);np.savez('tomate/w.npz',W=W,BN=BN,lab=lab)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
if 'ver' in _a:
    PAL=np.random.default_rng(5).random((60,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=W@(PAL[:len(BN)]**1.6);ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='tomate/ver.blend')
else:monta(o,B,W,BN,'Mystic_Tomato','tomate/rig.blend')
