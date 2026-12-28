# Tiger Axe: esqueleto e pesos do zero (o FBX veio sem ossos). uso: python rig_tigre.py [ver]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='tigre/a.blend' if 'solta' in sys.argv else 'tigre/a2.blend');o=bpy.data.objects['Tiger_Axe']
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T
nrm=np.zeros(n*3);o.data.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
viz=lambda m:(M@m.astype(float))/dg
el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml
_L=comps(E,~((x<-.2)&(y<-.06)&(z>.49)&(z<.615)));MACH=_L==_L[z.argmax()]
if MACH.sum()>3000:raise SystemExit('machado grudado no corpo')
CO_=lambda q:A([.128*q,.050,.768])
def separa_placas(o):
    """a ombreira veio fundida no peitoral pelo friso: abre no sulco e fecha os dois lados num cone escuro ate o meio do ombro, para o braco erguer sem rasgar"""
    from scipy.spatial import cKDTree
    c2=A([v.co for v in o.data.vertices]);t=cKDTree(co);dist,nn=t.query(c2);c_=W.argmax(1)[nn];lab=np.where(np.isin(c_,[ix['Pad.L'],ix['Pad.R']])&azul[nn],1,np.where((c_==ix['Chest'])&azul[nn],2,0))
    nav=np.where(is_('Pad.L')&(r<.2)&(z>.75))[0];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();uvl=bm.loops.layers.uv.active
    uvn=None
    for f in bm.faces:
        if all(v.index<len(nn) and nn[v.index] in set(nav[:400]) for v in f.verts):uvn=f.loops[0][uvl].uv.copy();break
    kill=[f for f in bm.faces if any(lab[v.index]==1 for v in f.verts) and any(lab[v.index]==2 for v in f.verts)];old={e for e in bm.edges if len(e.link_faces)==1};bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]:bm.edges.remove(e)
    bd=[e for e in bm.edges if len(e.link_faces)==1 and e not in old];nb={}
    for e in bd:
        p,q=e.verts;nb.setdefault(p,[]).append(q);nb.setdefault(q,[]).append(p)
    for _ in range(3):
        nw={v:v.co*.5+sum((q.co for q in g),v.co*0)/len(g)*.5 for v,g in nb.items()}
        for v,p in nw.items():v.co=p
    print('ombreiras: faces abertas',len(kill),'bordas',len(bd),'lado L',sum(e.verts[0].co.x>0 for e in bd),'cor',uvn);C={q:bm.verts.new(CO_(q)) for q in(1,-1)}
    for e in bd:
        l=e.link_loops[0];f=bm.faces.new((l.link_loop_next.vert,l.vert,C[1 if e.verts[0].co.x>0 else -1]));f.smooth=False
        for k in f.loops:k[uvl].uv=uvn
    for v in [v for v in bm.verts if not v.link_faces]:bm.verts.remove(v)
    bm.to_mesh(o.data);bm.free()
# ---- cores
azul=(b>r*1.17)&~MACH;aco_=MACH;verde=(g>r*.97)&(g>b*1.1)&~azul;tan=(b>g*.50)&(g<r*.80)&(r<.72)&~azul;pele=~azul&~aco_&~verde&~tan
cl=np.select([azul,aco_,verde,tan],[1,2,3,4],0)
pen=(1+45*np.where(azul[E[:,0]]&azul[E[:,1]],1,14/45)*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5))*np.where(cl[E[:,0]]!=cl[E[:,1]],5,1);cla=azul&(r>.40);pen=pen*np.where(azul[E[:,0]]&azul[E[:,1]]&(cla[E[:,0]]!=cla[E[:,1]]),8,1)
# ---- ossos (z para cima, frente = -y; esquerda do monstro = +x; o machado fica na mao direita)
q3=lambda p:A([-p[0],p[1],p[2]])
SHL,ELL,WRL,HTL=A([.158,.058,.735]),A([.222,.068,.592]),A([.253,.022,.478]),A([.262,.002,.415])
SHR,ELR,WRR,HTR=q3(SHL),A([-.222,.068,.594]),A([-.249,-.052,.553]),A([-.262,-.100,.553])
HL,KL,AL,BL,TL=A([.075,.030,.440]),A([.108,.024,.290]),A([.132,.058,.080]),A([.153,-.012,.016]),A([.170,-.070,.012])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(0,.038,.455),(0,.038,.515)),('Spine','Hips',(0,.038,.525),(0,.036,.595)),('Chest','Spine',(0,.036,.605),(0,.045,.755)),
   ('Neck','Chest',(0,.035,.770),(0,.012,.805)),('Head','Neck',(0,.010,.810),(0,-.02,.92)),('Jaw','Head',(0,-.034,.800),(0,-.085,.765))]
