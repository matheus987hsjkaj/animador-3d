# Baby Dragon: esqueleto novo e pesos (calor de osso do Blender, com mandibula, cabeca, asas, barriga e pes acertados a mao). uso: python rig_baby.py (le baby/prep.blend, grava baby/rig.blend)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='baby/prep.blend');o=bpy.data.objects['Baby_Dragon'];me=o.data;co,E=arr(o);n=len(co);x,y,z=co.T;ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
NT=8
def reamostra(P,k):
    P=A(P,float);c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,c[-1],k+1);return np.stack([np.interp(t,c,P[:,i]) for i in range(3)],1)
TL=reamostra([(.012,.100,.225),(.050,.175,.195),(.105,.250,.175),(.170,.315,.168),(.240,.372,.172),(.310,.415,.190),(.365,.440,.235),(.392,.452,.280),(.405,.456,.326)],NT)
TR=[(0,.020,.235),(0,.010,.330),(0,.005,.440),(0,.000,.560),(0,-.005,.645),(0,-.030,.880)]
ARM=[(.120,-.025,.555),(.205,-.060,.498),(.275,-.115,.440),(.325,-.170,.385)]
LEG=[(.110,.015,.290),(.178,-.030,.190),(.155,.050,.115),(.205,-.030,.050),(.262,-.072,.022)]
WG=[(.105,.060,.610),(.190,.115,.690),(.262,.105,.830)];DED=dict(A=[(.285,.118,.800),(.385,.158,.715),(.448,.174,.565)],B=[(.272,.122,.785),(.322,.152,.690),(.340,.166,.568)],C=[(.250,.120,.770),(.252,.146,.680),(.243,.152,.566)])
JP=(0,-.105,.683)
B=[('Root',None,(0,0,0),(0,0,.08))]
for i,k in enumerate(('Hips','Spine','Chest','Neck','Head')):B.append((k,B[-1][0],TR[i],TR[i+1]))
B+=[('Jaw','Head',JP,(0,-.205,.585)),('Belly','Root',(0,-.055,.320),(0,-.055,.380))]
for i in range(NT):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',tuple(TL[i]),tuple(TL[i+1])))
for s,q in(('L',1),('R',-1)):
    f=lambda p:(p[0]*q,p[1],p[2])
    for P,N,pai in((ARM,('UpperArm','Forearm','Hand'),'Chest'),(LEG,('Thigh','Shin','Foot','Toes'),'Hips'),(WG,('Wing1','Wing2'),'Chest')):
        for i,k in enumerate(N):B.append((f'{k}.{s}',pai if i==0 else f'{N[i-1]}.{s}',f(P[i]),f(P[i+1])))
    for d,P in DED.items():
        for i in(1,2):B.append((f'Wing{d}{i}.{s}',f'Wing2.{s}' if i==1 else f'Wing{d}1.{s}',f(P[i-1]),f(P[i])))
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)}
# pesos por calor
ar=bpy.data.armatures.new('t');rg=bpy.data.objects.new('t',ar);bpy.context.scene.collection.objects.link(rg);bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for k,p,h,t in B:
    e=ar.edit_bones.new(k);e.head=h;e.tail=t;e.use_deform=k not in('Root','Belly','Jaw')
    if p:e.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.select_all(action='DESELECT')
# copia aumentada 10x e sem faces degeneradas: o calor falha em malha pequena
q=o.copy();q.data=me.copy();bpy.context.scene.collection.objects.link(q);q.scale=rg.scale=(10,10,10);bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces)
print('copia: nao manifold',sum(not e.is_manifold for e in bm.edges));bm.to_mesh(q.data);bm.free();q.select_set(True);rg.select_set(True);bpy.ops.object.transform_apply(scale=True,location=False,rotation=False);bpy.context.view_layer.objects.active=rg;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
WQ=np.zeros((len(q.data.vertices),len(BN)));gi=[ix[g.name] for g in q.vertex_groups]
for v in q.data.vertices:
    for g in v.groups:WQ[v.index,gi[g.group]]=g.weight
from scipy.spatial import cKDTree
W=WQ[cKDTree(arr(q)[0]/10).query(co)[1]];bpy.data.objects.remove(q)
s_=W.sum(1);print('sem calor',int((s_<.5).sum()))
bad=s_<.5
if bad.any():
    W[bad]=W[~bad][cKDTree(co[~bad]).query(co[bad])[1]]
W/=W.sum(1)[:,None]
# --- regioes
AL,AR_=[A([ix[k] for k in BN if k.startswith('Wing') and k.endswith(s)]) for s in'LR'];lado=np.where(x>0,1,-1)
def grupo(m,ks):  # nestes vertices so valem estes ossos
    w=np.zeros((m.sum(),len(BN)));j=[ix[k] for k in ks];w[:,j]=W[m][:,j];t=w.sum(1);ok=t>1e-3;w[ok]/=t[ok][:,None];return w,ok
