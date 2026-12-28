# Hane-Hane: esqueleto novo (o .fbx veio sem ossos). Cabeca flutuante com gola de penas, 3 penas roxas e machado com dois punhos soltos. python rig_hane.py [ver]
import sys;sys.path.insert(0,'/root/w')
from prep_hane import *
_a=sys.argv
bpy.ops.wm.open_mainfile(filepath='hane/a.blend');o=bpy.data.objects['Hane_Hane'];co,E=arr(o);col=color(o);n=len(co);r,g,b=col.T;st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
off=A([0,0,SUBE]);l=comps(E,np.ones(n,bool));cab=l==np.bincount(l).argmax();t,rc=cabo(co-off)
ptc=lambda k:(lambda c:MU+UX*k+e1*c[0]+e2*c[1]+off)(cen(k))
# ---- gola: disco virado para a frente
GC=A([-.122,.081,.606]);GN=A([.001,-.999,.049]);GN/=np.linalg.norm(GN);G1=np.cross([0,0,1.],GN);G1/=np.linalg.norm(G1);G1*=np.sign(G1[0]);G2=np.cross(GN,G1);G2*=np.sign(G2[2])
q=co-GC;U,V,Hh=q@G1,q@G2,q@GN;R_=np.hypot(U,V);an=np.arctan2(V,U)
# ---- penas roxas: comprimento a partir da raiz, pela malha
import scipy.sparse.csgraph as cg
roxo=cab&(b>g*1.35)&(b>r*.85)&(b>.10)&(R_>.13)
G_=graph(co,E);PEN={}
ANG={'A':121,'B':21,'C':-131}
NB=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr()
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(-.05,.02,.50),(-.05,.02,.60)),('Head','Hips',tuple(GC-GN*.0),tuple(GC+A([0,0,.12])))]
pena=np.zeros(n,int);sp=np.zeros(n)
for j,k in enumerate('ABC'):
    tip=np.where(cab)[0][{'A':co[cab,2].argmax(),'B':co[cab,0].argmax(),'C':co[cab,0].argmin()}[k]];d=cg.dijkstra(G_,False,tip)
    dang=np.abs((np.degrees(an)-ANG[k]+180)%360-180);out=cab&(R_>.29)&(dang<25)
    # nucleo: tudo alem do aro; depois cresce para dentro so pelo roxo
    m=out|(roxo&(dang<30));lb=comps(E,m);m=m&(lb==lb[tip])
    for _ in range(3):   # fecha buracos escuros da nervura
        v=(NB@m.astype(float))/np.maximum(A(NB.sum(1)).ravel(),1);m=m|((v>.55)&cab&(R_>.14)&(dang<28))
    d=np.where(m,d,0);L=d.max();s=L-d;pena[m]=j+1;sp[m]=s[m]
    c=[co[m&(abs(s-x)<max(L*.06,.012))].mean(0) for x in np.linspace(.02*L,.98*L,5)];c[-1]=co[tip];PEN[k]=(L,c);print('pena',k,m.sum(),'compr',round(float(L),3),'raiz',c[0].round(3),'ponta',c[-1].round(3))
    for i in range(4):B.append((f'Feather{k}{i+1}','Head' if i==0 else f'Feather{k}{i}',tuple(c[i]),tuple(c[i+1])))
# ---- rosto
rosto=cab&(pena==0)&(Hh>.035);face=lambda x,z:co[rosto&(np.hypot(co[:,0]-x,co[:,2]-z)<.02)].min(0)[1]
OLHO={'L':(-.037,.592),'R':(-.159,.521)};EY={}
for s_,(x,z) in OLHO.items():   # esfera ajustada na casca do olho
    m=rosto&(np.hypot(co[:,0]-x,co[:,2]-z)<.030)&(co[:,1]<face(x,z)+.03);p=co[m]
    for _ in range(6):s=np.linalg.lstsq(np.c_[2*p,np.ones(len(p))],(p**2).sum(1),rcond=None)[0];c=s[:3];rr=np.sqrt(s[3]+c@c)
    EY[s_]=(c,rr);print('olho',s_,m.sum(),'centro',c.round(3),'raio',round(float(rr),3),'desvio',np.abs(np.linalg.norm(p-c,axis=1)-rr).max().round(4));B.append(('Eye.'+s_,'Head',tuple(c),tuple(c+A([0,-.05,0]))))