for s,q in(('L',1),('R',-1)):
    m=(lambda p:p) if q>0 else q3;SH,EL,WR,HT=(SHL,ELL,WRL,HTL) if q>0 else (SHR,ELR,WRR,HTR)
    B+=[('Shoulder.'+s,'Chest',(.060*q,.045,.745),tuple(SH)),('Pad.'+s,'Shoulder.'+s,tuple(SH),tuple(SH+[.03*q,0,.12])),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL)),('Forearm.'+s,'UpperArm.'+s,tuple(EL),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',tuple(m(HL)),tuple(m(KL))),('Shin.'+s,'Thigh.'+s,tuple(m(KL)),tuple(m(AL))),('Foot.'+s,'Shin.'+s,tuple(m(AL)),tuple(m(BL))),('Toes.'+s,'Foot.'+s,tuple(m(BL)),tuple(m(TL)))]
B+=[('Fingers.L','Hand.L',(.284,.006,.416),(.284,.000,.375)),('Thumb.L','Hand.L',(.232,-.018,.436),(.216,-.040,.395)),('Axe','Hand.R',(-.2565,-.1145,.553),(-.268,-.123,.70)),
    ('SkirtF1','Hips',(0,-.040,.495),(0,-.055,.440)),('SkirtF2','SkirtF1',(0,-.055,.440),(0,-.050,.385)),('SkirtB1','Hips',(0,.118,.495),(0,.135,.440)),('SkirtB2','SkirtB1',(0,.135,.440),(0,.145,.385))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B};par={b_[0]:b_[1] for b_ in B}
def f(k,rad,a=.2,bb=.8):d,t=seg(co,H[k],T[k]);return (d<rad)&(t>a)&(t<bb)
sd={};saia=tan&(z>.355)&(z<.535)&(abs(x)<.21)&(y>-.09)
sd['Hips']=saia&(z>.47)
sd['Spine']=pele&(z>.545)&(z<.60)&(abs(x)<.13)&(y>-.07)
pl=np.interp(z,[.66,.706,.745,.79,.87],[.175,.126,.095,.076,.070]);sulco=azul&(z<.745)&(abs(x)<.172)&(y>-.0405)&(y<.143);cava=sulco&(z<.735)&(((y>-.030)&(y<.132))|((z<.712)&(abs(x)<.135)));sd['Chest']=cava|azul&~cla&(abs(x)<pl-.006)&(z>.61)&(abs(x)<.13)|(cla&(abs(x)<.055))|(azul&(z<.665)&(abs(x)<.16))
sd['Neck']=pele&(abs(x)<.05)&(z>.79)&(z<.825)&(y>.055)
sd['Head']=(pele|tan)&(z>.86)&(y<.05)
sd['Jaw']=(z<.768)&(y<-.066)&(abs(x)<.035)&(g>b*1.2)&(r>.45)&~azul
for s,q in(('L',1),('R',-1)):
    cx=x*q
    sd['Pad.'+s]=azul&((cx>pl+.014)|(cla&(cx>pl-.006)&(cx>.074)))&(z>.69)&~sulco&((nrm[:,2]>-.2)|(z>.76))
    sd['UpperArm.'+s]=f('UpperArm.'+s,.08,.40,.80)&pele;sd['Forearm.'+s]=f('Forearm.'+s,.08,.30,.80)&verde
    sd['Thigh.'+s]=f('Thigh.'+s,.09,.45,.75)&pele;sd['Shin.'+s]=f('Shin.'+s,.09,.30,.80)&verde
    sd['Foot.'+s]=(z<.06)&(cx>.05)&(y>.02);sd['Toes.'+s]=(z<.05)&(cx>.05)&(y<-.045)
sd['Hand.L']=pele&(x>.2)&(z<.462)&(z>.428)
sd['Fingers.L']=(x>.24)&(z<.400)&(z>.3)&(y>-.06);sd['Thumb.L']=(x<.232)&(x>.18)&(z<.425)&(z>.34)&(y<-.015)
sd['Hand.R']=pele&(x<-.2)&(y<-.075)&(z>.515)&(z<.595)
sd['Axe']=(aco_&(z>.73))|(tan&(x<-.18)&(y<-.07)&((z<.49)|(z>.63)))
for k in sd:
    if sd[k].sum()<8:print('POUCA SEMENTE',k,sd[k].sum())
ov=sum(v.astype(int) for v in sd.values());print('sementes repetidas',(ov>1).sum(),[(k,int((sd[k]&(ov>1)).sum())) for k in sd if (sd[k]&(ov>1)).any()])
K,lb,_=rotula(co,E,sd,pen);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in lb]]=1
W=limpa(E,W,mn=20);is_=lambda k:W[:,ix[k]]>.5
def poe(m,k):W[m]=0;W[m,ix[k]]=1
# machado inteiro rigido: cor do cabo e do aco; a mao fechada em volta dele tambem nao dobra
poe((tan|aco_)&(is_('Hand.R')|is_('Axe'))&(seg(co,A([-.226,-.093,.09]),A([-.275,-.128,.80]))[0]<.019)&(cl==4),'Axe')
W=limpa(E,W,mn=12);poe(MACH,'Axe')
# juba e barba sao da cabeca; mandibula = o que fica abaixo da linha da boca
juba=~azul&(g>b*1.18)&(z>.755)&(abs(x)<.16)&(y<.045)&~MACH&(is_('Pad.L')|is_('Pad.R')|is_('UpperArm.L')|is_('UpperArm.R'));print('juba devolvida',juba.sum());poe(juba,'Head')
boca=.797+(y+.059)*.5;cab=~azul&(g>b*1.02)&(abs(x)<.075)&(y<-.028)&(z>.72)&~MACH&((z>.778)|(y<-.055));poe(cab,'Head');poe(cab&(z<boca)&(y<-.040)&(abs(x)<.048),'Jaw')
for s in'LR':
    k_=azul&is_('UpperArm.'+s);print('azul no braco',s,k_.sum());poe(k_&cava,'Chest');poe(k_&~cava,'Pad.'+s)