def so(m,ks,reserva):
    w,ok=grupo(m,ks);w[~ok]=0;w[~ok,ix[reserva]]=1;W[m]=w
# asa: tudo atras do ombro e fora do corpo
ax=abs(x);asa=(y>.045)&(z>.555)&(ax>.105+np.clip(.62-z,0,.1)*.2)&~((ax<.13)&(z<.60)&(y<.075))
for s,q in(('L',1),('R',-1)):
    m=asa&(x*q>0);r=ss(ax,.105,.150)   # raiz mistura com o peito
    k=[b for b in BN if b.startswith('Wing') and b.endswith(s)];w,ok=grupo(m,k);w[~ok]=0;w[~ok,ix['Wing1.'+s]]=1;c=np.zeros_like(w);c[:,ix['Chest']]=1;W[m]=w*r[m][:,None]+c*(1-r[m])[:,None]
W[~asa]=np.where(np.char.startswith(A(BN),'Wing')[None],0,W[~asa]);t=W.sum(1);W[t<1e-3,ix['Chest']]=1;W/=W.sum(1)[:,None]
# cabeca: acima do queixo tudo e cabeca; a pele do pescoco mistura
queixo=.62+(y+.11)*.66-.004;face=(y<-.113)&(z>queixo)&(z>.555)&(ax<.16);h=np.where(face,1.,ss(z,.600,.668));cb=(z>.56)&~asa&((ax<.105+ss(z,.62,.66)*.06))&(y<.10)
tor=np.zeros(n);tor[cb]=h[cb];tor[(z>.70)&~asa]=1
nk=np.zeros_like(W);u=ss(z,.525,.600);nk[:,ix['Neck']]=u;nk[:,ix['Chest']]=1-u
m=cb|((z>.70)&~asa);base=W.copy();perto=cb&(z<.62)&~face;base[cb]=nk[cb]*.0+W[cb]
base[:,ix['Head']]=0;t=base.sum(1);base[t<1e-3]=nk[t<1e-3];base/=base.sum(1)[:,None];H_=np.zeros_like(W);H_[:,ix['Head']]=1;W=np.where(m[:,None],base*(1-tor)[:,None]+H_*tor[:,None],base)
# mandibula: abaixo da linha do meio da boca, na frente do canto
LZ=np.interp(-y,[.10,.11,.14,.16,.19,.21,.24],[.683,.683,.680,.668,.635,.617,.600]);abaixo=ss(LZ-z,-.004,.004);fr=ss(-y,.108,.150)*(ss(-y,.12,.165)*ss(ax,.07,.10)+1-ss(ax,.07,.10));jw=abaixo*fr*face
# cavidade da boca: fundo mistura
W[:,ix['Jaw']]=0;W=W*(1-jw)[:,None];W[:,ix['Jaw']]+=jw
# o ombro nao puxa o peitoral nem a barriga
f_=ss(ax,.078,.128)
for s in 'LR':
    j=ix['UpperArm.'+s];t=W[:,j]*(1-f_);W[:,j]-=t;W[:,ix['Chest']]+=t
# pernas: pe e garras pelo plano; cauda nao pega perna nem o contrario
TA=[f'Tail{i+1:02d}' for i in range(NT)]
for s,q in(('L',1),('R',-1)):
    m=(x*q>0)&(z<.125)&(y<.14)&(ax>.055);P=[A(p)*[q,1,1] for p in LEG];d=P[4]-P[3];d=d*[1,1,0];d/=np.linalg.norm(d);to=ss((co-P[3])@d,-.022,.022);pe=1-ss(z,.085+.0,.135)
    w=np.zeros((m.sum(),len(BN)));w[:,ix['Toes.'+s]]=(pe*to)[m];w[:,ix['Foot.'+s]]=(pe*(1-to))[m];r=W[m].copy()
    for k in('Toes.','Foot.'):r[:,ix[k+s]]=0
    t=r.sum(1);r[t<1e-3,ix['Shin.'+s]]=1;r/=r.sum(1)[:,None];W[m]=w+r*(1-pe)[m][:,None]
W0=W.copy()
W=limpa(E,W,mn=20)
# suaviza fora dos labios e das garras
labio=((jw>.02)&(jw<.98))|(face&(z>.56)&(z<.71)&(ax<.105));W=suaviza(E,W,np.where(labio,0,5),np.zeros(n,bool))
garra=(z>.88);
# barriga: folha que incha na respiracao e no sopro
b=np.exp(-((x/.085)**2+((z-.325)/.085)**2))*ss(-y,.05,.12)*(y<0);b*=(W[:,[ix[k] for k in('Hips','Spine','Chest')]].sum(1)>.6);W*=(1-.9*b)[:,None];W[:,ix['Belly']]+=.9*b
W=quatro(W);np.savez('baby/w.npz',W=W,co=co,E=E,BN=BN,jw=jw);
monta(o,B,W,BN,'Baby_Dragon','baby/rig.blend');print('ossos',len(B),dict(zip(BN,np.bincount(W.argmax(1),minlength=len(BN)).tolist())))
