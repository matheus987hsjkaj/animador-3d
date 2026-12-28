# Quimera: limpa, reduz e ajusta o esqueleto. Aproveita os pesos do modelo, refaz a cauda e junta as garras de cada pata. uso: python rig_quimera.py modelo.glb (em /root/w)
import sys;sys.path[:0]=['/root/w','/root/w/tir']
from riglib import *
import pickle
TR=28600;SC=1.34;OX,OY=.012,-.004;NT=11
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1])
o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));rg=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
OB={b.name:(A(b.head_local),A(b.tail_local)) for b in rg.data.bones}
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);me=o.data
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);seen=set();kill=[];tam=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        x=st.pop();c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen:seen.add(y);st.append(y)
    tam.append(len(c))
    if len(c)<40:kill+=c
print('pecas',sorted(tam)[::-1][:12],'graos apagados',len(kill));bmesh.ops.delete(bm,geom=kill,context='VERTS');bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
gn=[g.name for g in o.vertex_groups];g=o.vertex_groups.new(name='_p');cab={i for i,k in enumerate(gn) if 'Head' in k or 'Jaw' in k}
for v in me.vertices:g.add([v.index],.35 if sum(q.weight for q in v.groups if q.group in cab)>.6 else 1.,'REPLACE')
md=o.modifiers.new('d','DECIMATE');md.ratio=TR/len(me.polygons);md.use_collapse_triangulate=True;md.vertex_group='_p';md.vertex_group_factor=1.;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d');me=o.data
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024)
    im.pack()
co,E=arr(o);n=len(co);W0=np.zeros((n,len(o.vertex_groups)))
for v in me.vertices:
    for q in v.groups:W0[v.index,q.group]=q.weight
NOME={'Hips':'Hips','Spine':'Spine','Chest':'Chest','Root':'Hips','Neck':'Neck','Head':'Head','Jaw':'Jaw','NeckGoat':'NeckG','HeadGoat':'HeadG','JawGoat':'JawG'}
for a,s in(('Left','L'),('Right','R')):
    for i in range(1,5):NOME[f'{a}Wing{i}']=f'Wing{i}.{s}'
    for k,v in(('FrontUpper','FUp'),('FrontLower','FLow'),('FrontPaw','FPaw'),('RearUpper','RUp'),('RearLower','RLow'),('RearHock','RHock'),('RearPaw','RPaw')):NOME[a+k]=f'{v}.{s}'
    for i in range(3):NOME[f'{a}FrontPawClaw{i}']=f'FToe.{s}';NOME[f'{a}RearPawClaw{i}']=f'RToe.{s}'
BN=['Root','Hips','Spine','Chest','Neck','Head','Jaw','NeckG','HeadG','JawG']+[f'Wing{i}.{s}' for s in 'LR' for i in range(1,5)]+[f'{k}.{s}' for s in 'LR' for k in('FUp','FLow','FPaw','FToe','RUp','RLow','RHock','RPaw','RToe')]+[f'Tail{i+1:02d}' for i in range(NT)]
ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)));tw=np.zeros(n)
for j,k in enumerate(gn):
    if k.startswith('Tail'):tw+=W0[:,j]
    elif k in NOME:W[:,ix[NOME[k]]]+=W0[:,j]
    else:print('grupo sem destino',k)
W/=np.maximum(W.sum(1)+tw,1e-9)[:,None]
nr=np.zeros(n*3);me.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3)
from pesos_tirano import corte,reamostra,ss
G=graph(co,E);perto=lambda p:np.linalg.norm(co-A(p),axis=1).argmin();dj=lambda i:dijkstra(G,False,[i],min_only=True)
nz_=lambda v:v/np.linalg.norm(v)
def zera(m,k):   # so os ossos de k continuam mandando nos vertices de m
    f=W[m].copy();f[:,[ix[q] for q in k]]=0;W[m]-=f;return f.sum(1)
# cobra da cauda: a cabeca vinha presa a perna de tras e esticava. Refeita pela distancia na superficie ate o focinho
d=dj(perto((.259,.010,.244)));LB=.60;cau=d<LB;C=A([co[cau&(d>=a)&(d<a+.03)].mean(0) for a in np.arange(0,LB,.03)]);C[0]=(.262,.022,.252);BAS=A([.060,.165,.310]);C=np.r_[C[:-1],[A([.105,.215,.315])],[BAS]][::-1]
CAB=.17   # comprimento da cabeca da cobra, rigida
c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];LT=c[-1];k=np.searchsorted(c,LT-CAB);J=A([np.interp(LT-CAB,c,C[:,i]) for i in range(3)]);tb=np.r_[reamostra(np.r_[C[:k],[J]],NT-1),[C[-1]]]
W/=np.maximum(W.sum(1),1e-9)[:,None];sem=W.sum(1)<.5;W[sem]=0;W[sem,ix['Hips']]=1
tr=np.clip((LB+.06-d)/.13,0,1);tr=tr*tr*(3-2*tr);S=LT-np.minimum(d,LT);T=np.zeros((n,NT));T[:,0]=1;seg_=(LT-CAB)/(NT-1)
for i in range(1,NT):
    t=i*seg_;w=.018 if i<NT-1 else .012;a=ss(S,t-w,t+w);T[:,i]=T[:,i-1]*a;T[:,i-1]*=1-a
