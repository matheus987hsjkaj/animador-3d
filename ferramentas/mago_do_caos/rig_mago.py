# Mago do Caos: a.blend (sem esqueleto) -> rig.blend. A malha ja vem em pecas soltas (corpo, bracos, cabelo, cajado), entao o peso sai da peca e da posicao. rodar em /root/w
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='mago/a.blend');o=bpy.data.objects['Mago_do_Caos'];co,E=arr(o);n=len(co);x,y,z=co.T
l=comps(E,np.ones(n,bool));u,c=np.unique(l,return_counts=True)
def peca(px,tol=.02,mn=0):  # peca cuja caixa bate com a medida
    for q in u:
        m=l==q
        if m.sum()>=mn and abs(np.r_[co[m].min(0),co[m].max(0)]-A(px)).max()<tol:return m
    raise SystemExit('peca nao achada %s'%(px,))
CORPO=peca([-.146,-.164,0,.175,.083,.8],mn=1500);CAB=peca([-.282,-.052,.507,.282,.221,.931],mn=1500);BR=peca([-.206,-.175,.527,-.073,.056,.696],mn=500);BL=peca([.084,-.099,.407,.145,.055,.697],mn=500);ROSTO=peca([-.039,-.051,.769,.047,.036,.856],mn=300);CAJ=peca([-.221,-.221,-.023,-.144,-.067,.975],mn=300)
MEC={'L':peca([.034,-.041,.718,.06,.005,.844],.008),'R':peca([-.049,-.043,.717,-.02,.002,.843],.008)};GEMA=peca([-.195,-.207,.843,-.162,-.172,.895],.006)
c0=.006
SH={'L':A([.104,.036,.735]),'R':A([-.095,.036,.735])};EL={'L':A([.124,.010,.560]),'R':A([-.128,.006,.566])};WR={'L':A([.126,-.052,.466]),'R':A([-.158,-.095,.560])}
TOP=co[CAJ][z[CAJ].argmax()];BOT=co[CAJ][z[CAJ].argmin()];GRIP=BOT+(TOP-BOT)*((.553-BOT[2])/(TOP[2]-BOT[2]));print('cajado',TOP,BOT,GRIP)
B=[('Root',None,(0,0,0),(0,0,.08)),('Hips','Root',(c0,-.035,.495),(c0,-.035,.56)),('Spine','Hips',(c0,-.036,.575),(c0,-.03,.635)),('Chest','Spine',(c0,-.022,.64),(c0,.02,.75)),('Neck','Chest',(c0,.005,.762),(c0,-.002,.80)),('Head','Neck',(c0,-.004,.803),(c0,-.004,.93))]
for s,q in(('L',1),('R',-1)):
    k=0 if s=='L' else 1;hp=[(.049,-.037,.475),(-.036,-.039,.475)][k];kn=[(.072,-.043,.275),(-.061,-.049,.275)][k];an=[(.100,-.036,.066),(-.088,-.043,.066)][k];ba=[(.130,-.088,.020),(-.110,-.100,.020)][k];tp=[(.170,-.14,.008),(-.140,-.158,.008)][k]
    hd=(.112,-.078,.42) if s=='L' else tuple(GRIP)
    B+=[('Shoulder.'+s,'Chest',(c0+.03*q,.03,.735),tuple(SH[s])),('Pad.'+s,'Shoulder.'+s,tuple(SH[s]),tuple(SH[s]+A([.045*q,0,-.03]))),('UpperArm.'+s,'Shoulder.'+s,tuple(SH[s]),tuple(EL[s])),('Forearm.'+s,'UpperArm.'+s,tuple(EL[s]),tuple(WR[s])),('Hand.'+s,'Forearm.'+s,tuple(WR[s]),hd),
     ('Thigh.'+s,'Hips',hp,kn),('Shin.'+s,'Thigh.'+s,kn,an),('Foot.'+s,'Shin.'+s,an,ba),('Toes.'+s,'Foot.'+s,ba,tp)]
B+=[('Cajado','Hand.R',tuple(GRIP),tuple(GRIP+(TOP-GRIP)*.25))]
# cabelo: 5 mechas em leque, 3 ossos cada
RZ=A([c0,.055,.815]);ANG=[0,32,68];CH={}
hair=CAB&(z<.80)
G0=graph(co,E)
topo=CAB&((z>.875)|((abs(x-c0)>.082)&(abs(x-c0)<.14)&(y>.055)&(y<.108)&(z>.845)&(z<.88))|((y<.02)));pont=CAB&(z<.74)
DD=[dijkstra(G0,False,np.where(m)[0],min_only=True) for m in(topo,CAB&(z<.79)&(y>.06))]
soft=np.clip((DD[0]-DD[1]*.35)/.06,0,1)   # 0 = capacete, 1 = cabelo
CAPAC=CAB&(DD[0]<=DD[1]);cab=CAB&~CAPAC;print('capacete',CAPAC.sum(),'cabelo',cab.sum(),co[cab].min(0).round(2),co[cab].max(0).round(2))
d=co-RZ;rad=np.linalg.norm(d,axis=1);th=np.degrees(np.arctan2(d[:,0],np.maximum(-d[:,2],1e-3)*.9+d[:,1]*.35))
for nm,a in(('C',0),('L1',32),('L2',68),('R1',-32),('R2',-68)):
    m=cab&(abs(th-a)<13);P=[RZ]
    for r in(.10,.20,.31):
        k=m&(abs(rad-r)<.03);P.append(co[k].mean(0) if k.sum()>3 else P[-1]+(P[-1]-(P[-2] if len(P)>1 else RZ-A([0,-.05,.05])))*.9)
    CH[nm]=P;print('mecha',nm,m.sum(),[p.round(3).tolist() for p in P])
    for i in range(3):B.append((f'Cabelo{nm}_{i+1}','Head' if i==0 else f'Cabelo{nm}_{i}',tuple(P[i]),tuple(P[i+1])))
