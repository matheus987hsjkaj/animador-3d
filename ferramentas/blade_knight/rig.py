import bpy,sys,numpy as np
from mathutils import Vector
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,dijkstra
S=sys.argv[1];d=np.load(S+'/w/d.npz',allow_pickle=True);co,col,E,W0,names=d['co'],d['col'],d['E'],d['W'],[str(x) for x in d['names']]
n=len(co);x,y,z=co.T;ax=abs(x);r,g,b=col.T;mx=col.max(1);mn=col.min(1);sat=(mx-mn)/np.maximum(mx,1e-4)
blue=(b>r*1.15)&(b>g*1.02);dark=(~blue)&(mx<.4)&(sat<.45);red=(r>g*1.6)&(r>.15)
L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1)
def comp(m):
    e=E[m[E[:,0]]&m[E[:,1]]];_,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);return l
_all=comp(np.ones(n,bool));sh=_all==_all[np.argmax(x)]
BL=comp(blue&~sh)
helm=(BL==BL[np.argmax(np.where(blue,z,-1))])|((z>.835)&(ax<.12))
def big(m):  # componente azul mais comum dentro da mascara
    v,c=np.unique(BL[m],return_counts=True);return BL==v[c.argmax()]
foreL=big(blue&~sh&(x>.17)&(z>.5)&(z<.6))&blue;foreR=big(blue&(x<-.17)&(z>.5)&(z<.6))&blue
body=~sh&~helm&~foreL&~foreR
# lamina/mao direita
bl=(x<-.2)&(z<.95)&~foreR&((x<-.27)|(z<.5)|red|((z>.5)&(y<-.02)&(x<-.235)))&(z<.62+(-x-.25)*3)&~((z>.62)&(x>-.27))
bl&=~((z>.63)&blue)
bl|=(red&(x<-.15)&(z>.36)&(z<.64))|((~blue)&(x<-.2)&(z>.40)&(z<.53))
bl&=(z>.36)&~foreR
handR=bl&~red&~blue&(z<.525)&(x>-.285);sword=bl&~handR
handL=~sh&~foreL&(x>.19)&(z<.53)&(y<.03)&(ax>.19)&~(blue&(z<.44)&(y>-.0))
handL=~sh&~foreL&(~blue)&(x>.19)&(z>.40)&(z<.535)
# sementes geodesicas
rest=~sh&~helm&~foreL&~foreR&~bl&~handL
seeds={'pernaL':rest&(x>0)&(((z<.24)&(y<.1))|(dark&(z>.34)&(z<.46)&(y<.09))|((z<.33)&(x>.07)&(y<.09))),'pernaR':rest&(x<0)&(((z<.24)&(y<.1))|(dark&(z>.34)&(z<.46)&(y<.09))|((z<.33)&(x<-.07)&(y<.09))),
 'sB':rest&(ax<.09)&(((y>.105)&(z<.5))|((y>.09)&(z<.42))),'sF':rest&blue&(ax<.045)&(y<-.035)&(z<.53)&(z>.36),
 'sL':rest&blue&(x>.115)&(z>.405)&(z<.52),'sR':rest&blue&(x<-.115)&(z>.405)&(z<.52),
 'tronco':rest&(z>.555)&(ax<.1),
 'bracoL':rest&dark&(x>.13)&(z>.6)&(z<.70),'bracoR':rest&dark&(x<-.13)&(z>.6)&(z<.70),
 'padL':rest&blue&(x>.165)&(z>.66),'padR':rest&blue&(x<-.165)&(z>.66)}
