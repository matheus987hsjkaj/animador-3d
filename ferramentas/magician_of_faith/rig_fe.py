# Magician of Faith: esqueleto novo (o .fbx veio sem ossos). uso: python rig_fe.py corta ; python rig_fe.py [ver]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='fe/a.blend' if 'corta' in sys.argv else 'fe/b.blend');o=bpy.data.objects['Magician_of_Faith']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T;CX=-.026
nrm=np.zeros(n*3);o.data.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml;dc=np.linalg.norm(col[E[:,0]]-col[E[:,1]],axis=1)
pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)+25*np.clip(dc-.10,0,.5)   # rugas e trocas de cor seguram o rotulo
azul=(b>r*1.35)&(b>g*1.3)&(b>.25);verm=(r>g*1.9)&(r>b*1.45);cab=(r>g*1.6)&(b>g*1.25)&~azul&(z>.6);ouro=(r>.45)&(g>r*.7)&(b<r*.72);pele=(r>.6)&(g>r*.68)&(b>r*.6);cinza=(abs(r-g)<.09)&(abs(r-b)<.12)&(z<.085)
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x, cajado na esquerda)
SHR,ELR,WRR,HTR=A([-.114,-.036,.712]),A([-.130,-.050,.606]),A([-.145,-.056,.498]),A([-.145,-.056,.412])
SHL,ELL,WRL,HTL=A([.066,-.028,.710]),A([.110,-.018,.602]),A([.156,-.092,.574]),A([.190,-.130,.578])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(CX,-.035,.500),(CX,-.038,.575)),('Spine','Hips',(CX,-.038,.575),(CX,-.036,.645)),('Chest','Spine',(CX,-.036,.645),(CX,-.018,.755)),('Neck','Chest',(CX,-.014,.765),(CX,-.022,.812)),('Head','Neck',(CX,-.022,.812),(CX,-.025,.95)),
   ('Pony1','Head',(-.030,.026,.930),(-.066,.052,.880)),('Pony2','Pony1',(-.066,.052,.880),(-.088,.064,.822)),('Pony3','Pony2',(-.088,.064,.822),(-.110,.072,.768)),('Pony4','Pony3',(-.110,.072,.768),(-.127,.080,.720)),
   ('Lock.L','Head',(.030,-.084,.845),(.007,-.083,.760)),('Lock.R','Head',(-.076,-.086,.845),(-.052,-.083,.765))]
for s,q,SH,EL,WR,HT in(('L',1,SHL,ELL,WRL,HTL),('R',-1,SHR,ELR,WRR,HTR)):
    ak=A([.049,.004,.075]) if s=='L' else A([-.103,.004,.075])
    B+=[('Shoulder.'+s,'Chest',(CX+.030*q,-.026,.722),tuple(SH)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL)),('Forearm.'+s,'UpperArm.'+s,tuple(EL),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',(CX+.042*q,-.025,.480),(CX+.060*q,-.030,.275)),('Shin.'+s,'Thigh.'+s,(CX+.060*q,-.030,.275),tuple(ak)),('Foot.'+s,'Shin.'+s,tuple(ak),tuple(ak*[1,1,0]+[.045*q,-.075,.010]))]
B+=[('Staff','Hand.L',(.184,-.131,.578),(.195,-.149,.778))]
# saia: 8 cadeias de 2 ossos em volta do corpo; o centro muda com a altura porque a barra voa para tras e para a direita dele
sk=(azul|verm|ouro)&(z<.50)&~((x<-.105)&(z>.40))&(x<.16)
hz=np.arange(.05,.50,.03);cen=[];
for h in hz:
    q=sk&(abs(z-h)<.022);cen.append(((np.percentile(x[q],2)+np.percentile(x[q],98))/2,(np.percentile(y[q],2)+np.percentile(y[q],98))/2,(np.percentile(x[q],98)-np.percentile(x[q],2))/2,(np.percentile(y[q],98)-np.percentile(y[q],2))/2))
cen=A(cen);ct=lambda h:A([np.interp(h,hz,cen[:,i]) for i in range(4)]).T
NC=8;Zs=(.485,.275,.055)
for i in range(NC):
    a=2*np.pi*i/NC;p=[]
    for h in Zs:c=ct(h);p.append((c[0]+c[2]*np.sin(a)*.93,c[1]-c[3]*np.cos(a)*.93,h))
    B+=[(f'Skirt{i}a','Hips',p[0],p[1]),(f'Skirt{i}b',f'Skirt{i}a',p[1],p[2])]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};par={q[0]:q[1] for q in B}
