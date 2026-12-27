import bpy,sys,numpy as np,json,bmesh
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components as cc,dijkstra
from scipy.spatial import cKDTree
S=sys.argv[1];SC=1.8;SH=np.array([-.075,.0,0])
bpy.ops.wm.open_mainfile(filepath=S+'/w/t.blend');o=bpy.data.objects['Corpo'];to=bpy.data.objects['Dentes']
T=np.load(S+'/w/t.npz');d=np.load(S+'/w/d.npz');nm=list(d['names']);FR=json.load(open(S+'/w/fr.json'));g=np.load(S+'/w/geo.npz')
# partes
def part(x):
    if 'Wing' in x:return 'wL' if x[0]=='L' else 'wR'
    if x.startswith('Tail'):return 'tail'
    if x in('Head','LeftHead','RightHead'):return 'h'+{'H':'C','L':'L','R':'R'}[x[0]]
    if x.endswith('Jaw'):return 'j'+{'J':'C','L':'L','R':'R'}[x[0]]
    if 'Leg' in x or 'Foot' in x or 'Toes' in x:return 'l'+x[0]
    if any(q in x for q in('Arm','Hand','Index','Middle','Ring')):return 'a'+x[0]
    return 'to'
PT=np.array([part(x) for x in nm]);nb=int(T['nbase']);co0=np.array([v.co for v in o.data.vertices])
pt=PT[T['dm']];DG=np.stack([g['DC'],g['DL'],g['DR']]);
# decimacao: cabecas protegidas
o.vertex_groups.clear();vg=o.vertex_groups.new(name='p');hd=np.char.startswith(pt,'h')|np.char.startswith(pt,'j')
for i in range(len(co0)):vg.add([i],0.25 if hd[i] else 1.,'REPLACE')
bpy.context.view_layer.objects.active=o;md=o.modifiers.new('d','DECIMATE');md.ratio=.555;md.use_collapse_triangulate=True;md.vertex_group='p';bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.clear()
me=o.data;co=np.array([v.co for v in me.vertices]);n=len(co);print('dec',n,len(me.polygons),'dentes',len(to.data.polygons))
_,ii=cKDTree(co0).query(co);pt=pt[ii];isp=ii>=nb;base=np.where(isp,0,ii);dg=DG[:,np.minimum(ii,nb-1)];tt=g['T'][np.minimum(ii,nb-1)]
E=np.array([e.vertices[:] for e in me.edges])
def clean(lab,mn):
    for _ in range(5):
        e=E[lab[E[:,0]]==lab[E[:,1]]];_k,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);sz=np.bincount(l);cr=E[l[E[:,0]]!=l[E[:,1]]];cr=np.r_[cr,cr[:,::-1]];c0=0
        for c in np.where(sz<mn)[0]:
            q=cr[l[cr[:,0]]==c]
            if len(q):
                b=max(q[:,1],key=lambda v:sz[l[v]])
                if sz[l[b]]>sz[c]:lab[l==c]=lab[b];c0+=1
        if not c0:break
    return lab
pt=pt.astype('U4')
def dseg(P,p):
    P=np.array(P,float);r=np.full(len(p),9.)
    for a,b in zip(P[:-1],P[1:]):
        t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1);r=np.minimum(r,np.linalg.norm(p-a-t[:,None]*(b-a),axis=1))
    return r
for s_,q in(('L',[(.140,-.082,.262),(.176,-.098,.242),(.229,-.178,.233)]),('R',[(.004,-.095,.266),(-.040,-.092,.229),(-.108,-.165,.233)])):
    m=(pt=='a'+s_)&(dseg(q,co)>.034)&(np.linalg.norm(co-np.array(q[2]),axis=1)>.075);print('braco->tronco',s_,m.sum());pt[m]='to'