NP=[(-.098,.565),(-.066,.490),(-.026,.402)];NZ=[A([x,(face(x,z)+[.055,.055,.055][i]),z]) for i,(x,z) in enumerate(NP)];print('nariz',np.round(NZ,3).tolist())
B+=[('Nose1','Head',tuple(NZ[0]),tuple(NZ[1])),('Nose2','Nose1',tuple(NZ[1]),tuple(NZ[2]))]
BO={'L':(.022,.522),'R':(-.135,.440)};CK={k:A([x,face(x,z),z]) for k,(x,z) in BO.items()}
for k in 'LR':B.append(('Cheek.'+k,'Head',tuple(CK[k]+A([0,.05,0])),tuple(CK[k])))
# ---- gola em 10 gomos, dobradica no raio .150
NG=10;GA=np.arange(NG)*2*np.pi/NG+np.pi/2
for i,a in enumerate(GA):u=G1*np.cos(a)+G2*np.sin(a);B.append((f'Collar{i+1:02d}','Head',tuple(GC+u*.150-GN*.005),tuple(GC+u*.265-GN*.010)))
# ---- machado, punhos e fitas
PV=-.14;B+=[('Axe','Hips',tuple(ptc(PV)),tuple(ptc(PV)+UX*.1))]
for s_,(a_,b_) in MAO.items():k=(a_+b_)/2;B.append(('Hand.'+s_,'Axe',tuple(ptc(k)),tuple(ptc(k)+A([0,-.06,0]))))
verde=~cab&(t<-.375)&(g>r*1.25);NO=ptc(-.40);FT={};no=verde&(rc<.026)&(t>-.425)&(t<-.38);dn=cg.dijkstra(G_,False,np.where(no)[0],min_only=True)
for lim in np.arange(.02,.10,.004):   # as duas fitas se separam a partir desta distancia do no
    far=verde&(dn>lim);lb=comps(E,far);sz=np.bincount(lb[far]);ks=np.argsort(-sz)[:2]
    if len(sz)>1 and np.sort(sz)[-2]>120:break
print('fitas separam em',round(lim,3),sz[ks])
pe=[cg.dijkstra(G_,False,np.where(far&(lb==k))[0],min_only=True) for k in ks];sol=verde&(rc>.028)&(dn>.012)
for j,k in enumerate(ks):
    m=sol&(pe[j]<=pe[1-j]);d=dn.copy();L=d[m].max();c=[co[m&(abs(d-x)<L*.12)].mean(0) for x in np.linspace(.15*L,.93*L,4)];FT[j]=(m,d,L,c)
    for i in range(3):B.append((f'Ribbon{"AB"[j]}{i+1}','Axe' if i==0 else f'Ribbon{"AB"[j]}{i}',tuple(c[i]),tuple(c[i+1])))
    print('fita',j,m.sum(),round(float(L),3),np.round(c,3).tolist())
BN=[q_[0] for q_ in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)));W[cab,ix['Head']]=1;W[~cab,ix['Axe']]=1
# maos: pecas soltas
for s_ in 'RL':
    h=ptc(sum(MAO[s_])/2);c=[k for k in np.unique(l) if (l==k).sum()>400 and k!=l[np.where(cab)[0][0]] and np.linalg.norm(co[l==k].mean(0)-h)<.05][0];m=l==c;W[m]=0;W[m,ix['Hand.'+s_]]=1;print('mao',s_,m.sum())
def mist(k,w):   # mistura o osso k com peso w por cima do que ja tem
    global W;W=W*(1-w)[:,None];W[:,ix[k]]+=w
# gola: peso cresce com o raio, so no disco (nao no rosto nem nas penas roxas)
disco=cab&(pena==0)&(Hh<.040)&(R_>.140);w=np.where(disco,st((R_-.142)/.095),0)
fa=((an[:,None]-GA[None]+np.pi)%(2*np.pi)-np.pi)/(2*np.pi/NG);hat=np.clip(1-abs(fa),0,1);hat=hat*hat*(3-2*hat);hat/=hat.sum(1)[:,None]
W=W*(1-w)[:,None]
for i in range(NG):W[:,ix[f'Collar{i+1:02d}']]+=w*hat[:,i]
# olhos: esfera rigida com borda macia
for s_,(c,rr) in EY.items():
    d=np.linalg.norm(co-c,axis=1);k=np.where(rosto,1-st((d-rr*1.03)/(rr*.25)),0)*(co[:,1]<c[1]+rr*.45);mist('Eye.'+s_,k*.95)
