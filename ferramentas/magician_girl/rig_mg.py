# Magician Girl: pesos novos sobre as juntas que vieram no arquivo. uso: python rig_mg.py [ver|pec]
import sys;sys.path.insert(0,'/root/w')
from riglib import *
CT='corta' in sys.argv
bpy.ops.wm.open_mainfile(filepath='mg/prep.blend' if CT else 'mg/b.blend');o=[x for x in bpy.data.objects if x.type=='MESH'][0]
_z=np.load('mg/base.npz' if CT else 'mg/base_b.npz');co,E=arr(o);col=_z['col'];pc=_z['pc'];n=len(co);assert len(col)==n
x,y,z=co.T;r,g,b=col.T;CX=.026;X=x-CX
nrm=np.zeros(n*3);o.data.vertices.foreach_get('normal',nrm);nrm=nrm.reshape(-1,3)
M=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=np.maximum(A(M.sum(1)).ravel(),1)
el=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);ml=np.bincount(np.r_[E[:,0],E[:,1]],np.r_[el,el],n)/dg
conc=np.einsum('ij,ij->i',(M@co)/dg[:,None]-co,nrm)/ml;dc=np.linalg.norm(col[E[:,0]]-col[E[:,1]],axis=1)
pen=1+14*np.clip((conc[E[:,0]]+conc[E[:,1]])/2-.05,0,.5)+25*np.clip(dc-.10,0,.5)
pele=(r>.78)&(g>.52)&(b>.44)&(r>b+.10)&(g<r);loiro=(r>.55)&(g>r*.62)&(b<r*.62);azul=(b>r*1.15)&(g>r*1.02);rosa=(r>.55)&(g<r*.62)&(b>g*1.12)
P0=pc==0
# ---- ossos: z para cima, frente = -y, esquerda dela = +x, cajado na direita
SHL,ELL,WRL=A([.097,-.009,.626]),A([.136,-.011,.549]),A([.181,-.018,.474]);SHR,ELR,WRR=A([-.045,-.009,.626]),A([-.084,-.014,.549]),A([-.138,-.063,.497])
HTL=A([.206,-.021,.447]);HTR=A([-.160,-.075,.484])
CJ0,CJ1=A([-.1206,-.0733,.3448]),A([-.1502,-.0850,.4340]);DCJ=(CJ1-CJ0)/np.linalg.norm(CJ1-CJ0);CAB=A([-.2028,-.1025,.6199])
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(CX,-.008,.490),(CX,-.008,.542)),('Spine','Hips',(CX,-.008,.542),(CX,-.008,.590)),('Chest','Spine',(CX,-.008,.590),(CX,-.008,.665)),('Neck','Chest',(CX,-.008,.668),(CX,-.022,.700)),('Head','Neck',(CX,-.022,.700),(CX,-.022,.840)),
   ('Hat1','Head',(.070,.018,.865),(.120,.058,.915)),('Hat2','Hat1',(.120,.058,.915),(.143,.085,.977)),
   ('BangL1','Head',(.088,-.035,.745),(.094,-.055,.670)),('BangL2','BangL1',(.094,-.055,.670),(.080,-.070,.600)),('BangR1','Head',(-.036,-.045,.745),(-.046,-.060,.670)),('BangR2','BangR1',(-.046,-.060,.670),(-.030,-.070,.600)),
   ('HairL1','Head',(.098,.030,.730),(.140,.050,.680)),('HairL2','HairL1',(.140,.050,.680),(.200,.085,.672)),
   ('HairC1','Head',(CX,.050,.720),(CX,.072,.655)),('HairC2','HairC1',(CX,.072,.655),(CX,.100,.606)),
   ('HairR1','Head',(-.045,.030,.730),(-.075,.045,.675)),('HairR2','HairR1',(-.075,.045,.675),(-.115,.062,.625))]