pt=clean(pt,60)
nz=lambda v:v/np.linalg.norm(v);A=np.array;ss=lambda t,a,c:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(c-a),0,1))
B=[]
def add(nme,p,h,t):B.append((nme,p,A(h,float),A(t,float)))
add('Root',None,(.075,0,0),(.075,-.06,0));add('Hips','Root',(.115,.012,.14),(.10,-.01,.18));add('Spine','Hips',(.10,-.01,.185),(.085,-.04,.235));add('Chest','Spine',(.085,-.04,.235),(.075,-.075,.31))
tv=np.array([v.co for v in to.data.vertices]);HG={}
for k,(a,b) in {'C':('Head','Jaw'),'L':('LeftHead','LeftHeadJaw'),'R':('RightHead','RightHeadJaw')}.items():
    f,u,O=[np.array(FR[k][q]) for q in('f','u','o')];ln=[]
    for x in(a,b):
        q=tv[T['TB']==x].reshape(-1,13,3)[:,:6].mean(1)-O;S_=q@f;U_=q@u;i=np.argsort(np.hypot(S_,U_))[2:]
        c=np.array([S_[i].mean(),U_[i].mean()]);dv=np.linalg.svd(np.c_[S_[i],U_[i]]-c)[2][0];ln.append((c,dv*np.sign(dv[0])))
    (c1,d1),(c2,d2)=ln;t=np.linalg.solve(np.c_[d1,-d2],c2-c1);h=c1+d1*t[0];h=h-d1*.006
    if k=='L':h=np.array([.069,.0]);an=np.radians(50);d2=np.array([d1[0]*np.cos(an)+d1[1]*np.sin(an),-d1[0]*np.sin(an)+d1[1]*np.cos(an)])
    HG[k]=(O+f*h[0]+u*h[1],np.arccos(d1@d2),f*d1[0]+u*d1[1],f*d2[0]+u*d2[1]);print('mandibula',k,'dobradica',h.round(3),'abertura',np.degrees(HG[k][1]).round(1))
NK={'C':[(.078,-.085,.315),(.079,-.118,.348),(.082,-.137,.377),(.079,-.144,.407),(.077,-.146,.440)],
 'L':[(.095,-.082,.30),(.122,-.105,.330),(.146,-.126,.347),(.164,-.146,.356),(.180,-.160,.362)],
 'R':[(.045,-.085,.30),(.022,-.115,.330),(.004,-.133,.346),(-.017,-.148,.358),(-.036,-.158,.368)]}
for k,P in NK.items():
    for i in range(4):add(f'Neck{k}{i+1}','Chest' if i==0 else f'Neck{k}{i}',P[i],P[i+1])
    f=A(FR[k]['f']);fj=A(FR[k]['fj']);u=A(FR[k]['u']);O=A(P[4]);add('Head'+k,f'Neck{k}4',O,O+f*.09)
    # dobradica: encontro das linhas dos dentes
    Oj=HG[k][0];fj=HG[k][3];add('Jaw'+k,'Head'+k,Oj,Oj+fj*.05)
for s,q in(('L',[(.115,-.075,.285),(.140,-.082,.262),(.176,-.098,.242),(.229,-.178,.233),(.262,-.196,.238)]),('R',[(.035,-.08,.285),(.004,-.095,.266),(-.040,-.092,.229),(-.108,-.165,.233),(-.135,-.19,.225)])):
    add('Shoulder.'+s,'Chest',q[0],q[1]);add('UpperArm.'+s,'Shoulder.'+s,q[1],q[2]);add('Forearm.'+s,'UpperArm.'+s,q[2],q[3]);add('Hand.'+s,'Forearm.'+s,q[3],q[4])
LG={'L':[(.150,-.012,.155),(.222,-.100,.128),(.240,-.030,.055),(.285,-.09,.02)],'R':[(.052,-.012,.150),(-.017,-.080,.122),(-.012,.000,.052),(-.045,-.055,.02)]}
for s,q in LG.items():
    add('Thigh.'+s,'Hips',q[0],q[1]);add('Shin.'+s,'Thigh.'+s,q[1],q[2]);add('Foot.'+s,'Shin.'+s,q[2],q[3])