dente=rosto&(r>.30)&(g>r*.72)&(b<g*.60);lb=comps(E,rosto&(r>.12)&(g>r*.62)&(b<g*.62));dn_=np.zeros(n,bool)
for k in np.unique(lb[dente]):
    m=(lb==k)&rosto
    if 8<m.sum()<900 and dente[m].mean()>.35:dn_|=m&(r>.12)&(g>r*.62)&(b<g*.62)
print('dentes',dn_.sum(),co[dn_].min(0).round(2),co[dn_].max(0).round(2))
# nariz: capsula em volta do eixo
d1,t1=seg(co,NZ[0],NZ[1]);d2,t2=seg(co,NZ[1],NZ[2]);ax=np.where(d1<d2,t1,1+t2);dd=np.minimum(d1,d2);ra=np.interp(ax,[0,1,2],[.040,.052,.072]);k=np.where(rosto&~dn_,1-st((dd-ra)/.030),0)*(co[:,1]<np.interp(ax,[0,1,2],[NZ[0][1]+.02,NZ[1][1]+.035,NZ[2][1]+.075]))
k=k*(1-W[:,ix['Eye.L']])*(1-W[:,ix['Eye.R']]);dd_=cKDTree(co[dn_]).query(co)[0];esc_=1-st((col.max(1)-.16)/.16);k*=1-esc_*(1-st((dd_-.010)/.022))*st((dd/ra-.80)/.12);u1=st((ax-.05)/.75);u2=st((ax-.75)/.75);mist('Nose1',k*u1);
kk=np.where(k*u1>1e-6,u2,0)*W[:,ix['Nose1']];W[:,ix['Nose1']]-=kk;W[:,ix['Nose2']]+=kk
for s_ in 'LR':
    d=np.linalg.norm(co-CK[s_]-A([0,.02,0]),axis=1);k=np.where(rosto&~dn_,np.exp(-(d/.050)**2),0);k[k<.04]=0;mist('Cheek.'+s_,.9*k*(1-W[:,ix['Nose1']]-W[:,ix['Nose2']])*(1-W[:,ix['Eye.'+s_]]))
W=suaviza(E,W,np.where(cab,3,0),dn_|~cab|(rosto&(col.max(1)<.16)&(dd_<.010)&(dd/ra>.92)))
# penas e fitas: cadeia ao longo do comprimento
def cadeia(m,s,L,pre,k0,w0,nb=4,ini=0.):
    Ls=np.linspace(0,L,nb+1);e=[st((s-Ls[i]+L*.10+(0 if i else -L*ini))/(L*.20)) for i in range(nb)]+[np.zeros_like(s)]
    W[m]=0;W[m,ix[k0]]=(1-e[0])[m]
    for i in range(nb):W[m,ix[f'{pre}{i+1}']]=(e[i]-e[i+1])[m]
for j,k in enumerate('ABC'):cadeia(pena==j+1,sp,PEN[k][0],'Feather'+k,'Head',0,4,.10)
for j in FT:m,d,L,c=FT[j];cadeia(m,np.maximum(d-.02,0),L-.02,'Ribbon'+'AB'[j],'Axe',0,3,.05)
W=suaviza(E,W,np.where((pena>0)|verde,2,0),dn_|(~cab&~verde));W=quatro(W);dm=W.argmax(1);np.savez('hane/w.npz',W=W,BN=BN);print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
if 'ver' in _a:
    PAL=np.random.default_rng(8).random((60,3))*.9+.08;PAL[ix['Head']]=(.5,.5,.5);ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=W@(PAL[:len(BN)]**1.6);ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]);o.data.materials.clear();o.data.materials.append(m);bpy.ops.wm.save_as_mainfile(filepath='hane/ver.blend')
else:monta(o,B,W,BN,'Hane_Hane','hane/rig.blend')
