# Mago Negro: junta as 33 pecas em uma malha com um atlas so, deixa o corpo 10% mais alto (mais pernas), fecha os tornozelos e refaz os ossos. in/mago.glb -> mago/rig.blend
import sys;sys.path.insert(0,'/root/w')
import bpy,bmesh,numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator as PC
A=np.array
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/root/w/in/mago.glb')
rg0=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
PE=sorted([o for o in bpy.data.objects if o.type=='MESH' and 'part' in o.name],key=lambda o:int(o.name.split('_')[-1]))
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from rosto import pinta;pinta(PE)
HB={b.name:A(rg0.matrix_world@b.head_local) for b in rg0.data.bones};TB={b.name:A(rg0.matrix_world@b.tail_local) for b in rg0.data.bones};PB={b.name:b.parent and b.parent.name for b in rg0.data.bones}
# ---- altura: pernas crescem mais que o tronco; rosto e maos mantem o tamanho
CX=.012   # eixo do corpo no arquivo original
fz=PC([-.05,0,.09,.46,.71,.79,.88,1.01],[-.05,0,.092,.520,.788,.8715,.9615,1.111]);PU=.552
fb=lambda z:np.where(z>PU,fz(z),fz(PU)+(z-PU))   # do punho para baixo a mao so desce junto
G0=A([-.2175,-.0635,.5205]);G1=G0-[CX,0,0];G1[2]=float(fb(G0[2]));KS=1.10   # ponto em que a mao segura o cajado
def mapa(p,tipo):
    p=A(p,float).reshape(-1,3)
    if tipo=='cajado':return G1+(p-G0)*KS
    q=p-[CX,0,0];q[:,2]=fb(p[:,2]) if tipo=='braco' else fz(p[:,2]);return q
tipo=lambda i:'cajado' if i in(3,25,28) else 'braco' if i in(0,6,19,20) else 'corpo'
# ---- atlas 2048
N_=2048;info=[]
for i,o in enumerate(PE):
    me=o.data;uv=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);t=uv.reshape(-1,3,2);d1,d2=t[:,1]-t[:,0],t[:,2]-t[:,0];ua=abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()/2;ar=sum(p.area for p in me.polygons)
    im=[n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0];info.append((uv,im,np.sqrt(ar/ua)*{13:1.9,25:1.5,30:1.3,4:1.2,3:.85,0:1.15,6:1.15,14:1.3,15:1.3}.get(i,1.),im.size[0]))
def empacota(k):
    s=[max(24,min(int(k*q[2]),q[3]*1.0)) for q in info];s=[int(v) for v in s];od=sorted(range(len(s)),key=lambda i:-s[i]);sky=[(0,0,N_)];pos={}
    for i in od:   # contorno: encaixa cada quadrado no lugar mais baixo
        w=s[i];best=None
        for a in range(len(sky)):
            x=sky[a][0]
            if x+w>N_:break
            y=max(h for (x0,h,l) in sky if x0<x+w and x0+l>x)
            if y+w<=N_ and (best is None or y<best[1]):best=(x,y)
        if best is None:return None
        x,y=best;pos[i]=(x,y,w);n=[]
        for (x0,h,l) in sky:
            if x0<x:n.append((x0,h,min(l,x-x0)))
            if x0+l>x+w:n.append((max(x0,x+w),h,x0+l-max(x0,x+w)))
        n.append((x,y+w,w));sky=sorted(q for q in n if q[2]>0)
    return pos
lo,hi=100,20000
while hi-lo>10:
    m=(lo+hi)/2
    if empacota(m):lo=m
    else:hi=m
pos=empacota(lo);AT=np.zeros((N_,N_,3),np.float32);print('ocupacao do atlas',round(sum(p[2]**2 for p in pos.values())/N_**2,2),{i:p[2] for i,p in sorted(pos.items())})
for i,(x,y,w) in pos.items():
    im=info[i][1].copy();b=3;c=w-2*b;im.scale(c,c);px=np.empty(c*c*4,np.float32);im.pixels.foreach_get(px);AT[y:y+w,x:x+w]=np.pad(px.reshape(c,c,4)[...,:3],((b,b),(b,b),(0,0)),'edge')
# ---- ossos novos
NM={'Root':'Root','Hips':'Hips','Spine':'Spine','Chest':'Chest','UpperChest':'Chest','Neck':'Neck','Head':'Head','Staff':'Staff'}
for l,s in(('Left','L'),('Right','R')):
    for a,b in(('Shoulder','Shoulder'),('UpperArm','UpperArm'),('LowerArm','Forearm'),('ForearmTwist','Twist'),('Hand','Hand'),('UpperLeg','Thigh'),('LowerLeg','Shin'),('Foot','Foot'),('Toes','Toes'),('Skirt01','SkF1'),('Skirt02','SkF2'),('Skirt31','SkB1'),('Skirt32','SkB2')):NM[l+a]=b+'.'+s
    for f in('Index','Middle','Ring','Little','Thumb'):
        for j,k in enumerate(('Proximal','Intermediate','Distal')):NM[l+f+k]=f'{f}{j+1}.{s}'