for s,q,SH,EL,WR,HT in(('L',1,SHL,ELL,WRL,HTL),('R',-1,SHR,ELR,WRR,HTR)):
    B+=[('Shoulder.'+s,'Chest',(CX+.030*q,-.008,.632),tuple(SH)),('UpperArm.'+s,'Shoulder.'+s,tuple(SH),tuple(EL)),('Forearm.'+s,'UpperArm.'+s,tuple(EL),tuple(WR)),('Hand.'+s,'Forearm.'+s,tuple(WR),tuple(HT)),
        ('Thigh.'+s,'Hips',(CX+.043*q,-.008,.458),(CX+.062*q,-.030,.287)),('Shin.'+s,'Thigh.'+s,(CX+.062*q,-.030,.287),(CX+.110*q,.010,.066)),('Foot.'+s,'Shin.'+s,(CX+.110*q,.010,.066),(CX+.135*q,-.055,.016))]
B+=[('Staff','Hand.R',tuple(HTR),tuple(HTR+DCJ*.10))]
NC=8;SK=[]
for i in range(NC):
    a=2*np.pi*(i+.5)/NC;d=A([np.sin(a),-np.cos(a),0]);p=[A([CX,-.008,0])+d*A([rx,ry,0])+A([0,0,h]) for rx,ry,h in((.060,.052,.515),(.100,.075,.452),(.140,.095,.388))]
    B+=[(f'Skirt{i}a','Hips',tuple(p[0]),tuple(p[1])),(f'Skirt{i}b',f'Skirt{i}a',tuple(p[1]),tuple(p[2]))]
B+=[('Tab1','Hips',(CX,-.060,.500),(CX,-.072,.440)),('Tab2','Tab1',(CX,-.072,.440),(CX,-.074,.385))]
for s,q in(('L',1),('C',0),('R',-1)):
    a=[(CX+.075*q,.040,.622),(CX+.105*q,.066,.575),(CX+.135*q,.085,.520)] if q else [(CX,.055,.615),(CX,.085,.580),(CX,.100,.548)]
    B+=[(f'Cape{s}1','Chest',a[0],a[1]),(f'Cape{s}2',f'Cape{s}1',a[1],a[2])]
# dedos da mao aberta (esquerda): base e ponta achadas na malha
DED={'Thumb':((.186,-.020,.462),(.190,-.034,.424)),'Little':((.207,-.012,.446),(.231,-.008,.417)),'Ring':((.209,-.019,.444),(.236,-.020,.412)),'Middle':((.207,-.026,.444),(.231,-.032,.419)),'Index':((.203,-.032,.447),(.226,-.036,.426))}   # o polegar fica na frente
for k,(a,c) in DED.items():
    a,c=A(a),A(c);m_=(a+c)/2;B+=[(k+'1.L','Hand.L',tuple(a),tuple(m_)),(k+'2.L',k+'1.L',tuple(m_),tuple(c))]
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)}
# ---- pecas
u=(co-CJ0)@DCJ;dS=np.linalg.norm(co-CJ0-u[:,None]*DCJ,axis=1);sd={}
dHR=np.linalg.norm(co-HTR,axis=1)
sd['cajado']=P0&(((dS<.024)&~pele&((z<.445)|(u>.19)))|((np.linalg.norm(co-CAB,axis=1)<.052)&(x<-.15)))
sd['maoR']=P0&pele&(dHR<.034);sd['maoL']=P0&pele&(x>.172)&(z<.472)
sd['bracoL']=P0&(((azul|rosa)&(seg(co,ELL,WRL)[0]<.034)&(x>.118)&(z<.565)&(y<.03))|(pele&(seg(co,SHL,ELL)[0]<.026)&(z>.55)&(z<.615)))
sd['bracoR']=P0&(((azul|rosa)&(seg(co,ELR,WRR)[0]<.034)&(x<-.066)&(z<.565)&(y<.03)&(dS>.03))|(pele&(seg(co,SHR,ELR)[0]<.026)&(z>.55)&(z<.615)))
sd['tronco']=P0&azul&(abs(X)<.055)&(z>.535)&(z<.60)&(abs(y)<.055)
sd['cinto']=P0&loiro&(z>.49)&(z<.545)&(abs(X)<.10)&(dS>.05)
sd['tab']=P0&azul&(abs(X)<.03)&(z<.47)&(y<-.03)
sd['gola']=P0&azul&(z>.615)&(z<.68);sd['colo']=P0&pele&(z>.63)&(z<.70)&(abs(X)<.05)
sd['capa']=P0&rosa&(z>.50)&(z<.615)&(y>.045)
sd['chapeu']=P0&azul&(z>.775);sd['rosto']=P0&pele&(z>.70)&(z<.78)&(abs(X)<.04)&(y<-.02)
sd['cabelo']=P0&loiro&(z>.60)&(z<.80)&(np.linalg.norm(co-CAB,axis=1)>.07)&~((abs(X)<.03)&(z<.70)&(y<0))
m=(P0)&(z<.52)&~sd['cajado']
for k,v in sd.items():
    if v.sum()<12:print('POUCA SEMENTE',k,v.sum())
