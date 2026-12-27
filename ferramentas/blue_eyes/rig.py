import bpy,numpy as np,json
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,dijkstra
S=__import__('sys').argv[1];SC=1.04;SH=np.array([-.035,-.01,0]);A=np.array
bpy.ops.wm.open_mainfile(filepath=S+'/w/t.blend');o=bpy.data.objects['Corpo'];to=bpy.data.objects['Detalhes'];T=np.load(S+'/w/t.npz');d=np.load(S+'/w/d.npz');nm=list(d['names']);G=dict(np.load(S+'/w/geo.npz'));FR=json.load(open(S+'/w/fr.json'))
co=T['co'];n=len(co);E=d['E'];old=A(nm)[d['W'].argmax(1)];B3=np.stack([A(FR[k]) for k in 'flu']);O=A(FR['O']);q=(co-O)@B3.T
has=lambda *k:A([any(x in y for x in k) for y in old])
pt=np.full(n,'to',dtype='U4')
for s,L in(('L','Left'),('R','Right')):
    pt[has(L+'Wing')]='w'+s;pt[has(L+'UpperArm',L+'LowerArm',L+'Hand',L+'Index',L+'Middle',L+'Ring',L+'Thumb')]='a'+s;pt[has(L+'UpperLeg',L+'LowerLeg',L+'Foot',L+'Toes')]='l'+s
pt[has('Tail')|(has('Hips')&(co[:,1]>.12)&(G['cauda']<1.13))]='tail';pt[has('Neck')&(G['pescoco']<.20)]='nk';pt[has('Head','Jaw')]='hd'
Lg=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);GR=coo_matrix((Lg,(E[:,0],E[:,1])),(n,n)).tocsr()
def clean(lab,mn):
    for _ in range(6):
        e=E[lab[E[:,0]]==lab[E[:,1]]];_,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);sz=np.bincount(l);cr=E[l[E[:,0]]!=l[E[:,1]]];cr=np.r_[cr,cr[:,::-1]];c0=0
        for c in np.where(sz<mn)[0]:
            z=cr[l[cr[:,0]]==c]
            if len(z):
                b=max(z[:,1],key=lambda v:sz[l[v]])
                if sz[l[b]]>sz[c]:lab[l==c]=lab[b];c0+=1
        if not c0:break
    return lab
def proj(P,p):
    P=A(P,float);sg=np.diff(P,axis=0);L=np.linalg.norm(sg,axis=1);cu=np.r_[0,np.cumsum(L)];best=np.full(len(p),1e9);s=np.zeros(len(p))
    for i in range(len(sg)):
        t=((p-P[i])@sg[i])/L[i]**2;t2=np.clip(t,-9 if i==0 else 0,9 if i==len(sg)-1 else 1);dd=np.linalg.norm(p-P[i]-np.clip(t,0,1)[:,None]*sg[i],axis=1);m=dd<best;best[m]=dd[m];s[m]=cu[i]+t2[m]*L[i]
    return s,best,cu
NK=[(.037,-.125,.655),(.043,-.185,.682),(.044,-.235,.691),(.030,-.283,.684),(.008,-.318,.655)]
# espinhos da nuca sao da cabeca; pescoco mal rotulado como cabeca volta
s_,b_,_=proj(NK,co);m=(pt=='nk')&(b_>.062)&(co[:,1]<-.24);pt[m]='hd';pt[(pt=='hd')&(b_<.050)&(co[:,1]>-.285)]='nk'
pt=clean(pt,80)
B=[]
def add(nme,p,h,t):B.append((nme,p,A(h,float),A(t,float)))
add('Root',None,(.035,.01,0),(.035,-.05,0));add('Hips','Root',(.036,.06,.225),(.036,.03,.30));SPL=[(.036,.06,.225),(.036,.03,.32),(.034,0,.42),(.034,-.06,.57)]
add('Spine','Hips',SPL[1],SPL[2]);add('Chest','Spine',SPL[2],SPL[3])
for i in range(4):add(f'Neck{i+1}','Chest' if i==0 else f'Neck{i}',NK[i],NK[i+1])
add('Head','Neck4',NK[4],A(NK[4])+B3[0]*.12)
an=np.radians(-64);FJ=A([np.cos(an),0,np.sin(an)])@B3;HJ=O+A([.065,0,-.012])@B3;add('Jaw','Head',HJ,HJ+FJ*.1)
AG={'L':[(.07,-.01,.53),(.105,0,.52),(.225,.02,.482),(.295,-.055,.518),(.332,-.15,.598),(.338,-.205,.515)],'R':[(-.01,-.04,.50),(-.055,-.045,.495),(-.135,-.087,.425),(-.212,-.195,.395),(-.248,-.278,.383),(-.243,-.322,.30)]}
for s,p in AG.items():
    for i,(b,pr) in enumerate((('Shoulder','Chest'),('UpperArm',0),('Forearm',0),('Hand',0),('Fingers',0))):add(b+'.'+s,pr or B[-1][0],p[i],p[i+1])
