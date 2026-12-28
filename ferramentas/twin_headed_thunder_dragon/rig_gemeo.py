# Twin-Headed Thunder Dragon, parte 2: esqueleto e pesos novos. Cada osso tem um miolo rigido; entre os miolos o peso sai da equacao de Laplace na malha. uso: python rig_gemeo.py (depois de rig_gemeo1.py)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from linha_gemeo import PT,NT,curva_s
from scipy.sparse.linalg import splu
bpy.ops.wm.open_mainfile(filepath='twin/a.blend');o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices));bpy.context.view_layer.objects.active=o;me=o.data
co,E=arr(o);n=len(co);col=color(o);x,y,z=co.T
HF=A([.27,-.963,0]);HL=A([.963,.27,0]);JQ=A([-.100,-.185,.222]);BD=A([-.118,-.152,.445])   # frente e esquerda da cabeca; eixo do queixo; eixo da boca de cima
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(-.115,-.005,.455),(-.115,-.045,.447)),('Chest','Hips',(-.115,-.045,.447),(-.108,-.088,.420)),('Neck','Chest',(-.108,-.088,.420),(-.100,-.130,.385)),('Head','Neck',(-.100,-.130,.385),(.005,-.470,.240)),
 ('Jaw','Head',tuple(JQ),(-.015,-.440,.060)),('JawUp','Head',tuple(BD),(-.130,-.170,.610)),
 ('Thigh.L','Hips',(-.005,-.015,.500),(.085,.005,.595)),('Shin.L','Thigh.L',(.085,.005,.595),(.108,.035,.290)),('Foot.L','Shin.L',(.108,.035,.290),(.115,.070,.060)),('Toes.L','Foot.L',(.115,.070,.060),(.170,-.060,.020)),
 ('Thigh.R','Hips',(-.245,-.045,.500),(-.365,-.035,.615)),('Shin.R','Thigh.R',(-.365,-.035,.615),(-.345,-.035,.275)),('Foot.R','Shin.R',(-.345,-.035,.275),(-.325,-.055,.060)),('Toes.R','Foot.R',(-.325,-.055,.060),(-.345,-.190,.020))]
for i in range(NT):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',tuple(PT[i]),tuple(PT[i+1])))
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)}
K,l,_=rotula(co,E,{'L':(x>.08)&(y<.12),'R':(x<-.30)&(y<.05),'tr':(abs(x+.11)<.07)&(y>.02),'cab':(y<-.2)&(abs(x+.05)<.1)&(z>.03)})
pL,pR,tr,cb=[l==i for i in range(4)]
s,d0=curva_s(co);ff=(co-JQ)@HF;zz=z-JQ[2];an=np.degrees(np.arctan2(zz,ff));rj=np.hypot(ff,zz)
C={}
C['Hips']=(tr|cb)&(y>-.030)&(y<.040)&(x<-.045)&(x>-.19);C['Chest']=(tr|cb)&(y<-.052)&(y>-.066)&(z>.30)&(z<.47)&(x<-.03)&(x>-.21);C['Neck']=(tr|cb)&(y<-.095)&(y>-.110)&(z>.30)&(z<.45)
topo=cb&(z>.44)&(y>-.24)                                   # vizinhanca da boca de cima
fb=(co-BD)@HF;C['JawUp']=(cb|tr)&(x>-.215)&(x<-.015)&(y>-.24)&(y<-.05)&((z>.535)|((z>.505)&(fb>-.005)))
C['Head']=cb&~C['JawUp']&(((ff>.045)&(an>-11))|((y<-.195)&(z>.30)))&~((z>.505)&(y>-.24)&(ff<.12))
C['Jaw']=cb&(rj>.075)&(an<-26)&(ff>.045)|cb&(col[:,1]>col[:,0]*1.2)&(ff>.06)&(an<-15)
for S_,p,xs in(('L',pL,x),('R',pR,x)):
    C['Toes.'+S_]=p&(z<.062);C['Foot.'+S_]=p&(z>.105)&(z<.225);C['Shin.'+S_]=p&(z>.335)&(z<.485)&((x>.05) if S_=='L' else (x<-.300))|p&(z>=.485)&(z<.57)&((x>.085) if S_=='L' else (x<-.385))
    C['Thigh.'+S_]=p&(z>.47)&((x>.004)&(x<.034) if S_=='L' else (x<-.272)&(x>-.312)&(z>.49))
for i in range(NT):C[f'Tail{i+1:02d}']=tr&(s>i+(.42 if i else .75))&(s<i+(.58 if i else .85) if i<NT-1 else s>i+.4)
claro=(col.min(1)>.22)&(col.max(1)-col.min(1)<.16)
fixo=np.zeros(n,int);W=np.zeros((n,len(BN)))
for k,m in C.items():
    print(f'{k}:{int(m.sum())}',end=' ');q=m&(fixo>0)
    if q.sum():print('(conflito',int(q.sum()),')',end=' ')
    fixo[m]+=1;W[m,ix[k]]+=1
print();f=fixo>0;W[f]/=W[f].sum(1)[:,None]
L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);w=1/np.maximum(L,1e-4);M=coo_matrix((np.r_[w,w],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();Lp=diags(A(M.sum(1)).ravel())-M
u=~f;lu=splu(Lp[u][:,u].tocsc());W[u]=lu.solve(-(Lp[u][:,f]@W[f]));W=np.clip(W,0,1);W/=W.sum(1)[:,None]
def lap(W):return diags(1/A(M.sum(1)).ravel())@(M@W)
for _ in range(4):W=.5*W+.5*lap(W)
# dentes e garras: um peso so por peca
lc=comps(E,claro);sz=np.bincount(lc[claro],minlength=lc.max()+1);nd=0
for c in np.where((sz>5)&(sz<400))[0]:
    m=claro&(lc==c);a=co[m].mean(0)
    if np.ptp(co[m],0).max()>.13:continue
    if a[1]<-.13 and abs(a[0]+.06)<.17:W[m]=W[m].mean(0);nd+=1
    elif a[2]<.06:W[m]=np.eye(len(BN))[ix['Toes.L' if a[0]>-.1 else 'Toes.R']]
print('dentes rigidos',nd);W=quatro(W);np.save('twin/lab.npy',W.argmax(1));np.savez('twin/w.npz',W=W,BN=BN)
print({k:int((W.argmax(1)==i).sum()) for i,k in enumerate(BN)});me.materials[0].name='TwinHeadedThunderDragon'
if me.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
monta(o,B,W,BN,'Twin_Headed_Thunder_Dragon','twin/rig.blend')