ov=sum(v.astype(int) for v in sd.values());print('repetidas',int((ov>1).sum()))
for k in sd:sd[k]=sd[k]&(ov<2)
sd['saia']=(pc==5)|(pc==6);sd['pernas']=pc==1
K,lb,_=rotula(co,E,sd,pen);kx={k:i for i,k in enumerate(K)};W1=np.zeros((n,len(K)));W1[np.arange(n),lb]=1;W1=limpa(E,W1,mn=16);L1=W1.argmax(1);is_=lambda k:L1==kx[k]
for s,SH,EL,q in(('L',SHL,ELL,1),('R',SHR,ELR,-1)):   # sombra debaixo da gola: o braco parecia cabelo
    m=(is_('cabelo')|is_('gola')&pele)&(seg(co,SH,EL)[0]<.034)&(z<.630)&(y<.045)&(X*q>.05);print('braco recuperado',s,m.sum());L1[m]=kx['braco'+s]
m=is_('cabelo')&(b>r*.60)&(z<.700)&(z>.60)&(abs(X)<.115)&(y<.075)&(y>-.06);m&=A((M@m.astype(float))/dg>.3);print('pele recuperada',m.sum());L1[m]=kx['colo']
m=is_('cabelo')&(z<.60)&(abs(X)<.06)&(abs(y)<.05);print('tronco recuperado',m.sum());L1[m]=kx['tronco']
W1[:]=0;W1[np.arange(n),L1]=1;W1=limpa(E,W1,mn=12);L1=W1.argmax(1)
print({k:int(is_(k).sum()) for k in K})
from collections import Counter
print('ligacoes',{k:v for k,v in Counter(tuple(sorted((K[L1[i]],K[L1[j]]))) for i,j in E if L1[i]!=L1[j]).items()})
np.savez('mg/lab.npz',L=L1,K=K)
em=lambda *k:np.isin(L1,[kx[q] for q in k])
if CT:   # solta as pontas do cabelo coladas na gola e no colo
    p=em('cabelo')&(z<.695);q_=em('gola','colo','tronco','bracoL','bracoR');e=E[(p[E[:,0]]&q_[E[:,1]])|(p[E[:,1]]&q_[E[:,0]])];cM=(co[e[:,0]]+co[e[:,1]])/2;print('colagens',len(e));print(cM[np.argsort(cM[:,1])][::4].round(3).tolist())
    corta(o,p,q_,liso=2);bpy.ops.wm.save_as_mainfile(filepath='mg/b.blend');sys.exit()
st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));W=np.zeros((n,len(BN)))
def rep(m,ks,p):
    for k,v in zip(ks,p):W[m,ix[k]]+=v
def arco(m,pts):
    P=A(pts,float);L=np.linalg.norm(np.diff(P,axis=0),axis=1);C=np.r_[0,np.cumsum(L)];best=np.full(m.sum(),9.);s=np.zeros(m.sum())
    for i in range(len(L)):
        d,_=seg(co[m],P[i],P[i+1]);v=P[i+1]-P[i];t=((co[m]-P[i])@v)/(v@v);t=np.where((i==0)&(t<0),t,np.clip(t,0,1));h=d<best;best[h]=d[h];s[h]=C[i]+t[h]*L[i]
    return s
bp={q[0]:(A(q[2]),A(q[3])) for q in B}
def corda(m,pai,ks,ini=.0,fx=.05):   # cadeia de 2 ossos: entra suave no primeiro e no segundo
    p=[bp[ks[0]][0],bp[ks[0]][1],bp[ks[1]][1]];a=arco(m,p);l=np.linalg.norm(p[1]-p[0]);k0=st((a-ini)/fx);k1=st((a-l+.028)/.056);return [1-k0,k0*(1-k1),k0*k1]
