# Thousand Dragon, parte 2: esqueleto e pesos. Cada osso tem um miolo rigido; entre os miolos o peso sai da equacao de Laplace na malha. uso (de /root/w): python T/rig_mil.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.sparse.linalg import splu
OY=-.10   # o monstro anda para tras: os pes ficam sobre a origem
ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1));nz=lambda v:A(v,float)/np.linalg.norm(v)
bpy.ops.wm.open_mainfile(filepath='mil/a.blend');o=bpy.data.objects['Thousand_Dragon'];bpy.context.view_layer.objects.active=o;me=o.data
Z=np.load('mil/a.npz');co,E=Z['co'],Z['E'];mk,sb,fl,col=Z['mk'],Z['sb'],Z['fl'],Z['col'];n=len(co);x,y,z=co.T
HO=A([0,-.3115,.7855]);HF=A([0,-.79,-.613]);HU=A([0,-.613,.79]);f_=(co-HO)@HF;u_=(co-HO)@HU
TAIL=[(0,-.045,.385),(0,.005,.350),(0,.06,.305),(.006,.105,.255),(.026,.15,.214),(.052,.183,.188),(.087,.212,.167),(.125,.24,.153),(.167,.27,.151),(.214,.30,.156),(.263,.33,.160),(.300,.355,.146),(.336,.37,.125)]
NT=12
B=[('Root',None,(0,OY,0),(0,OY,.08)),('Hips','Root',(0,-.110,.405),(0,-.115,.490)),('Spine','Hips',(0,-.115,.490),(0,-.132,.575)),('Chest','Spine',(0,-.132,.575),(0,-.150,.690)),
 ('Neck1','Chest',(0,-.150,.690),(0,-.162,.735)),('Neck2','Neck1',(0,-.162,.735),(0,-.163,.778)),('Neck3','Neck2',(0,-.163,.778),(0,-.170,.818)),('Neck4','Neck3',(0,-.170,.818),(0,-.200,.848)),
 ('Head','Neck4',(0,-.200,.848),(0,-.370,.800)),('Jaw','Head',tuple(HO-.020*HF-.008*HU),tuple(HO+.05*HF-.03*HU))]
for i in range(NT):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',TAIL[i],TAIL[i+1]))
ARM=[(.118,-.150,.628),(.186,-.166,.535),(.256,-.236,.455),(.272,-.262,.395),(.272,-.266,.350),(.268,-.270,.322)]
LEG=[(.080,-.115,.385),(.165,-.180,.275),(.113,-.046,.160),(.205,-.108,.045),(.245,-.185,.010)]
WNG=[(.100,-.055,.715),(.190,-.125,.940)];TIP=A([.376,-.045,.430]);aw=nz(A(WNG[1])-WNG[0]);ew=TIP-WNG[1];ew=ew-aw*(ew@aw);LW=np.linalg.norm(ew);ew/=LW;MW=A(WNG[0])*.45+A(WNG[1])*.55
for S,q in(('L',1),('R',-1)):
    M_=lambda p:(p[0]*q,p[1],p[2])
    for i,nm in enumerate(('UpperArm','Forearm','Hand','Fingers','Claws')):B.append((f'{nm}.{S}','Chest' if i==0 else B[-1][0],M_(ARM[i]),M_(ARM[i+1])))
    for i,nm in enumerate(('Thigh','Shin','Foot','Toes')):B.append((f'{nm}.{S}','Hips' if i==0 else B[-1][0],M_(LEG[i]),M_(LEG[i+1])))
    B.append((f'Wing1.{S}','Chest',M_(WNG[0]),M_(WNG[1])))
    for k in(2,3,4):B.append((f'Wing{k}.{S}',f'Wing{k-1}.{S}',M_(MW+ew*LW*(.26,.50,.74)[k-2]),M_(MW+ew*LW*(.50,.74,1.)[k-2])))
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};SEG={b[0]:(A(b[2],float),A(b[3],float)) for b in B}
# partes por distancia na malha
s={'co':(abs(x)<.07)&(y<0)&(z>.42)&(z<.66)|(z>.84)&(y<-.19)&(abs(x)<.12)|(y>.05)&(z>.13)&(abs(x)<.1)&(z<.45)|(y>.15)&(z<.35)|(abs(x)<.095)&(z>.60)&(z<.72)&(y<-.05)}
for S,q in(('L',1),('R',-1)):
    X=x*q;s['a'+S]=(X>.2)&(y<-.16)&(z<.55)&(z>.36);s['l'+S]=(X>.05)&(z<.12)&(y<0)|(X>.12)&(z>.2)&(z<.32)&(y<-.1);s['w'+S]=(z>.85)&(X>.16)|(X>.3)&(z<.75)&(y>-.15)|(X>.17)&(z>.60)&(z<.80)&(y>-.075)