TL=[(.135,.024,.15),(.204,.059,.115),(.270,.092,.114),(.315,.137,.142),(.322,.185,.177),(.285,.228,.205),(.225,.255,.205),(.158,.268,.176),(.092,.270,.131),(.024,.261,.095),(-.046,.244,.081),(-.118,.219,.092),(-.185,.186,.110),(-.25,.148,.112),(-.306,.106,.091),(-.355,.066,.047)]
for i in range(15):add(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',TL[i],TL[i+1])
WG={'L':[(.095,-.062,.318),(.165,-.092,.400),(.235,-.120,.470),(.315,-.135,.455),(.385,-.165,.415),(.440,-.21,.32),(.470,-.255,.19)],'R':[(.058,-.060,.315),(-.020,-.080,.395),(-.120,-.105,.470),(-.225,-.115,.465),(-.32,-.145,.435),(-.41,-.180,.37),(-.482,-.225,.27)]}
for s,q in WG.items():
    for i in range(6):add(f'Wing{i+1}.{s}','Chest' if i==0 else f'Wing{i}.{s}',q[i],q[i+1])
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)));HD={b[0]:b[2] for b in B}
def chain(m,par,bones,x,width):  # x: parametro ao longo; bones [(nome,inicio)]
    X=x[m];w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1
    for j,(b,st) in enumerate(bones):
        a=ss(X,st-width,st+width);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
    if callable(par):par(m,w[:,0])
    else:W[m,ix[par]]+=w[:,0]
    for j,(b,_) in enumerate(bones):W[m,ix[b]]+=w[:,j+1]
def proj(P,p):  # comprimento projetado na polilinha
    P=A(P,float);sg=np.diff(P,axis=0);L=np.linalg.norm(sg,axis=1);cu=np.r_[0,np.cumsum(L)];best=np.full(len(p),1e9);s=np.zeros(len(p))
    for i in range(len(sg)):
        t=((p-P[i])@sg[i])/L[i]**2
        lo=-9 if i==0 else 0;hi=9 if i==len(sg)-1 else 1;t2=np.clip(t,lo,hi);dd=np.linalg.norm(p-P[i]-np.clip(t,0,1)[:,None]*sg[i],axis=1);m=dd<best;best[m]=dd[m];s[m]=cu[i]+t2[m]*L[i]
    return s,best,cu
SPL=[(.115,.012,.14),(.10,-.01,.185),(.085,-.04,.235),(.075,-.075,.31)]
def torso(m,w=1.):
    s,_,cu=proj(SPL,co[m]);a=ss(s,cu[1]-.02,cu[1]+.02);b=ss(s,cu[2]-.022,cu[2]+.022);w=np.ones(m.sum())*w
    W[m,ix['Hips']]+=w*(1-a);W[m,ix['Spine']]+=w*a*(1-b);W[m,ix['Chest']]+=w*a*b
to_=pt=='to'
# pescocos dentro do tronco: pela distancia ate a cabeca e ao eixo do pescoco
nk=np.full(n,'',dtype='U1');dn=np.stack([proj(NK[k],co)[1] for k in 'CLR']);sn=np.stack([proj(NK[k],co)[0] for k in 'CLR']);kk=dn.argmin(0)
lim=A([.150,.105,.115])
isn=to_&(dn.min(0)<.05)&(np.take_along_axis(dg,kk[None],0)[0]<lim[kk])
for i,k in enumerate('CLR'):
    m=isn&(kk==i);_,_,cu=proj(NK[k],co[:1]);chain(m,torso,[(f'Neck{k}{j+1}',cu[j]+(.012 if j==0 else 0)) for j in range(4)],sn[i],.013)
    m=pt=='h'+k;W[m,ix['Head'+k]]=1;m=pt=='j'+k;W[m,ix['Jaw'+k]]=1