# ---- pecas por cor e posicao
eixo=lambda h:np.stack([np.interp(h,[0,.578,.8],[.1575,.183,.196]),np.interp(h,[0,.578,.8],[-.084,-.133,-.150])],1)
dS=np.linalg.norm(co[:,:2]-eixo(z),axis=1);sd={}
sd['cajado']=((dS<.017)&~pele&~azul&~verm&((z<.545)|(z>.612)))|((x>.166)&(z>.80))
sd['maoL']=pele&(x>.133)&(z<.61);sd['maoR']=pele&(x<-.115)&(z<.485)&(z>.40)
sd['bracoL']=verm&(x>.075)&(z>.52)&(z<.72);sd['bracoR']=verm&(x<-.108)&(z>.50)&(z<.69)
sd['mangaL']=azul&(x>CX+.105)&(z>.60)&(z<.73);sd['mangaR']=azul&(x<CX-.105)&(z>.60)&(z<.73)
sd['tronco']=((azul|verm)&(abs(x-CX)<.066)&(z>.565)&(z<.745))|(ouro&(z>.53)&(z<.58)&(x<.09)&(x>-.13))
sd['gola']=azul&(abs(x-CX)<.05)&(z>.765)&(z<.80)
mecha=(b/np.maximum(r,.01)>.6)&(b<r*.80)&(g<r*.55)&(y<-.066)&(z>.745)&(z<.84);sd['cabeca']=(pele&(z>.815))|(cab&(z>.86)&(y<.015))|mecha;sd['rabo']=cab&(y>.045)&(z>.66)
sd['saia']=(azul|verm)&(z<.52)&~((x<-.112)&(z>.385))&(x<.155)&(dS>.02)
for s,q in(('L',1),('R',-1)):sd['pe'+s]=cinza&((x-CX)*q>.01)
for k,v in sd.items():
    if v.sum()<15:print('POUCA SEMENTE',k,v.sum())
ov=sum(v.astype(int) for v in sd.values());print('repetidas',int((ov>1).sum()))
for k in sd:sd[k]=sd[k]&(ov<2)
K,lb,_=rotula(co,E,sd,pen);kx={k:i for i,k in enumerate(K)};W1=np.zeros((n,len(K)));W1[np.arange(n),lb]=1;W1=limpa(E,W1,mn=20);is_=lambda k:W1[:,kx[k]]>.5
print({k:int(is_(k).sum()) for k in K})
if 'corta' in sys.argv:   # solta o que o Tripo colou: braco e mao direitos na saia e no tronco, mechas na gola
    lab=W1.argmax(1);em=lambda *k:np.isin(lab,[kx[q] for q in k]);me0=len(o.data.vertices)
    MK={'bracoR':(em('bracoR','maoR'),em('saia','tronco')),'bracoL':(em('bracoL'),em('tronco')),'mecha':(em('cabeca')&cab&(y<-.055)&(z<.845),em('gola','tronco'))}
    for k,(p,q) in MK.items():
        for nm_,mk in((k+'_a',p),(k+'_b',q)):
            at=o.data.attributes.new(nm_,'BOOLEAN','POINT');at.data.foreach_set('value',mk)
    for k in MK:
        nv=len(o.data.vertices);ab=[]
        for t_ in'ab':v=np.zeros(nv,bool);o.data.attributes[f'{k}_{t_}'].data.foreach_get('value',v);ab.append(v)
        print(k,end=' ');corta(o,*ab,liso=2)
    for k in MK:
        for t_ in'ab':o.data.attributes.remove(o.data.attributes[f'{k}_{t_}'])
    print('vertices',me0,'->',len(o.data.vertices),'tris',sum(len(p.vertices)-2 for p in o.data.polygons));bpy.ops.wm.save_as_mainfile(filepath='fe/b.blend');sys.exit()
st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));W=np.zeros((n,len(BN)))
def rep(m,ks,p):
    for k,v in zip(ks,p):W[m,ix[k]]+=v
def arco(m,pts):
    P=A(pts);L=np.linalg.norm(np.diff(P,axis=0),axis=1);C=np.r_[0,np.cumsum(L)];best=np.full(m.sum(),9.);s=np.zeros(m.sum())
    for i in range(len(L)):
        d,t=seg(co[m],P[i],P[i+1]);h=d<best;best[h]=d[h];s[h]=C[i]+t[h]*L[i]
    return s