LG={'L':[(.105,.045,.235),(.225,-.012,.207),(.207,.148,.158),(.25,.045,.02)],'R':[(-.035,.04,.235),(-.158,-.083,.222),(-.132,.008,.102),(-.198,-.10,.03)]}
for s,p in LG.items():add('Thigh.'+s,'Hips',p[0],p[1]);add('Shin.'+s,'Thigh.'+s,p[1],p[2]);add('Foot.'+s,'Shin.'+s,p[2],p[3])
TL=[(.030,.145,.25),(.025,.205,.25),(.030,.255,.25),(.030,.30,.257),(.037,.345,.275),(.035,.387,.30),(.027,.423,.344),(.004,.453,.386),(-.041,.469,.426),(-.09,.466,.447),(-.155,.441,.45),(-.217,.407,.423),(-.275,.37,.39),(-.333,.303,.346),(-.40,.21,.30),(-.495,.06,.268)]
for i in range(15):add(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',TL[i],TL[i+1])
WG={'L':[(.095,-.015,.575),(.170,-.02,.71),(.240,.0,.815),(.268,.10,.80),(.288,.21,.735),(.303,.295,.635),(.324,.371,.483)],'R':[(-.028,-.015,.575),(-.10,-.045,.73),(-.180,-.02,.865),(-.172,.075,.85),(-.150,.155,.81),(-.128,.24,.745),(-.112,.31,.665)]}
for s,p in WG.items():
    for i in range(6):add(f'Wing{i+1}.{s}','Chest' if i==0 else f'Wing{i}.{s}',p[i],p[i+1])
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)));HD={b[0]:b[2] for b in B};ss=lambda t,a,c:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(c-a),0,1))
def chain(m,par,bones,x,width):
    X=x[m];w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1
    for j,(b,st) in enumerate(bones):a=ss(X,st-width,st+width);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
    if callable(par):par(m,w[:,0])
    else:W[m,ix[par]]+=w[:,0]
    for j,(b,_) in enumerate(bones):W[m,ix[b]]+=w[:,j+1]
def torso(m,w=1.):
    s,_,cu=proj(SPL,co[m]);a=ss(s,cu[1]-.045,cu[1]+.045);b=ss(s,cu[2]-.045,cu[2]+.045);w=np.ones(m.sum())*w;W[m,ix['Hips']]+=w*(1-a);W[m,ix['Spine']]+=w*a*(1-b);W[m,ix['Chest']]+=w*a*b
torso(pt=='to')
g=G['pescoco'];chain(pt=='nk','Chest',[('Neck1',-.178),('Neck2',-.128),('Neck3',-.078),('Neck4',-.030)],-g,.022)
# mandibula: duas fontes geodesicas dentro da cabeca; o leque de tras acompanha pouco
h=pt=='hd';f_,u_=q[:,0],q[:,2];Gh=GR.multiply(h[:,None]).tocsr();sj=h&(u_<-.035)&(f_>-.07);sh=h&(u_>-.004);dj=dijkstra(Gh,False,np.where(sj)[0],min_only=True);dh=dijkstra(Gh,False,np.where(sh)[0],min_only=True)
jw=ss(dh-dj,-.012,.012)*h;jw=np.where(sj,1,np.where(sh,0,jw));jw*=.25+.75*ss(f_,.0,.075);W[h,ix['Jaw']]=jw[h];W[h,ix['Head']]=1-jw[h];print('mandibula',sj.sum(),sh.sum(),(jw>.5).sum())
m=pt=='tail';hdT=A([G['cauda'][m][np.argsort(np.linalg.norm(co[m]-A(p),axis=1))[:14]].mean() for p in TL]);print('geod cauda',hdT.round(2));hdT=np.minimum.accumulate(hdT)
chain(m,'Hips',[(f'Tail{i+1:02d}',-hdT[i]) for i in range(15)],-G['cauda'],.028)
for s in 'LR':
    sg=1 if s=='L' else -1;m=pt=='w'+s;P=WG[s];lat=(co[:,0]-.034)*sg
    # braco da asa pela altura, dedo pela profundidade
    z1,y=co[:,2],co[:,1];X=np.where(y<P[2][1]+.02,0,0)
    w=np.zeros((n,7));w[:,0]=1;par=[ss(lat,.045,.085)*ss(z1,.50,.60),ss(z1,P[1][2]-.05,P[1][2]+.05)]+[ss(y,P[i][1]-.035,P[i][1]+.035) for i in(2,3,4,5)]
    # membrana baixa perto do corpo nao segue o dedo
    par[2]=par[2]*ss(z1,P[1][2]-.14,P[1][2]+.04)*1.0 if True else par[2]
    par[1]=np.maximum(par[1],par[2])
    for j in range(6):w[:,j+1]=w[:,j]*par[j];w[:,j]*=1-par[j]
    W[m,ix['Chest']]+=w[m,0]
    for j in range(6):W[m,ix[f'Wing{j+1}.{s}']]+=w[m,j+1]
    m=pt=='a'+s;s_,_,cu=proj(AG[s][1:],co);chain(m,'Shoulder.'+s,[('UpperArm.'+s,.005),('Forearm.'+s,cu[1]),('Hand.'+s,cu[2]),('Fingers.'+s,cu[3])],s_,.018)
    m=pt=='l'+s;x=-G['perna'+s];spur=m&((co[:,1]>.172) if s=='L' else ((co[:,0]>-.115)&(co[:,2]<.105)));x=np.where(spur,0,x);sp,_,_=proj(LG[s],co)
    hipw=ss((co-A(LG[s][0]))@(lambda v:v/np.linalg.norm(v))(A(LG[s][1])-A(LG[s][0])),-.03,.04)
    kn,ak=(.345,.215) if s=='L' else (.322,.185)
    chain(m,lambda mm,w:(torso(mm,w*(1-hipw[mm])),W.__setitem__((mm,ix['Thigh.'+s]),W[mm,ix['Thigh.'+s]]+w*hipw[mm])),[('Shin.'+s,-kn),('Foot.'+s,-ak)],x,.022)