rep(is_('cajado'),['Staff'],[1.]);rep(is_('maoR'),['Hand.R'],[1.]);
for s,SH,EL,WR in(('L',SHL,ELL,WRL),('R',SHR,ELR,WRR)):
    m=is_('braco'+s);a=arco(m,[SH,EL,WR,HTL if s=='L' else HTR]);l1=np.linalg.norm(EL-SH);l2=np.linalg.norm(WR-EL);luva=~pele[m]&(z[m]<.585)
    k=np.where(luva,1.,st((a-l1+.030)/.034));h=st((a-l1-l2+.010)/.020)*.85;u_=1-st((a+.010)/.035);rep(m,['Shoulder.'+s,'UpperArm.'+s,'Forearm.'+s,'Hand.'+s],[u_*.6*(1-k),(1-k)*(1-u_*.6),k*(1-h),k*h])
# mao esquerda: cada dedo pelo caminho sobre a pele a partir da ponta
m=np.where(is_('maoL'))[0];HL=co[m];D_=np.stack([seg(HL,A(a),A(c))[0] for a,c in DED.values()]);w=1/np.maximum(D_,.0015)**4;w/=w.sum(0)
for j,(k,(a,c)) in enumerate(DED.items()):
    a,c=A(a),A(c);v=c-a;t=((HL-a)@v)/(v@v);k0=st((t+.05)/.25);k1=st((t-.38)/.24);W[m,ix[k+'1.L']]+=w[j]*k0*(1-k1);W[m,ix[k+'2.L']]+=w[j]*k0*k1;W[m,ix['Hand.L']]+=w[j]*(1-k0)
def tronco(m):
    h=z[m];a=st((h-.520)/.045);b_=st((h-.570)/.05);rep(m,['Hips','Spine','Chest'],[1-a,a*(1-b_),a*b_])
seta=(is_('cinto')&(y<-.035)&(abs(X)<.036))|(is_('gola')&(z<.600)&(y<-.03)&(abs(X)<.05));tronco(is_('tronco')|seta);rep(is_('cinto')&~seta,['Hips'],[1.])
m=is_('colo');k=st((z[m]-.665)/.022)*st((.045-abs(X[m]))/.02);c=X[m];s_=st((abs(c)-.035)/.04)*.45*(1-k);rep(m,['Chest','Neck','Shoulder.L','Shoulder.R'],[(1-k)-s_,k,s_*(c>0),s_*(c<=0)])
m=is_('gola')&~seta;c=X[m];s_=st((abs(c)-.030)/.05)*.50;ua=st((abs(c)-.070)/.05)*.30;rep(m,['Chest','Shoulder.L','Shoulder.R','UpperArm.L','UpperArm.R'],[1-s_-ua,s_*(c>0),s_*(c<=0),ua*(c>0),ua*(c<=0)])
m=is_('capa');c=X[m];lt=np.clip(abs(c)/.085,0,1);lt=st(lt)
for s,f in(('L',lt*(c>0)),('R',lt*(c<=0)),('C',1-lt)):
    t0=st((.622-z[m])/.050) if s!='C' else st((.612-z[m])/.045);t1=st((.585-z[m])/.050) if s!='C' else st((.585-z[m])/.045);rep(m,['Chest',f'Cape{s}1',f'Cape{s}2'],[f*(1-t0),f*t0*(1-t1),f*t0*t1])
