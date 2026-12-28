# Thunder Dragon, parte 2: abre a boca na linha do labio e refaz esqueleto e pesos. uso: python rig_trovao.py (depois de rig_trovao1.py)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from linha_trovao import PC,RC,S0,curva_s
from scipy.sparse.csgraph import maximum_flow
ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
bpy.ops.wm.open_mainfile(filepath='trovao/a.blend');o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;me=o.data
z_=np.load('trovao/a.npz');lb=z_['l'];s=z_['s']
# referencial da cabeca, medido pelos dois olhos: f para o focinho, l para a esquerda do monstro, u para cima
HO=A([-.0686,-.110,.830]);HF=A([-.4869,-.4590,-.7431]);HU=A([-.5304,-.5205,.6691]);HL=A([.694,-.72,-.01]);HF,HU,HL=[v/np.linalg.norm(v) for v in(HF,HU,HL)]
hd=lambda c:np.c_[(c-HO)@HF,(c-HO)@HL,(c-HO)@HU]
iH=lambda q:HO+q[0]*HF+q[1]*HL+q[2]*HU
im=[i for i in bpy.data.images if 'BaseColor' in i.name][0];w_,h_=im.size;px=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h_,w_,4)
# --- boca: corte minimo entre o labio verde e o queixo azulado
co,E=arr(o);n=len(co);F=A([p.vertices[:] for p in me.polygons]);U=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',U);U=U.reshape(-1,3,2)
q=hd(co);fq=q[F].mean(1);cor=np.zeros((len(F),3))
for b in((.33,.33,.34),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45)):t=(U*A(b)[None,:,None]).sum(1);cor+=px[(t[:,1]*h_).astype(int)%h_,(t[:,0]*w_).astype(int)%w_,:3]/7
az=cor[:,2]/np.maximum(cor[:,1],.02);CX=-.022
reg=(lb[F]==0).all(1)&(fq[:,0]>CX)&(fq[:,2]<.02);ri=-np.ones(len(F),int);ri[reg]=np.arange(reg.sum());m=reg.sum()
nf=np.cross(co[F[:,1]]-co[F[:,0]],co[F[:,2]]-co[F[:,0]]);nf/=np.linalg.norm(nf,axis=1)[:,None]+1e-12
sup=reg&((fq[:,2]>-.036)|(fq[:,0]>.099)|((az<.50)&(fq[:,2]>-.046)));inf=reg&((fq[:,2]<-.066)|((az>.66)&(fq[:,2]<-.050)&(fq[:,0]<.090)))&~sup
ed={};r=[];c=[];k=[]
for i in np.where(reg)[0]:
    for a,b in((0,1),(1,2),(2,0)):
        e=tuple(sorted((F[i,a],F[i,b])))
        if e in ed:
            j=ed[e];L=np.linalg.norm(co[e[0]]-co[e[1]]);d=abs(az[i]-az[j]);cc_=((co[F[j]].mean(0)-co[F[i]].mean(0))@nf[i])   # >0: dobra concava
            w=L*np.exp(-5*d)*(.35 if cc_>2e-4 else 1.);v=int(w*1e6)+20;r+=[ri[i],ri[j]];c+=[ri[j],ri[i]];k+=[v,v]
        else:ed[e]=i
for g,(a,b) in((sup,(m,None)),(inf,(None,m+1))):
    for i in ri[g]:r.append(a if a is not None else i);c.append(b if b is not None else i);k.append(10**8)
G=coo_matrix((A(k,np.int32),(r,c)),(m+2,m+2)).tocsr();fl=maximum_flow(G,m,m+1);R_=G-fl.flow;R_.data[R_.data<=0]=0;R_.eliminate_zeros()
from scipy.sparse.csgraph import breadth_first_order as bfo
vis=bfo(R_,m,True,False);cim=np.zeros(m+2,bool);cim[vis]=True;FL=np.zeros(len(F),int);FL[reg]=np.where(cim[:m],1,2)
print('boca: faces labio',(FL==1).sum(),'queixo',(FL==2).sum())
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();uvl=bm.loops.layers.uv.active;lay=bm.verts.layers.int.new('boca');orig=bm.verts.layers.int.new('orig')
for v in bm.verts:v[orig]=v.index
FT={f:FL[f.index] for f in bm.faces};ce=[e for e in bm.edges if len(e.link_faces)==2 and {FT[f] for f in e.link_faces}=={1,2}]
S=set(ce);best=[];seen=set()
for e0 in ce:
    if e0 in seen:continue
    st=[e0];seen.add(e0);lp=[]
    while st:
        e=st.pop();lp.append(e)
        for v in e.verts:
            for g in v.link_edges:
                if g in S and g not in seen:seen.add(g);st.append(g)
    if len(lp)>len(best):best=lp