mb=lambda n,w:mapa((HB if w=='h' else TB)[n],'braco' if any(k in n for k in('LowerArm','Hand','Forearm','Index','Middle','Ring','Little','Thumb')) else 'corpo')[0]
B=[('Root',None,A([0,0,0.]),A([0,0,.1]))]
def osso(n,p,h,t):B.append((n,p,A(h,float),A(t,float)))
for n in('Hips','Spine','Chest','Neck','Head'):osso(n,{'Hips':'Root','Spine':'Hips','Chest':'Spine','Neck':'Chest','Head':'Neck'}[n],mb(n,'h'),mb('UpperChest' if n=='Chest' else n,'t'))
for l,s,q in(('Left','L',1),('Right','R',-1)):
    for a in('Shoulder','UpperArm','LowerArm','ForearmTwist','Hand','UpperLeg','LowerLeg','Foot','Toes'):
        n=l+a;b=NM[n];p=NM[PB[n]] if PB[n] else None;h,t=mb(n,'h'),mb(n,'t')
        if a=='LowerArm':t=mb(l+'Hand','h')
        osso(b,p,h,t)
    if l=='Left':
        for f in('Index','Middle','Ring','Little','Thumb'):
            for k in('Proximal','Intermediate','Distal'):n=l+f+k;osso(NM[n],NM[PB[n]],mb(n,'h'),mb(n,'t'))
    for a,b in(('0','F'),('3','B')):   # pano: 3 trechos por faixa
        h1,h2,t2=mb(f'{l}Skirt{a}1','h'),mb(f'{l}Skirt{a}2','h'),mb(f'{l}Skirt{a}2','t');h3=(h2+t2)/2
        osso(f'Sk{b}1.{s}','Hips',h1,h2);osso(f'Sk{b}2.{s}',f'Sk{b}1.{s}',h2,h3);osso(f'Sk{b}3.{s}',f'Sk{b}2.{s}',h3,t2)
    osso('Pad.'+s,'Shoulder.'+s,(.050*q,.035,.805),(.17*q,.035,.850));osso('Hair.'+s,'Head',(.032*q,-.040,.905),(.032*q,-.045,.775))
osso('Staff','Hand.R',G1,G1+mapa([[-.244,-.085,.800]],'cajado')[0]*0+A([0,0,.06]))
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};st=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
# ---- malha unica
V=[];F=[];U=[];WW=[];PC_=[];k0=0
for i,o in enumerate(PE):
    me=o.data;co=A([o.matrix_world@v.co for v in me.vertices]);g=[NM[x.name] for x in o.vertex_groups];W=np.zeros((len(co),len(BN)))
    for v in me.vertices:
        for q in v.groups:
            n=g[q.group]
            if n not in ix:n='Hand.R'
            W[v.index,ix[n]]+=q.weight
    x,y,z=(co-[CX,0,0]).T;a=abs(x)
    def move(k,w,de=None):
        w=np.broadcast_to(w,(len(co),))
        if de is None:W[:]*=(1-w)[:,None];W[:,ix[k]]+=w
        else:
            for d_ in de:m=W[:,ix[d_]]*w;W[:,ix[d_]]-=m;W[:,ix[k]]+=m
    for s,q in(('L',1),('R',-1)):
        lado=x*q>0
        if i==8:   # ombreira grande: centro no peito, abas nas ombreiras
            if s=='L':W[:]=0;W[:,ix['Chest']]=1
            move('Pad.'+s,st((x*q-.045)/.055)*lado)
        if i==(17 if s=='L' else 18):W[:]=0;W[:,ix['Chest']]=1;move('Pad.'+s,st((x*q-.045)/.055))
        if i==(14 if s=='L' else 15):W[:]=0;W[:,ix['Head']]=1;move('Hair.'+s,st((.838-z)/.05))
        for b in'FB':move(f'Sk{b}3.{s}',st((.265-z)/.09),[f'Sk{b}2.{s}'])
    if i==13:W[:]=0;W[:,ix['Neck']]=1;move('Head',st((z-.762)/.016))   # rosto inteiro preso so na cabeca: nao estica
    if i in(26,27,31,32):W[:]=0;W[:,ix['Chest']]=1
    if i==26:move('Head',st((z-.735)/.045)*.9);move('Neck',st((z-.715)/.03)*(1-st((z-.75)/.03))*.5)
    if i in(16,29):W[:]=0;W[:,ix['Head']]=1   # capuz acompanha a cabeca
    if i==29:move('Chest',st((.785-z)/.03)*.6)
    p=mapa(co,tipo(i));uv=info[i][0];x0,y0,w=pos[i];uv=(A([x0,y0])+3+np.clip(uv,0,1)*(w-6))/N_
    V.append(p);WW.append(W);L=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',L);F.append(L.reshape(-1,3)+k0);U.append(uv);PC_.append(np.full(len(p),i));k0+=len(p)