rep(is_('cajado'),['Staff'],[1.]);
for s,SH,EL,WR,q in(('L',SHL,ELL,WRL,1),('R',SHR,ELR,WRR,-1)):
    rep(is_('mao'+s),['Hand.'+s],[1.])
    m=is_('braco'+s);a=arco(m,[SH,EL,WR]);l1=np.linalg.norm(EL-SH);k=st((a-l1+.026)/.052);u=1-st((a+.004)/.035);rep(m,['Shoulder.'+s,'UpperArm.'+s,'Forearm.'+s],[u*.6,(1-k)*(1-u*.6),k*(1-u*.6)])
    m=is_('manga'+s);cx=(x[m]-CX)*q;k=st((cx-.052)/.050)*(.55+.45*st((.745-z[m])/.05));rep(m,['Chest','Shoulder.'+s,'UpperArm.'+s],[(1-k)*.55,(1-k)*.45,k])
    rep(is_('pe'+s),['Foot.'+s],[1.])
def tronco(m):
    h=z[m];a=st((h-.535)/.055);b_=st((h-.615)/.05);c=st((h-.752)/.03)*st((.060-abs(x[m]-CX))/.02)*.75;cx=x[m]-CX;s_=st((abs(cx)-.035)/.05)*st((h-.67)/.04)*.5
    base=a*b_*(1-c);rep(m,['Hips','Spine','Chest','Neck'],[1-a,a*(1-b_),base*(1-s_),a*b_*c]);rep(m,['Shoulder.L'],[base*s_*(cx>0)]);rep(m,['Shoulder.R'],[base*s_*(cx<=0)])
tronco(is_('tronco'));tronco(is_('gola'))
# cabeca: pescoco, mechas e rabo de cavalo
m=is_('cabeca');h=z[m];k=st((h-.795)/.025);xm,ym=x[m],y[m]
ch=cab[m]|mecha[m];mL=ch&(xm>-.01)&(ym<-.055);mR=ch&(xm<-.040)&(ym<-.055);kl=st((.835-h)/.05);rep(m,['Neck','Head','Lock.L','Lock.R'],[(1-k)*~(mL|mR),np.where(mL|mR,1-kl,k),kl*mL,kl*mR])
m=is_('rabo');PP=[A(q[2]) for q in B if q[0].startswith('Pony')]+[A(B[ix['Pony4']][3])];a=arco(m,PP);C=np.r_[0,np.cumsum([np.linalg.norm(PP[i+1]-PP[i]) for i in range(4)])]
t=[st((a-c+.022)/.044) for c in C[1:4]];k0=st((a+.0)/.03);rep(m,['Head','Pony1','Pony2','Pony3','Pony4'],[1-k0,k0*(1-t[0]),k0*t[0]*(1-t[1]),k0*t[0]*t[1]*(1-t[2]),k0*t[0]*t[1]*t[2]])
# saia
m=np.where(is_('saia'))[0];c=ct(z[m]);dx,dy=(x[m]-c[:,0])/c[:,2],-(y[m]-c[:,1])/c[:,3];ra=np.hypot(dx,dy);an=(np.arctan2(dx,dy)/(2*np.pi)*NC)%NC;i0=an.astype(int)%NC;fr_=st(an-np.floor(an));top=st((z[m]-.415)/.105);lo=st((.275+.055-z[m])/.11)
for i in range(NC):
    w=np.where(i0==i,1-fr_,0)+np.where((i0+1)%NC==i,fr_,0);k=st((ra-.15)/.35);w=w*k+(1-k)/NC   # tampa de baixo: miolo segue a media
    W[m,ix[f'Skirt{i}a']]+=w*(1-lo)*(1-top);W[m,ix[f'Skirt{i}b']]+=w*lo*(1-top)
W[m,ix['Hips']]+=top
rig=np.zeros(n,bool)
for k in('Head','Staff','Hand.L','Hand.R','Foot.L','Foot.R'):rig|=W[:,ix[k]]>.99
rig&=~(M@((W.argmax(1)!=ix['Head'])&(W.argmax(1)!=ix['Neck'])).astype(float)>0) | is_('cajado')|is_('maoL')
W/=W.sum(1)[:,None];it=np.full(n,3);it[is_('saia')]=5;it[is_('mangaL')|is_('mangaR')|is_('tronco')]=5
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.save('fe/lab.npy',lb);np.savez('fe/w.npz',W=W,BN=BN,K=K,L=W1.argmax(1))
from collections import Counter
L1=W1.argmax(1);c=Counter(tuple(sorted((K[L1[i]],K[L1[j]]))) for i,j in E if L1[i]!=L1[j]);print('ligacoes entre pecas',dict(c))
if 'ver' in sys.argv:
    PAL=np.random.default_rng(7).random((60,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=(PAL[L1] if 'pec' in sys.argv else W@(PAL[:len(BN)]**1.6));ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='fe/ver.blend')
else:monta(o,B,W,BN,'Magician_of_Faith','fe/rig.blend')