print('sem peso',(W.sum(1)<.5).sum());W/=np.maximum(W.sum(1),1e-9)[:,None]
Ad=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();Ad=diags(1/np.asarray(Ad.sum(1)).ravel())@Ad
bd=np.zeros(n,bool);bd[E[pt[E[:,0]]!=pt[E[:,1]]].ravel()]=1
for _ in range(3):bd|=np.asarray((Ad@bd.astype(float))>0)
hold=(pt=='hd')&~bd&((jw<.02)|((jw>.98)))
for _ in range(14):N=.5*W+.5*(Ad@W);N[hold]=W[hold];W=N
# pele que liga membros ao corpo: suaviza mais
near=bd.copy()
for _ in range(3):near|=np.asarray((Ad@near.astype(float))>0)
near&=~hold
for _ in range(16):N=.5*W+.5*(Ad@W);W[near]=N[near]
W[W<.004]=0;W/=W.sum(1)[:,None]
f=lambda p:(A(p)+SH)*SC
o.vertex_groups.clear();to.vertex_groups.clear()
for j,nme in enumerate(BN):
    v=o.vertex_groups.new(name=nme)
    for i in np.where(W[:,j]>0)[0]:v.add([int(i)],float(W[i,j]),'REPLACE')
vg=o.vertex_groups.new(name='p');hn=pt=='hd';big=np.isin(pt,['to','tail'])
for i in range(n):vg.add([i],.18 if hn[i] else (1. if big[i] else .45 if pt[i][0]=='w' else .8),'REPLACE')
bpy.context.view_layer.objects.active=o;md=o.modifiers.new('d','DECIMATE');md.ratio=.50;md.use_collapse_triangulate=True;md.vertex_group='p';bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.remove(o.vertex_groups['p']);me=o.data
W2=np.zeros((len(me.vertices),len(BN)))
for v in me.vertices:
    for g_ in v.groups:W2[v.index,g_.group]=g_.weight
i4=np.argsort(-W2,1)[:,4:];np.put_along_axis(W2,i4,0,1);W2[W2<.015]=0;W2/=np.maximum(W2.sum(1),1e-9)[:,None]
o.vertex_groups.clear()
for j,nme in enumerate(BN):
    v=o.vertex_groups.new(name=nme)
    for i in np.where(W2[:,j]>0)[0]:v.add([int(i)],float(W2[i,j]),'REPLACE')
for b in('Head','Jaw'):to.vertex_groups.new(name=b).add([int(i) for i in np.where(T['TB']==b)[0]],1,'REPLACE')
for x in(o,to):c=A([v.co for v in x.data.vertices]);x.data.vertices.foreach_set('co',f(c).ravel());x.data.update()
print('tris corpo',len(me.polygons),'sem peso',(W2.sum(1)<.5).sum())
ar=bpy.data.armatures.new('Rig');rg=bpy.data.objects.new('Rig',ar);bpy.context.scene.collection.objects.link(rg);bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for nme,p,h_,t in B:
    e=ar.edit_bones.new(nme);e.head=f(h_);e.tail=f(t)
    if p:e.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for x in(o,to):x.parent=rg;x.modifiers.new('Armature','ARMATURE').object=rg
o.name=o.data.name='BlueEyes'
json.dump([B3[0].tolist(),B3[1].tolist(),B3[2].tolist(),FJ.tolist()],open(S+'/w/hf.json','w'))
cx=A([v.co for v in o.data.vertices]);print('caixa',cx.min(0).round(3),cx.max(0).round(3),'ossos',len(BN))
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/rig.blend');bpy.ops.export_scene.gltf(filepath=S+'/v2/m/r.glb',export_format='GLB')