for s in'LR':
    k_=azul&is_('UpperArm.'+s);print('azul no braco',s,k_.sum());poe(k_&cava,'Chest');poe(k_&~cava,'Pad.'+s)
if 'solta' in sys.argv:   # a juba veio colada nas ombreiras: separa e tampa, para a cabeca virar sem esticar
    c_=W.argmax(1);hd_=np.isin(c_,[ix['Head'],ix['Jaw']])&(abs(x)>.055)&(z>.755);l_=comps(E,hd_);u_,k_=np.unique(l_[hd_],return_counts=True);hd_&=np.isin(l_,u_[k_>60]);az=np.isin(c_,[ix['Chest'],ix['Pad.L'],ix['Pad.R']])&azul
    corta(o,hd_,az,1);separa_placas(o);bpy.ops.wm.save_as_mainfile(filepath='/root/w/tigre/a2.blend');sys.exit()
l_=comps(E,is_('Head'));u_,k_=np.unique(l_[is_('Head')],return_counts=True);mi=is_('Head')&np.isin(l_,u_[k_<200]);print('retalho de juba na ombreira',mi.sum())
from scipy.spatial import cKDTree
pd=is_('Pad.L')|is_('Pad.R')|is_('Chest');W[mi]=W[pd][cKDTree(co[pd]).query(co[mi])[1]]
if 'solta' not in sys.argv:
    for q in(1,-1):cv=np.linalg.norm(co-CO_(q),axis=1).argmin();print('centro do ombro',co[cv].round(3));poe(np.arange(n)==cv,'Shoulder.'+('L' if q>0 else 'R'))
# placas: tudo azul e metal; quem estica e a pele
dm=W.argmax(1);rig=np.zeros(n,bool)
arm=((azul|mi)&((dm==ix['Chest'])|(dm==ix['Pad.L'])|(dm==ix['Pad.R'])))
for k in('Axe','Hand.R','Pad.L','Pad.R','Head','Toes.L','Toes.R','Hand.L'):rig|=(dm==ix[k])
rig|=arm;rig|=(dm==ix['Shoulder.L'])|(dm==ix['Shoulder.R'])
for k in('Chest','Pad.L','Pad.R'):   # um anel de pele acompanha a borda da placa, para a borda nao serrilhar
    k_=arm&(dm==ix[k]);an=(viz(k_)>0)&~rig;W[an]=0;W[an,ix[k]]=1;rig|=an
