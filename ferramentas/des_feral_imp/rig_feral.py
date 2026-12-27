import sys;sys.path.insert(0,'/root/w')
from riglib import *
bpy.ops.wm.open_mainfile(filepath='feral/a.blend');o=bpy.data.objects['Des_Feral_Imp']
# --- boca: corta os dentes que ligam as duas arcadas e faz pontas
P0,P1=A([-.0,-.297,.606]),A([.01,-.349,.559]);d=(P1-P0)/np.linalg.norm(P1-P0);nx=A([1,0,0.]);up=np.cross(d,nx);up/=np.linalg.norm(up);up*=np.sign(up[2]);print('plano boca',up)
bm=bmesh.new();bm.from_mesh(o.data);uvl=bm.loops.layers.uv.active
s=lambda v:(A(v)-P0)@d;h=lambda v:(A(v)-P0)@up
fs=[f for f in bm.faces if all(-.012<s(v.co) and s(v.co)<.12 and abs(h(v.co))<.05 and abs(v.co.x)<.12 for v in f.verts)]
fs=[f for f in fs if all(s(v.co)>.006 for v in f.verts)]
r=bmesh.ops.bisect_plane(bm,geom=fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts}),plane_co=Vector(P0),plane_no=Vector(up),dist=1e-5)
ce=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and all(s(v.co)>-.002 for v in e.verts)]
print('arestas do corte',len(ce),'s',[round(min(s(v.co) for e in ce for v in e.verts),3),round(max(s(v.co) for e in ce for v in e.verts),3)])
# contornos do corte
cc_=[];seen=set();S=set(ce)
for e0 in ce:
    if e0 in seen:continue
    st=[e0];seen.add(e0);lp=[]
    while st:
        e=st.pop();lp.append(e)
        for v in e.verts:
            for g in v.link_edges:
                if g in S and g not in seen:seen.add(g);st.append(g)
    vs={v for e in lp for v in e.verts};c=sum((v.co for v in vs),Vector())/len(vs);cc_.append(lp);print(len(lp),'fechado',all(sum(g in S for g in v.link_edges)==2 for v in vs),[round(x,3) for x in c],'s',round(s(c),3),'raio',round(max((v.co-c).length for v in vs),4))
bmesh.ops.split_edges(bm,edges=ce)
bd=[e for e in bm.edges if len(e.link_faces)==1]
def bico(c,vs):
    f=next(iter(vs[0].link_faces));m=sum((h(f2.calc_center_median()) for v in vs for f2 in v.link_faces),0.);q=1 if m<0 else -1  # peca de baixo aponta para cima
    return Vector(up*q*.006)
print('tampas',tampa(bm,uvl,bd,0,bico));bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
bm.to_mesh(o.data);bm.free();print(o.data.validate(verbose=False))
co,E=arr(o);col=color(o);n=len(co);x,y,z=co.T;r,g,b=col.T
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(-.0,.11,.39),(0,.095,.47)),('Spine','Hips',(0,.095,.48),(-.005,.085,.58)),('Chest','Spine',(-.005,.08,.58),(-.03,.01,.70)),
 ('Neck1','Chest',(-.045,-.025,.735),(-.052,-.115,.75)),('Neck2','Neck1',(-.052,-.115,.75),(-.046,-.205,.735)),('Head','Neck2',(-.046,-.205,.735),(0,-.36,.59)),('Jaw','Head',(-.02,-.255,.625),(0,-.325,.52)),
 ('Ear.L','Head',(.045,-.232,.738),(.21,-.224,.81)),('Ear.R','Head',(-.115,-.283,.708),(-.25,-.35,.757)),
 ('Shoulder.L','Chest',(.02,.03,.69),(.16,.01,.675)),('UpperArm.L','Shoulder.L',(.165,.005,.675),(.272,-.085,.602)),('Forearm.L','UpperArm.L',(.272,-.085,.602),(.333,-.150,.55)),('Hand.L','Forearm.L',(.333,-.150,.55),(.30,-.235,.49)),
 ('Shoulder.R','Chest',(-.06,.01,.66),(-.175,-.035,.64)),('UpperArm.R','Shoulder.R',(-.18,-.04,.64),(-.217,-.108,.49)),('Forearm.R','UpperArm.R',(-.217,-.108,.49),(-.238,-.17,.378)),('Hand.R','Forearm.R',(-.238,-.17,.378),(-.245,-.225,.30)),('Fingers.R','Hand.R',(-.247,-.222,.302),(-.25,-.235,.22)),
 ('Thigh.L','Hips',(.075,.11,.355),(.225,.07,.235)),('Shin.L','Thigh.L',(.225,.07,.235),(.14,.18,.225)),('Foot.L','Shin.L',(.14,.18,.225),(.228,.155,.085)),('Toes.L','Foot.L',(.228,.155,.085),(.30,.15,.02)),
 ('Thigh.R','Hips',(-.075,.10,.355),(-.20,-.04,.255)),('Shin.R','Thigh.R',(-.20,-.04,.255),(-.14,.065,.215)),('Foot.R','Shin.R',(-.14,.065,.215),(-.20,-.01,.105)),('Toes.R','Foot.R',(-.20,-.01,.105),(-.24,-.078,.035))]