cnt={}
for e in best:
    for v in e.verts:cnt[v]=cnt.get(v,0)+1
print('arestas do corte',len(ce),'cadeia',len(best),'pontas',[hd(A(v.co)[None])[0].round(3).tolist() for v,i in cnt.items() if i==1],'nos',sum(i>2 for i in cnt.values()))
bmesh.ops.split_edges(bm,edges=best);bd=[e for e in bm.edges if len(e.link_faces)==1 and FT.get(e.link_faces[0]) in(1,2)]
lado={}
for e in bd:
    for v in e.verts:lado.setdefault(v,set()).add(FT[e.link_faces[0]])
print('borda',len(bd),'cantos',sum(len(x)==2 for x in lado.values()))
lum=lambda u:float(px[int(u.y*h_)%h_,int(u.x*w_)%w_,:3].sum())
UE=min([l[uvl].uv.copy() for f in bm.faces for l in f.loops if np.linalg.norm(A(l.vert.co)-HO)<.12],key=lum)
novo={}
for v,x in lado.items():
    p=hd(A(v.co)[None])[0];canto=len(x)==2;r_=[v]
    for t,(kl,dv,rec) in enumerate(((.80,.004,.006),(.45,.010,.010),(-.03,.013,.014))):
        sg=0 if canto else 1 if 1 in x else -1;vv=-.047+(p[2]+.047)*(.75,.4,.2)[t]+sg*dv
        u=bm.verts.new(iH((min(p[0]-rec*(p[0]>.05),.088 if sg<0 else .094),p[1]*kl,vv)));u[lay]=3 if canto else 1 if sg>0 else 2;u[orig]=-1;r_.append(u)
    novo[v]=r_
for e in bd:
    l=e.link_loops[0];a,b=l.vert,l.link_loop_next.vert
    for i in range(3):
        g=[novo[b][i],novo[a][i],novo[a][i+1],novo[b][i+1]]
        if len(set(g))==4:
            f=bm.faces.new(g);f.smooth=True;f.material_index=0
            for l2 in f.loops:l2[uvl].uv=UE
# fundo da garganta: liga os dois cantos
K_=[v for v,x in lado.items() if len(x)==2]
if len(K_)==2:
    a,b=[novo[v] for v in K_]
    for i in range(3):
        f=bm.faces.new([a[i],a[i+1],b[i+1],b[i]]);f.smooth=True
        for l2 in f.loops:l2[uvl].uv=UE
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.verts.index_update();bm.verts.ensure_lookup_table()
mk=A([v[lay] for v in bm.verts]);og=A([v[orig] for v in bm.verts]);sb=np.zeros(len(mk),int)
for v,x in lado.items():sb[v.index]=3 if len(x)==2 else 1 if 1 in x else 2
fl_=np.zeros(len(mk),int)
for f,t in FT.items():
    if f.is_valid and t:
        for v in f.verts:fl_[v.index]=max(fl_[v.index],t) if sb[v.index]!=1 else 1