m=is_('rosto');k=st((z[m]-.690)/.018);k=np.maximum(k,(y[m]<-.055)*1.);rep(m,['Neck','Head'],[1-k,k])
m=is_('chapeu');a=(co[m]-bp['Hat1'][0])@nz_ if False else arco(m,[bp['Hat1'][0],bp['Hat1'][1],bp['Hat2'][1]]);l=np.linalg.norm(bp['Hat1'][1]-bp['Hat1'][0]);k0=st((a+.005)/.055)*(z[m]>.85);k1=st((a-l+.028)/.056);rep(m,['Head','Hat1','Hat2'],[1-k0,k0*(1-k1),k0*k1])
# cabelo: franjas laterais na frente; atras, tres leques
m=is_('cabelo');xm,ym,zm=X[m],y[m],z[m];fr=ym<-.018+.030*(zm-.70)/.1;ks=[]
W_=np.zeros((m.sum(),len(BN)))
for s,q in(('L',1),('R',-1)):
    d=fr&(xm*q>0);k0=st((.755-zm)/.06)*st((abs(xm)-.018)/.02);k1=st((.690-zm)/.05);W_[:,ix[f'Bang{s}1']]+=d*k0*(1-k1);W_[:,ix[f'Bang{s}2']]+=d*k0*k1;W_[:,ix['Head']]+=d*(1-k0)
la=st((abs(xm)-.018)/.060)
for s,f in(('L',la*(xm>0)),('R',la*(xm<=0)),('C',1-la)):
    f=f*~fr;p=corda(m,'Head',[f'Hair{s}1',f'Hair{s}2'],-.005,.05)
    for nme,v in zip(['Head',f'Hair{s}1',f'Hair{s}2'],p):W_[:,ix[nme]]+=f*v
W[m]+=W_
# saia (e o pano azul de tras, que acompanha a saia) e pano da frente
def saia(m):
    q=co[m];an=(np.arctan2(q[:,0]-CX,-(q[:,1]+.008))/(2*np.pi)*NC-.5)%NC;i0=an.astype(int)%NC;f=st(an-np.floor(an));k0=st((.512-q[:,2])/.055);k1=st((.470-q[:,2])/.045)
    fre=((i0==NC-1));f=np.where(fre,(an-np.floor(an)>.5)*1.,f)   # a saia e aberta na frente: cada lado com a sua cadeia
    for i in range(NC):
        w=np.where(i0==i,1-f,0)+np.where((i0+1)%NC==i,f,0);W[m,ix[f'Skirt{i}a']]+=w*k0*(1-k1);W[m,ix[f'Skirt{i}b']]+=w*k0*k1
    W[m,ix['Hips']]+=1-k0
saia(np.where(is_('saia'))[0])
m=is_('tab');p=corda(m,'Hips',['Tab1','Tab2'],-.002,.045);rep(m,['Hips','Tab1','Tab2'],p)
m=is_('pernas');h=z[m];s_=st((X[m]+.012)/.024);k0=st((.485-h)/.07);kn=st((.315-h)/.055)
kn=np.where(h<.262,1.,kn);bo=st((.075-h)/.030)
for s,f in(('L',s_),('R',1-s_)):rep(m,['Thigh.'+s,'Shin.'+s,'Foot.'+s],[f*k0*(1-kn),f*k0*kn*(1-bo),f*k0*kn*bo])
rep(m,['Hips'],[1-k0])
rig=is_('cajado')|is_('maoR')|(W[:,ix['Hat2']]>.99)|(is_('chapeu')&(W[:,ix['Head']]>.99))
W/=np.maximum(W.sum(1),1e-9)[:,None];it=np.full(n,2);it[is_('saia')|is_('capa')|is_('gola')|is_('colo')]=4;it[is_('maoL')]=1;it[is_('cabelo')]=3;it[is_('rosto')]=2
W=quatro(suaviza(E,W,it,rig));np.savez('mg/w.npz',W=W,BN=BN)
if len(sys.argv)>1:
    PAL=np.random.default_rng(11).random((90,3))*.9+.08;ca=o.data.color_attributes.new('lab','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=(PAL[L1] if 'pec' in sys.argv else W@(PAL[:len(BN)]**1.6));ca.data.foreach_set('color',c.ravel())
    m=bpy.data.materials.new('lab');m.use_nodes=True;a=m.node_tree.nodes.new('ShaderNodeAttribute');a.attribute_name='lab';m.node_tree.links.new(a.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0])
    for i in range(len(o.data.materials)):o.data.materials[i]=m
    bpy.ops.wm.save_as_mainfile(filepath='mg/ver.blend' if 'ver' in sys.argv else 'mg/pec.blend')
else:monta(o,B,W,BN,'Magician_Girl','mg/rig.blend')