torso(to_&~isn)
m=pt=='tail';tl=proj(TL,co)[0];tc=proj(TL,co[:1])[2];Tmx=1.115
# parametro geodesico da ponta: robusto onde a cauda se dobra
ths=[]
hdT=A([tt[m][np.argsort(np.linalg.norm(co[m]-A(TL[i]),axis=1))[:12]].mean() for i in range(16)]);print('geod juntas',hdT.round(3))
x=-tt;chain(m,'Hips',[(f'Tail{i+1:02d}',-hdT[i]) for i in range(15)],x,.025)
for s in'LR':
    m=pt=='w'+s;P=WG[s];sg=1 if s=='L' else -1;x=(co[:,0])*sg
    chain(m,'Chest',[(f'Wing{i+1}.{s}',P[i][0]*sg-(0 if i else .0)) for i in range(6)],x,.022)
    m=pt=='l'+s;q=LG[s];s_,_,cu=proj(q,co);a=ss(s_,-.005,.035);
    chain(m,lambda mm,w:torso(mm,w),[('Thigh.'+s,.012),('Shin.'+s,cu[1]),('Foot.'+s,cu[2]+.004)],s_,.016)
    m=pt=='a'+s;q=[b[2] for b in B if b[0] in('UpperArm.'+s,'Forearm.'+s,'Hand.'+s)]+[[b[3] for b in B if b[0]=='Hand.'+s][0]];s_,_,cu=proj(q,co)
    chain(m,'Shoulder.'+s,[('UpperArm.'+s,.0),('Forearm.'+s,cu[1]),('Hand.'+s,cu[2])],s_,.011)
W/=np.maximum(W.sum(1),1e-9)[:,None];print('sem peso',(W.sum(1)<.5).sum())
rigid=np.char.startswith(pt,'j')|np.char.startswith(pt,'h')
Ad=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();Ad=diags(1/np.maximum(np.asarray(Ad.sum(1)).ravel(),1))@Ad
# cabeca/mandibula: miolo rigido, fronteira suave
inner=rigid.copy()
for _ in range(2):
    e=pt[E[:,0]]!=pt[E[:,1]];bd=np.zeros(n,bool);bd[E[e].ravel()]=1
bdx=bd.copy()
for _ in range(2):bdx|=np.asarray((Ad@bdx.astype(float))>0)
hold=rigid&~bdx;hold|=isp
for _ in range(6):N=.5*W+.5*(Ad@W);N[hold]=W[hold];W=N
i4=np.argsort(-W,1)[:,4:];np.put_along_axis(W,i4,0,1);W[W<.01]=0;W/=W.sum(1)[:,None]
# escala/centro
f=lambda p:(A(p)+SH)*SC
for x in(o,to):
    c=A([v.co for v in x.data.vertices]);x.data.vertices.foreach_set('co',f(c).ravel());x.vertex_groups.clear()
zmin=min(v.co.z for v in o.data.vertices)
ar=bpy.data.armatures.new('Rig');rg=bpy.data.objects.new('Rig',ar);bpy.context.scene.collection.objects.link(rg);bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for nme,p,h,t in B:
    e=ar.edit_bones.new(nme);e.head=f(h);e.tail=f(t)
    if p:e.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for j,nme in enumerate(BN):
    v=o.vertex_groups.new(name=nme)
    for i in np.where(W[:,j]>0)[0]:v.add([int(i)],float(W[i,j]),'REPLACE')
ren={'Head':'HeadC','LeftHead':'HeadL','RightHead':'HeadR','Jaw':'JawC','LeftHeadJaw':'JawL','RightHeadJaw':'JawR'}
for b in ren:
    v=to.vertex_groups.new(name=ren[b]);v.add([int(i) for i in np.where(T['TB']==b)[0]],1,'REPLACE')
for x in(o,to):x.parent=rg;x.modifiers.new('Armature','ARMATURE').object=rg
o.name=o.data.name='BlueEyesUltimate'
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024);im.pack()
json.dump({k:[HG[k][2].tolist(),FR[k]['l'],FR[k]['u'],HG[k][3].tolist()] for k in FR},open(S+'/w/hf.json','w'))
print('zmin',zmin,'altura',max(v.co.z for v in o.data.vertices),'ossos',len(BN))
dm=W.argmax(1);from collections import Counter
q=Counter(tuple(sorted((BN[dm[a]],BN[dm[b]]))) for a,b in E if dm[a]!=dm[b]);pr={b[0]:b[1] for b in B}
print('ligacoes estranhas',{k:v for k,v in q.items() if pr[k[0]]!=k[1] and pr[k[1]]!=k[0]})
bpy.ops.wm.save_as_mainfile(filepath=S+'/w/rig.blend');bpy.ops.export_scene.gltf(filepath=S+'/v/m/r.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=88)