W*=(1-tr)[:,None]
for i in range(NT):W[:,ix[f'Tail{i+1:02d}']]+=T[:,i]*tr
# asas: corte pela dobra entre a asa e as costas; nada de osso do corpo nas penas
pt=np.full(n,'co')
for s,q in(('L',1),('R',-1)):
    wk=[f'Wing{i}.{s}' for i in range(1,5)];ww=W[:,[ix[k] for k in wk]].sum(1);X=co[:,0]*q;f=(ww>.93)&(X>.14)&(co[:,2]>.15);r=(X<.045)|((ww<.05)&(X<.12))|(co[:,1]<-.10)&(co[:,2]<.44)|(d<LB+.05)|(W[:,[ix[f'{k}.{s}'] for k in('FLow','RLow','RHock','RPaw','FPaw')]].sum(1)>.5)|(W[:,ix['HeadG']]>.6)|(W[:,ix['Head']]>.6)
    a=corte(co,E,nr,f&~r,r,ww>-1);pt[a]='w'+s;x=zera(a,wk);W[a,ix[wk[0]]]+=x;x=zera(~a,[k for k in BN if k not in wk]);W[~a,ix['Chest']]+=x;print('asa',s,int(a.sum()),'x min',round(float(X[a].min()),3),'z min',round(float(co[a,2].min()),3))
# manchas soltas de um osso longe da peca principal
from scipy.sparse.csgraph import connected_components as cc
dm=W.argmax(1);so=np.zeros(n,bool)
for j in range(len(BN)):
    m=dm==j
    if m.sum()<5:continue
    e=E[m[E[:,0]]&m[E[:,1]]];l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1];k=np.bincount(l[m],minlength=l.max()+1);so|=m&(k[l]<.35*k.max())
print('manchas soltas refeitas',int(so.sum()));M_=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();W[so]=0
for _ in range(60):N_=M_@W;N_/=np.maximum(N_.sum(1),1e-9)[:,None];W[so]=N_[so]
W/=W.sum(1)[:,None];jn=np.zeros(n,bool);jn[E[pt[E[:,0]]!=pt[E[:,1]]].ravel()]=True
for _ in range(4):jn[E[jn[E[:,0]]|jn[E[:,1]]].ravel()]=True
W=suaviza(E,W,9,~jn);fixo=(W[:,ix['Head']]>.97)|(W[:,ix['HeadG']]>.97);W=suaviza(E,W,3,fixo)
# garganta e juba de baixo: passagem mais larga entre cabeca, boca e peito, sem mexer em dentes, focinho e labio
rosto=np.zeros(n,bool)
for h,jw in(('Head','Jaw'),('HeadG','JawG')):
    b=OB[{'Jaw':'Jaw','JawG':'JawGoat'}[jw]];f=nz_(b[1]-b[0]);u=(co-b[0])@f;dj_=np.linalg.norm(co-b[0]-u[:,None]*f,axis=1);rosto|=(W[:,ix[h]]+W[:,ix[jw]]>.9)&((W[:,ix[h]]>.9)|(W[:,ix[jw]]>.9)|((co[:,1]<b[0][1])&(dj_<.045)))
W=suaviza(E,W,14,rosto|(W[:,[ix[k] for k in('Head','Jaw','HeadG','JawG')]].sum(1)<.02));W=quatro(W)
OB2={}
for k,v in OB.items():
    if k in NOME:OB2.setdefault(NOME[k],v)
OB2['Hips']=OB['Hips'];TT=lambda p:((p[0]-OX)*SC,(p[1]-OY)*SC,p[2]*SC);PA={'Hips':'Root','Spine':'Hips','Chest':'Spine','Neck':'Chest','Head':'Neck','Jaw':'Head','NeckG':'Chest','HeadG':'NeckG','JawG':'HeadG'}
for s in 'LR':
    PA[f'Wing1.{s}']='Chest';[PA.__setitem__(f'Wing{i}.{s}',f'Wing{i-1}.{s}') for i in(2,3,4)];PA[f'FUp.{s}']='Chest';PA[f'RUp.{s}']='Hips'
    for a,b in(('FUp','FLow'),('FLow','FPaw'),('FPaw','FToe'),('RUp','RLow'),('RLow','RHock'),('RHock','RPaw'),('RPaw','RToe')):PA[f'{b}.{s}']=f'{a}.{s}'
    for k,a in(('F','Front'),('R','Rear')):OB2[f'{k}Toe.{s}']=OB[{'L':'Left','R':'Right'}[s]+a+'PawClaw1']
B=[('Root',None,(0,0,0),(0,0,.08))]+[(k,PA[k],TT(OB2[k][0]),TT(OB2[k][1])) for k in BN[1:] if not k.startswith('Tail')]+[(f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',TT(tb[i]),TT(tb[i+1])) for i in range(NT)]
me.vertices.foreach_set('co',((co-[OX,OY,0])*SC).ravel());me.materials[0].name='Quimera'
pickle.dump(dict(SC=SC,OX=OX,OY=OY,NT=NT),open('qui/med.pkl','wb'));monta(o,B,W,BN,'Quimera','qui/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B))