K,l,_=rotula(co,E,s);pt=A(K)[l];pt[mk>0]='co'
C={};perto=lambda m,bs:(lambda R_:(A(bs)[np.stack([r[0] for r in R_]).argmin(0)],np.stack([r[1] for r in R_])[np.stack([r[0] for r in R_]).argmin(0),np.arange(n)]))([seg(co,*SEG[b]) for b in bs])
def nucleo(m,bs,a=.30,b=.70,fim=True):
    q,t=perto(m,bs)
    for i,k in enumerate(bs):C[k]=m&(q==k)&(t>a)&((t<b)|(fim and i==len(bs)-1))
cab=(pt=='co')&((f_>-.105)&(z>.77)&(y<-.215)&((u_>.004)|(y<-.275))|(abs(x)>.052)&(z>.775)|(z>.885)&(y<-.19)|(y<-.275)&(z>.60))|(mk>0)
co_=(pt=='co')&~cab
nucleo(co_&(y>-.03)&(z<.41),[f'Tail{i+1:02d}' for i in range(NT)],.35,.65)
C['Tail01']&=(y>.0)
C['Hips']=co_&(z>.40)&(z<.455)&(y<-.02)|co_&(z<.40)&(z>.33)&(y<-.12)&(abs(x)<.05);C['Spine']=co_&(z>.52)&(z<.545);C['Chest']=co_&(z>.605)&(z<.675)
for i,(a,b) in enumerate(((.705,.722),(.750,.765),(.790,.803))):C[f'Neck{i+1}']=co_&(z>a)&(z<b)&(abs(x)<.075)&(y<-.10)&(y>[-9,-.19,-.185][i])
C['Neck4']=co_&(z>.80)&(abs((co-SEG['Neck4'][0])@nz(SEG['Neck4'][1]-SEG['Neck4'][0])-.019)<.008)
LB=np.interp(f_,[0,.0248,.038,.043,.055],[0,-.0085,-.0095,-.004,-.004])
for S,q in(('L',1),('R',-1)):
    X=x*q;m=pt=='a'+S;p_,t=perto(m,[f'{b}.{S}' for b in('UpperArm','Forearm','Hand','Fingers','Claws')])
    C['UpperArm.'+S]=m&(z<.600)&(z>.565)&(X>.13);C['Forearm.'+S]=m&(p_=='Forearm.'+S)&(t>.38)&(t<.72);C['Hand.'+S]=m&(z<.437)&(z>.418);C['Fingers.'+S]=m&(z<.374)&(z>.366);C['Claws.'+S]=m&(z<.340)
    m=pt=='l'+S;kn=A(LEG[1]);cl=lambda i,j:((co*[q,1,1]-LEG[i])@(A(LEG[j])-LEG[i]))/((A(LEG[j])-LEG[i])**2).sum()
    C['Thigh.'+S]=m&(cl(0,1)>.30)&(cl(0,1)<.75)&(z>.27);C['Shin.'+S]=m&(cl(1,2)>.42)&(cl(1,2)<.75)&(z<.235)&(z>.165)
    frente=(co*[q,1,1]-LEG[3])@nz((A(LEG[4])-LEG[3])*[1,1,0]);C['Toes.'+S]=m&(z<.06)&(frente>.022);C['Foot.'+S]=m&(z<.120)&(frente<-.012)
    m=pt=='w'+S;uw=((co*[q,1,1]-MW)@ew)/LW
    C['Wing1.'+S]=m&((uw<.16)&((co*[q,1,1]-WNG[0])@aw>.03)|(z>.915));tb=(.26,.50,.74,1.2)
    for k in(2,3,4):C[f'Wing{k}.'+S]=m&(uw>tb[k-2]+.07)&(uw<tb[k-1]-.07)&(z<.915)