for s in'LR':m=MEC[s];p=co[m];a=p[p[:,2]>.835].mean(0);b=p[p[:,2]<.735].mean(0);B.append(('Mecha.'+s,'Head',tuple(a),tuple(b)))
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
S=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def mis(m,ks,ws):
    for k,w in zip(ks,ws):W[m,ix[k]]+=w[m]
one=np.ones(n)
# corpo
m=CORPO
hz=S(.548,.592,z);sz=S(.615,.665,z);nk=S(.762,.79,z)*(abs(x-c0)<.045);up=[1-hz,hz*(1-sz),hz*sz*(1-nk),nk]
tr=m&(z>=.44);mis(tr,['Hips','Spine','Chest','Neck'],up)
for s,q in(('L',1),('R',-1)):
    X=(x-c0)*q
    pd=S(.066,.098,X)*S(.655,.675,z)*(X>0);k=m&(pd>0);W[k]*=(1-pd[k])[:,None];W[k,ix['Pad.'+s]]+=pd[k]
    lado=m&(X>=0)&(z<.52);t=S(.515,.435,z+.35*np.maximum(.03-X,0));  # coxa entra mais alto do lado de fora
    kn=S(.300,.250,z);an=S(.085,.055,z);yb=[-.088,-.100][q<0];to=S(yb+.014,yb-.014,y)*(z<.07);W[lado]=0
    leg=[1-t,t*(1-kn),t*kn*(1-an),t*an*(1-to),t*an*to];mis(lado,['Hips','Thigh.'+s,'Shin.'+s,'Foot.'+s,'Toes.'+s],leg)
# bracos: divide pelo cotovelo e pelo punho
for s,m in(('L',BL),('R',BR)):
    a,b,c_=SH[s],EL[s],WR[s];n1=(b-a)/np.linalg.norm(b-a);n2=(c_-b)/np.linalg.norm(c_-b);nb=n1+n2;nb/=np.linalg.norm(nb);e=S(-.022,.022,(co-b)@nb);w=S(-.010,.010,(co-c_)@n2)*(e>.99);mis(m,['UpperArm.'+s,'Forearm.'+s,'Hand.'+s],[1-e,e*(1-w),e*w])
W[CAJ|GEMA]=0;W[CAJ|GEMA,ix['Cajado']]=1
h=np.maximum(S(.775,.812,z),1-S(-.020,.004,y));mis(ROSTO,['Neck','Head'],[1-h,h]);W[CAPAC,ix['Head']]=1   # o rosto inteiro, com o queixo, fica rigido na cabeca; so a nuca mistura com o pescoco
# cabelo: interpola entre mechas (angulo) e entre os 3 ossos (distancia da raiz)
AN=A([-68,-32,0,32,68.]);NM=['R2','R1','C','L1','L2'];i=np.where(cab)[0];t=np.interp(th[i],AN,np.arange(5));a=np.minimum(t.astype(int),3);fa=t-a;fa=fa*fa*(3-2*fa)
r=np.interp(rad[i],[.04,.125,.225],[0,1,2]);b=np.minimum(r.astype(int),1);fb=r-b
for da,wa in((0,1-fa),(1,fa)):
    for db,wb in((0,1-fb),(1,fb)):
        for q,aa,bb,w in zip(i,a+da,b+db,wa*wb):W[q,ix[f'Cabelo{NM[aa]}_{bb+1}']]+=w
# raiz do cabelo presa na cabeca
rz=np.zeros(n);rz[cab]=1-S(.0,.05,(DD[0]-DD[1])[cab]);rz[cab]=np.maximum(rz[cab],1-S(.02,.07,rad[cab]));W[cab]*=(1-rz[cab])[:,None];W[cab,ix['Head']]+=rz[cab]
for s in'LR':m=MEC[s];t=S(.835,.775,z);mis(m,['Head','Mecha.'+s],[1-t,t])
# suaviza so o corpo (quadril, ombro)
fixo=~CORPO;W=suaviza(E,W/np.maximum(W.sum(1),1e-9)[:,None],np.where(CORPO,3,0),fixo)
# pecas pequenas (botoes, fivelas, gemas): rigidas, com o peso medio da superficie mais proxima
feito=CORPO|CAB|BR|BL|ROSTO|CAJ|GEMA|MEC['L']|MEC['R'];base=np.where(CORPO|CAPAC|BR|BL)[0];T_=cKDTree(co[base])
for q in u:
    m=l==q
    if feito[m].any():continue
    p=co[m];ce=p.mean(0);w=W[base[T_.query(p)[1]]].mean(0)
    if ce[2]>.80 and p[:,2].max()>.81:w=np.eye(len(BN))[ix['Head']]
    elif p.shape[0]>60 and abs(np.ptp(p,0)[0]-.066)<.012 and .675<ce[2]<.70:w=np.eye(len(BN))[ix['Pad.L' if ce[0]>0 else 'Pad.R']]
    elif np.ptp(p[:,0])>.09 and ce[2]<.6:w=np.eye(len(BN))[ix['Hips']]
    W[m]=w
W=quatro(W);dm=W.argmax(1);np.save('mago/lab.npy',dm)
print({k:int((dm==i).sum()) for i,k in enumerate(BN)},'sem peso',int((W.sum(1)<.99).sum()))
monta(o,B,W,BN,'Mago_do_Caos','mago/rig.blend')