# tornozelos: no original havia um vao entre a canela e o pe
for pi_,s in((1,'R'),(7,'L')):
    m_=1 if s=='L' else -1;c1,c0=A([.0125+m_*.1062,.029,.137]),A([.0125+m_*.1150,.033,.072]);n=10;p=[];w=[];rs=[(.0,.0150),(.33,.0140),(.66,.0142),(1,.0160)]
    fx,fy=pos[pi_][0],pos[pi_][1];tp=AT[fy+3:fy+pos[pi_][2]-3,fx+3:fx+pos[pi_][2]-3];lum=tp.sum(2);bl=(tp[...,2]>tp[...,0]*1.5)&(abs(lum-np.median(lum[tp[...,2]>tp[...,0]*1.5]))<.06);ys,xs=np.where(bl);j=len(ys)//2;uv0=A([(fx+3+xs[j]+.5)/N_,(fy+3+ys[j]+.5)/N_])
    for t,r in rs:
        c=c0+(c1-c0)*t
        for a in range(n):p.append(c+A([np.cos(2*np.pi*a/n)*r,np.sin(2*np.pi*a/n)*r*1.1,0]));q=np.zeros(len(BN));q[ix['Foot.'+s]]=1-t;q[ix['Shin.'+s]]=t;w.append(q)
    f=[]
    for j in range(3):
        for a in range(n):b_=j*n+a;c_=j*n+(a+1)%n;f+=[(b_,c_,c_+n),(b_,c_+n,b_+n)]
    V.append(mapa(p,'corpo'));WW.append(A(w));F.append(A(f)+k0);U.append(np.tile(uv0,(len(f)*3,1)));PC_.append(np.full(len(p),40));k0+=len(p)
V,W,F,U,PC_=np.concatenate(V),np.concatenate(WW),np.concatenate(F),np.concatenate(U),np.concatenate(PC_)
V[:,2]-=V[np.isin(PC_,(1,7))][:,2].min()
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
for c in(bpy.data.meshes,bpy.data.armatures,bpy.data.materials,bpy.data.images,bpy.data.actions):
    for q in list(c):c.remove(q)
me=bpy.data.meshes.new('Mago_Negro');me.from_pydata(V.tolist(),[],F.tolist());me.uv_layers.new(name='UVMap').data.foreach_set('uv',U.ravel())
o=bpy.data.objects.new('Mago_Negro',me);bpy.context.scene.collection.objects.link(o)
np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W[W<.01]=0;W=W/W.sum(1)[:,None]
for j,n in enumerate(BN):
    vg=o.vertex_groups.new(name=n)
    for i in np.where(W[:,j]>.004)[0]:vg.add([int(i)],float(W[i,j]),'REPLACE')
at=me.attributes.new('peca','INT','POINT');at.data.foreach_set('value',PC_.astype(np.int32))
bm=bmesh.new();bm.from_mesh(me);n0=len(bm.verts);la=bm.verts.layers.int['peca']
for i in np.unique(PC_):bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v[la]==i],dist=1e-5)
bm.to_mesh(me);print('vertices',n0,'->',len(bm.verts));bm.free()
me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=np.radians(42))
im=bpy.data.images.new('mago_BaseColor',N_,N_);im.pixels.foreach_set(np.dstack([AT,np.ones((N_,N_),np.float32)]).ravel());im.pack()
m=bpy.data.materials.new('Mago_Negro');m.use_nodes=True;m.use_backface_culling=False;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9;b.inputs['Metallic'].default_value=0;me.materials.append(m)
ar=bpy.data.armatures.new('Mago_Negro_Rig');rg=bpy.data.objects.new('Mago_Negro_Rig',ar);bpy.context.scene.collection.objects.link(rg);bpy.context.view_layer.objects.active=rg;bpy.ops.object.mode_set(mode='EDIT')
for n,p,h,t in B:
    e=ar.edit_bones.new(n);e.head=h;e.tail=t if np.linalg.norm(t-h)>.004 else h+A([0,0,.02])
    if p:e.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');o.parent=rg;o.modifiers.new('Armature','ARMATURE').object=rg
co=A([v.co for v in me.vertices]);print('altura',co.min(0).round(3),co.max(0).round(3),'triangulos',len(me.polygons),'max pesos',max(len(v.groups) for v in me.vertices),'sem peso',sum(len(v.groups)==0 for v in me.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/root/w/mago/rig.blend')
for b in rg.data.bones:print(b.name,A(b.head_local).round(3)) if '1' not in b.name else 0