fx_=np.zeros(n);W=np.zeros((n,len(BN)))
for k,m in C.items():fx_[m]+=1;W[m,ix[k]]+=1
# cabeca e mandibula por conta propria
ab_=np.where(f_>.001,(fl==2)|((fl==0)&(u_<LB-.004)),ss(-(u_-.25*np.minimum(f_,0)),.000,.014));J=ab_*ss(f_,-.050,.004);J=np.where(sb==1,0.,np.where(sb==3,.4*J,J));J=np.where(mk==1,0,np.where(mk==2,1.,np.where(mk==3,.2,J)));J=np.where((z<.75)&(y<-.29),1.,J)
W[cab]=0;W[cab,ix['Jaw']]=J[cab];W[cab,ix['Head']]=1-J[cab];fx_[cab]=1
print({k:int(m.sum()) for k,m in C.items()},'conflitos',int((fx_>1).sum()));f=fx_>0;W[f]/=W[f].sum(1)[:,None]
L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);w=1/np.maximum(L,1e-4);M=coo_matrix((np.r_[w,w],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();dg=A(M.sum(1)).ravel();Lp=diags(dg)-M;u=~f;W[u]=splu(Lp[u][:,u].tocsc()).solve(-(Lp[u][:,f]@W[f]));W=np.clip(W,0,1);W/=W.sum(1)[:,None]
P_=diags(1/dg)@M;face=(mk>0)|(sb>0)|((f_>-.02)&(z>.70)&(y<-.28))
for _ in range(6):N=.5*W+.5*(P_@W);W[~face]=N[~face]
gar=(abs(x)<.075)&(y<-.15)&(y>-.30)&(z>.70)&(z<.83)&~face   # garganta: dobra mais larga
for _ in range(14):N=.5*W+.5*(P_@W);W[gar]=N[gar]
# espinhos, chifres e garras: um peso so por peca
claro=(col.min(1)>.30)&(col[:,2]>.55*col[:,0])&(~face);lc=comps(E,claro);sz=np.bincount(lc[claro],minlength=lc.max()+1);nd=0
for c in np.where((sz>4)&(sz<260))[0]:
    m=claro&(lc==c)
    if np.ptp(co[m],0).max()<.16 and not ((abs(co[m][:,0]).max()<.03) and co[m][:,2].mean()<.7 and co[m][:,1].mean()<-.15):W[m]=W[m].mean(0);nd+=1
print('pecas rigidas',nd);W=quatro(W);np.save('mil/lab.npy',W.argmax(1))
me.vertices.foreach_set('co',(co-[0,OY,0]).ravel());me.materials[0].name='ThousandDragon';B=[(a,b,tuple(A(h)-[0,OY,0]),tuple(A(t)-[0,OY,0])) for a,b,h,t in B]
monta(o,B,W,BN,'Thousand_Dragon','/root/w/mil/rig.blend');c=arr(o)[0];print('caixa',c.min(0).round(3),c.max(0).round(3),'ossos',len(B),'sem peso',int((W.sum(1)<.99).sum()),{k:int((W.argmax(1)==i).sum()) for i,k in enumerate(BN)})