pen=np.where(dark[E[:,0]]!=dark[E[:,1]],4.,1.)
ok=rest[E[:,0]]&rest[E[:,1]];G=coo_matrix(((L*pen)[ok],(E[ok,0],E[ok,1])),(n,n)).tocsr()
D=np.stack([dijkstra(G,False,np.where(m)[0],min_only=True) for m in seeds.values()]);lab=D.argmin(0);K=list(seeds)
from scipy.spatial import cKDTree
bad=rest&np.isinf(D.min(0));good=rest&~bad
_,nn=cKDTree(co[good]).query(co[bad]);lab[bad]=lab[good][nn];LB={k:rest&(lab==i) for i,k in enumerate(K)}
for k in K:print(k,seeds[k].sum(),LB[k].sum())
print({k:v.sum() for k,v in dict(sh=sh,helm=helm,foreL=foreL,foreR=foreR,handR=handR,sword=sword,handL=handL).items()},'inalcancaveis',(rest&np.isinf(D.min(0))).sum())
B=[]  # nome,pai,head,tail
def add(*a):B.append(a)
v=Vector
add('Root',None,(0,0,0),(0,-.12,0));add('Hips','Root',(0,.036,.507),(0,.036,.585));add('Spine','Hips',(0,.036,.599),(0,.036,.672));add('Chest','Spine',(0,.036,.672),(0,.042,.77))
add('Neck','Chest',(0,.047,.775),(0,.022,.829));add('Head','Neck',(0,.022,.829),(0,.015,.93))
for s,q in(('L',1),('R',-1)):
    add('Shoulder.'+s,'Chest',(.03*q,.05,.732),(.143*q,.05,.734));add('Pad.'+s,'Shoulder.'+s,(.143*q,.05,.734),(.23*q,.05,.745))
    add('UpperArm.'+s,'Shoulder.'+s,(.143*q,.05,.734),(.185*q,.056,.596));add('Forearm.'+s,'UpperArm.'+s,(.185*q,.056,.596),(.223*q,-.009,.504));add('Hand.'+s,'Forearm.'+s,(.223*q,-.009,.504),(.243*q,-.032,.470))
    add('Thigh.'+s,'Hips',(.078*q,.039,.49),(.114*q,.009,.294));add('Shin.'+s,'Thigh.'+s,(.114*q,.009,.294),(.155*q,.038,.068));add('Foot.'+s,'Shin.'+s,(.155*q,.038,.068),(.173*q,-.018,.031));add('Toes.'+s,'Foot.'+s,(.173*q,-.018,.031),(.222*q,-.06,.01))
    add('Skirt.'+s,'Hips',(.09*q,.03,.555),(.15*q,.03,.40))
add('Shield','Hand.L',(.244,-.05,.50),(.253,-.05,.61));add('Sword','Hand.R',(-.243,-.032,.470),(-.268,-.05,.535))
add('SkirtF','Hips',(0,-.03,.55),(0,-.055,.38));add('SkirtB1','Hips',(0,.095,.54),(0,.125,.42));add('SkirtB2','SkirtB1',(0,.125,.42),(0,.16,.265))
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)));rigid=np.zeros(n,bool)
ss=lambda t,a,c:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(c-a),0,1))
def put(m,bone,w=1.):W[m,ix[bone]]+=(w[m] if isinstance(w,np.ndarray) else w)
one=np.ones(n)
def old(k):return W0[:,names.index(k)]
def split(m,chain):
    M=np.stack([sum(old(o) for o in ol) for _,ol in chain],1);M/=np.maximum(M.sum(1),1e-6)[:,None];bad=M.sum(1)<.5;M[bad,0]=1
    for i,(bn,_) in enumerate(chain):put(m,bn,M[:,i])
put(sh,'Shield');put(helm,'Head');put(sword,'Sword');put(handR,'Hand.R');put(handL,'Hand.L');put(foreL,'Forearm.L');put(foreR,'Forearm.R')
rigid|=sh|helm|sword|handL|handR
def torso(m,w=one):
    a=ss(z,.60,.635);c=ss(z,.665,.715);put(m,'Hips',w*(1-a));put(m,'Spine',w*a*(1-c));put(m,'Chest',w*a*c)
t=LB['tronco'];neck=t&dark&(ax<.085)&(z>.745);nw=ss(z,.765,.835);put(neck,'Chest',1-nw);put(neck,'Neck',nw*(1-ss(z,.80,.84)));put(neck,'Head',nw*ss(z,.80,.84))
tt=t&~neck
for s,q in(('L','Left'),('R','Right')):
    p=LB['pad'+s];side=(x>0)==(s=='L');pw=ss(ax,.085,.135)*ss(z,.60,.66)
    m=tt&side;put(m,'Pad.'+s,pw);torso(m,one-pw);put(p,'Pad.'+s,np.maximum(pw,ss(ax,.10,.14)));torso(p,one-np.maximum(pw,ss(ax,.10,.14)))
    a=LB['braco'+s];e=ss(z,.565,.625);put(a,'UpperArm.'+s,e);put(a,'Forearm.'+s,1-e)
    m=LB['perna'+s];h=ss(z,.45,.53);keep=W.copy();split(m,[('Thigh.'+s,[q+'UpperLeg']),('Shin.'+s,[q+'LowerLeg']),('Foot.'+s,[q+'Foot']),('Toes.'+s,[q+'Toes'])]);W[m]*=(1-h[m])[:,None];put(m,'Hips',h)
    m=LB['s'+s];k=1-ss(z,.51,.56);put(m,'Skirt.'+s,k);put(m,'Hips',1-k)