bm.verts.layers.int.remove(lay);bm.verts.layers.int.remove(bm.verts.layers.int['orig']);bm.to_mesh(me);bm.free()
# --- esqueleto
at=lambda k:A([np.interp(k+S0,np.arange(len(PC)),PC[:,i]) for i in range(3)])
NS=[41.6,43.0,44.3,45.5,46.5,47.3];TS=[34.2-2.26*i for i in range(17)];NT=16
WL=[(.160,.090,.722),(.235,.030,.765),(.290,-.015,.735),(.340,-.050,.690),(.385,-.080,.640),(.428,-.105,.500)]
WR=[(.000,.095,.722),(-.080,.076,.715),(-.165,.045,.735),(-.250,-.005,.750),(-.335,-.070,.690),(-.425,-.165,.500)]
CB=iH((-.075,0,-.035));QX=iH((-.050,0,-.048))
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',at(34.6),at(36.2)),('Spine','Hips',at(36.2),at(37.8)),('Chest','Spine',at(37.8),at(41.0))]
for i in range(5):B.append((f'Neck{i+1}','Chest' if i==0 else f'Neck{i}',at(NS[i]),at(NS[i+1]) if i<4 else CB))
B+=[('Head','Neck5',CB,iH((.06,0,-.015))),('Jaw','Head',QX,iH((.085,0,-.057)))]
for i in range(NT):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',at(TS[i]),at(TS[i+1])))
for S_,Wg in(('L',WL),('R',WR)):
    for i in range(5):B.append((f'Wing{i+1}.{S_}','Chest' if i==0 else f'Wing{i}.{S_}',Wg[i],Wg[i+1]))
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)}
# --- pesos
co,E=arr(o);n=len(co);W=np.zeros((n,len(BN)));L=np.zeros(n,int);L[og>=0]=lb[og[og>=0]];sv=curva_s(co)[0];q=hd(co);x=co[:,0]
def cadeia(m,X,pr,bones,wd):   # pr: osso antes do primeiro limite; bones: (osso, limite)
    w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1;wd=np.broadcast_to(wd,(len(bones),))
    for j,(b,t) in enumerate(bones):a=ss(X[m],t-wd[j],t+wd[j]);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
    for j,b in enumerate([pr]+[b for b,_ in bones]):W[m,ix[b]]+=w[:,j]
corpo=L==3;sobe=corpo&(sv>=34.4);desce=corpo&(sv<34.4)
cadeia(sobe,sv,'Hips',[('Spine',36.2),('Chest',37.8)]+[(f'Neck{i+1}',NS[i]) for i in range(5)]+[('Head',47.3)],[.9,.9]+[.75]*5+[.7])
cadeia(desce,-sv,'Hips',[(f'Tail{i+1:02d}',-TS[i]) for i in range(NT)],[.25]+[1.15]*(NT-1))
for S_,Wg,sg in(('L',WL,1),('R',WR,-1)):
    m=L==(1 if S_=='L' else 2);bx=[abs(p[0]-Wg[0][0]) for p in Wg];X=(x-Wg[0][0])*sg
    cadeia(m,X,'Chest',[(f'Wing1.{S_}',.012)]+[(f'Wing{i+1}.{S_}',bx[i]) for i in range(1,5)],[.022]+[.42*(bx[2]-bx[1])]*4)
cab=(L==0)|(mk>0);W[cab]=0
fr,la,al=q.T
abaixo=np.where(fr>CX,(fl_==2).astype(float),ss(-(al+.050+.35*np.maximum(-.03-fr,0)),-.004,.014));J=abaixo*ss(fr,-.075,-.018)
J=np.where(sb==1,0,np.where(sb==3,.5*J,J));J=np.where(mk==1,0,np.where(mk==2,ss(fr,-.075,-.018),np.where(mk==3,.30,J)))
W[cab,ix['Jaw']]=J[cab];W[cab,ix['Head']]=1-J[cab]
# suaviza so nas emendas entre partes (raiz da asa, base da cabeca) e no canto da boca
pt=np.where(mk>0,0,L);jt=np.zeros(n);jt[E[pt[E[:,0]]!=pt[E[:,1]]].ravel()]=1;d=np.maximum(np.bincount(E.ravel(),minlength=n),1)
def lap(M):return np.stack([(np.bincount(E[:,0],M[E[:,1],c],n)+np.bincount(E[:,1],M[E[:,0],c],n))/d for c in range(M.shape[1])],1)
for _ in range(3):jt=np.maximum(jt,(lap(jt[:,None])[:,0]>0))
for _ in range(10):N=.5*W+.5*lap(W);k=(jt>0)&(mk==0)&(sb==0);W[k]=N[k]
cz=(fr<.0)&(fr>-.09)&(L==0)&(mk==0)&(sb==0)
for _ in range(5):N=.5*W+.5*lap(W);W[cz]=N[cz]
for _ in range(2):N=.5*W+.5*lap(W);k=(mk==0)&(sb==0)&(L!=0);W[k]=N[k]
W=quatro(W);me.materials[0].name='ThunderDragon'
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
np.savez('trovao/w.npz',W=W,L=L);monta(o,[(a,b,tuple(h),tuple(t)) for a,b,h,t in B],W,BN,'Thunder_Dragon','trovao/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B),'sem peso',int((W.sum(1)<.99).sum()))