TP=[(-.03,.135,.40),(-.10,.205,.435),(-.17,.208,.453),(-.235,.204,.43),(-.258,.213,.375),(-.255,.238,.326),(-.239,.267,.274),(-.215,.30,.23),(-.193,.324,.204)]
for i in range(8):B.append((f'Tail{i+1}','Hips' if i==0 else f'Tail{i}',TP[i],TP[i+1]))
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};H={q[0]:A(q[2],float) for q in B};T={q[0]:A(q[3],float) for q in B}
ds=np.stack([seg(co,H[k],T[k])[0] for k in BN],1);tt=np.stack([seg(co,H[k],T[k])[1] for k in BN],1);ds[:,0]=9
# sementes: meio de cada osso; torso e cabeca com caixas
near=ds.argmin(1);rad={'Hips':.12,'Spine':.12,'Chest':.16,'Neck1':.10,'Neck2':.10,'Head':.10,'Thigh.L':.085,'Thigh.R':.085}
sd={k:(near==ix[k])&(tt[:,ix[k]]>.3)&(tt[:,ix[k]]<.72)&(ds[:,ix[k]]<rad.get(k,.07)) for k in BN if k!='Root'}
hd=lambda p:(p-P0)@d;hh=(co-P0)@up;ss=(co-P0)@d
jaw=(hh<-.004)&(ss>.0)&(abs(x)<.12)&(y<-.27)&(z>.45);sd['Jaw']=jaw
sd['Head']=(hh>.004)&(ss>-.01)&(abs(x)<.1)&(y<-.27)|((z>.76)&(y<-.2)&(abs(x+.04)<.03))|((y<-.24)&(y>-.33)&(abs(x+.02)<.09)&(z>.66)&(z<.75))
sd['Ear.L']=(x>.085)&(y<-.19)&(z>.72);sd['Ear.R']=(x<-.15)&(y<-.27)&(z>.68)
sd['Fingers.R']=(x<-.17)&(y<-.15)&(z<.285);sd['Hand.R']=(near==ix['Hand.R'])&(z>.315)&(z<.36)
sd['Hand.L']=(x>.27)&(y<-.175)&(z<.60)
for s_ in'LR':sd['Toes.'+s_]=(ds[:,ix['Toes.'+s_]]<.09)&(tt[:,ix['Toes.'+s_]]>.35)&(near==ix['Toes.'+s_])
for k in sd:
    if sd[k].sum()<5:print('POUCA SEMENTE',k,sd[k].sum())
K,l,_=rotula(co,E,sd);W=np.zeros((n,len(BN)));W[np.arange(n),[ix[K[i]] for i in l]]=1;W=limpa(E,W)
light=(col.min(1)>.33)&(b>r*.95)   # chifres e garras
rig=np.zeros(n,bool)
it=np.full(n,9);dm=W.argmax(1)
for k,v in {'Jaw':3,'Head':6,'Ear.L':5,'Ear.R':5,'Toes.L':4,'Toes.R':4,'Fingers.R':4,'Hand.R':5,'Hand.L':5}.items():it[dm==ix[k]]=v
for k in('Hips','Spine','Chest','Neck1','Neck2','Shoulder.L','Shoulder.R'):it[dm==ix[k]]=14
teeth=(ss>.0)&(abs(hh)<.03)&(y<-.29)&(abs(x)<.1);rig|=teeth
W=suaviza(E,W,it,rig)
lc=comps(E,light);sz=np.bincount(lc[light],minlength=lc.max()+1)
for c in np.where(sz>12)[0]:
    m=light&(lc==c);a=co[m]
    if a[:,2].max()<.62 and a[:,2].max()>.45 and a[:,1].max()<-.28:continue
    bd=E[m[E[:,0]]!=m[E[:,1]]];bv=np.unique(bd[np.where(m[bd])]);w=W[bv].mean(0)
    if a[:,2].min()<.12 and a[:,2].mean()<.12:w=np.eye(len(BN))[ix['Toes.L' if a[:,0].mean()>0 else 'Toes.R']]
    W[m]=w;print('rigido',m.sum(),a.mean(0).round(2),BN[w.argmax()],w.max().round(2))
W=quatro(W);np.save('feral/lab.npy',W.argmax(1));np.savez('feral/w.npz',W=W,BN=BN)
print({k:int((W.argmax(1)==i).sum()) for i,k in enumerate(BN)})
monta(o,B,W,BN,'Des_Feral_Imp','feral/rig.blend')