it=np.full(n,12)
for k,v in {'Hand.L':3,'Fingers.L':2,'Thumb.L':2,'Neck':10,'Spine':14,'Hips':14,'Thigh.L':14,'Thigh.R':14,'Shin.L':10,'Shin.R':10,'UpperArm.L':14,'UpperArm.R':14,'Forearm.L':9,'Forearm.R':9,'Foot.L':6,'Foot.R':6,'Jaw':3}.items():it[dm==ix[k]]=v
rig&=~np.isin(dm,[ix['Toes.L'],ix['Toes.R'],ix['Hand.L']]);it[np.isin(dm,[ix['Toes.L'],ix['Toes.R']])]=4
hd=(dm==ix['Head']);rig[hd&(viz(dm==ix['Jaw'])>0)]=False;rig[hd&(viz(dm==ix['Neck'])>0)]=False;it[hd]=4
rig[(dm==ix['Hand.R'])&(viz(dm==ix['Forearm.R'])>0)]=False;it[dm==ix['Hand.R']]=4
W=suaviza(E,W,it,rig)
# saia: cinto no quadril; frente e tras em ossos proprios; os lados seguem a coxa
sm=lambda v,a,b_:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b_-a),0,1))
sk=saia&~rig&(dm!=ix['Axe'])&(dm!=ix['Hand.R']);S=np.zeros((n,len(BN)));ba=sm(-z,-.497,-.440);fF=np.clip(1-(abs(x)-.022)/.050,0,1)*(y<.03);fB=np.clip(1-(abs(x)-.040)/.060,0,1)*(y>=.03)
pt=sm(-z,-.450,-.405);S[:,ix['Hips']]=1-ba
for nm,w in(('SkirtF',fF),('SkirtB',fB)):S[:,ix[nm+'1']]=ba*w*(1-pt);S[:,ix[nm+'2']]=ba*w*pt
lado=ba*(1-fF-fB)
for s,q in(('L',1),('R',-1)):k_=np.clip(.5+x*q/.03,0,1);S[:,ix['Thigh.'+s]]+=lado*k_*np.where(y<.03,.90,.62)
S[:,ix['Hips']]+=1-S.sum(1);W[sk]=S[sk]
an=(viz(sk)>0)&~sk&~rig&(z<.47);print('saia',sk.sum(),'anel',an.sum())
Ms=diags(1/dg)@M
for _ in range(3):N=.5*W+.5*(Ms@W);W[sk]=N[sk]
W=quatro(W);dm=W.argmax(1);np.save('tigre/lab.npy',dm);np.savez('tigre/w.npz',W=W,BN=BN)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
from collections import Counter
c=Counter(tuple(sorted((BN[dm[i]],BN[dm[j]]))) for i,j in E if dm[i]!=dm[j]);print('ligacoes estranhas',{k:v for k,v in c.items() if par[k[0]]!=k[1] and par[k[1]]!=k[0]})
if 'ver' in sys.argv:
    PAL=np.random.default_rng(5).random((60,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=W@(PAL[:len(BN)]**1.6);ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='/root/w/tigre/ver.blend')
else:
    uv=o.data.uv_layers.active.data;esc_=None;k=0;cv={i for q in(1,-1) for i in [int(np.linalg.norm(co-CO_(q),axis=1).argmin())]}
    for p in o.data.polygons:
        if any(v in cv for v in p.vertices):esc_=uv[p.loop_indices[0]].uv.copy();break
    for p in o.data.polygons:   # vao do ombro: face que liga pecas diferentes fica azul-escura, para nao aparecer friso esticado
        l={dm[v] for v in p.vertices}
        if len(l)>1 and all(azul[v] or dm[v] in(ix['Shoulder.L'],ix['Shoulder.R']) for v in p.vertices) and l&{ix['Pad.L'],ix['Pad.R'],ix['Chest']} and all(z[v]<.80 for v in p.vertices):
            for i in p.loop_indices:uv[i].uv=esc_
            k+=1
    print('faces do vao escurecidas',k)
    from PIL import Image as PI;import os   # textura de 4096 para 1024, em JPEG
    src=[i for i in bpy.data.images if i.size[0]>=1024][0];w_,h_=src.size;px=np.empty(w_*h_*4,np.float32);src.pixels.foreach_get(px);px=(np.clip(px.reshape(h_,w_,4)[::-1,:,:3],0,1)*255+.5).astype(np.uint8)
    PI.fromarray(px).resize((1024,1024),PI.LANCZOS).save('/root/w/tigre/base1024.jpg',quality=94);nv=bpy.data.images.load('/root/w/tigre/base1024.jpg');nv.name='BaseColor';nv.pack()
    for m in o.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type=='TEX_IMAGE':nd.image=nv
    bpy.data.images.remove(src);monta(o,B,W,BN,'Tiger_Axe','/root/w/tigre/rig.blend')