m=LB['sF'];k=1-ss(z,.51,.55);put(m,'SkirtF',k);put(m,'Hips',1-k)
m=LB['sB'];k=1-ss(z,.50,.545);q2=1-ss(z,.36,.45);put(m,'SkirtB1',k*(1-q2));put(m,'SkirtB2',k*q2);put(m,'Hips',1-k)
print('sem peso',(W.sum(1)<.5).sum());W[W.sum(1)<.01,ix['Hips']]=1;W/=W.sum(1)[:,None]
# ilhas pequenas de rotulo -> vizinho
for _ in range(4):
    dm=W.argmax(1);e=E[dm[E[:,0]]==dm[E[:,1]]];_k,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);sz=np.bincount(l)
    cr=E[l[E[:,0]]!=l[E[:,1]]];cr=np.r_[cr,cr[:,::-1]];cnt=0
    for c in np.where(sz<25)[0]:
        q=cr[l[cr[:,0]]==c]
        if not len(q):continue
        # vizinho com ilha maior
        bst=max(q[:,1],key=lambda v:sz[l[v]])
        if sz[l[bst]]>sz[c]:
            m=l==c;W[m]=W[bst];rigid[m]=rigid[bst];cnt+=1
    print('ilhas corrigidas',cnt)
dm0=W.argmax(1)
# suavizacao fora das pecas rigidas
A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(3):
    N=.5*W+.5*(A@W);N[rigid]=W[rigid];W=N
i4=np.argsort(-W,1)[:,4:];np.put_along_axis(W,i4,0,1);W[W<.01]=0;W/=W.sum(1)[:,None]
bpy.ops.wm.open_mainfile(filepath=S+'/w/a.blend')
o=[k for k in bpy.data.objects if k.type=='MESH'][0]
import bmesh
fam=lambda b:'arm' if b.startswith(('Forearm','Hand','Sword','Shield')) else 'leg' if b.startswith(('Skirt','Hips','Thigh','Shin')) else 'x'
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
kill=[f for f in bm.faces if {'arm','leg'}<={fam(BN[dm0[v.index]]) for v in f.verts}]
print('faces ponte removidas',len(kill));bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY');bm.to_mesh(o.data);bm.free()
o.parent=None;o.modifiers.clear();o.vertex_groups.clear()
for k in list(bpy.data.objects):
    if k is not o:bpy.data.objects.remove(k)
for a in list(bpy.data.armatures):bpy.data.armatures.remove(a)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
ar=bpy.data.armatures.new('BladeKnight_Rig');rg=bpy.data.objects.new('BladeKnight_Rig',ar);bpy.context.scene.collection.objects.link(rg)
bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for nme,p,h,tl in B:
    e=ar.edit_bones.new(nme);e.head=h;e.tail=tl
    if p:e.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for j,nme in enumerate(BN):
    vg=o.vertex_groups.new(name=nme)
    for i in np.where(W[:,j]>0)[0]:vg.add([int(i)],float(W[i,j]),'REPLACE')
print('validate',o.data.validate(verbose=False));o.name=o.data.name='BladeKnight';o.parent=rg;o.modifiers.new('Armature','ARMATURE').object=rg
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024)
    im.pack()
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/rig.blend')
bpy.ops.export_scene.gltf(filepath=S+'/v/m/r.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=88)
# metrica: arestas que ligam pecas distantes
dm=W.argmax(1);from collections import Counter
q=Counter(tuple(sorted((BN[dm[a]],BN[dm[b]]))) for a,b in E if dm[a]!=dm[b]);par={b[0]:b[1] for b in B}
print('ligacoes estranhas',{k:v for k,v in q.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0]})
