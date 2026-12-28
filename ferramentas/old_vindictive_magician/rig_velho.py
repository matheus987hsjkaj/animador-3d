# Old Vindictive Magician: esqueleto e pesos novos. uso: python rig_velho.py velho   (depois de prep_velho.py e partes.py; grava velho/rig.blend)
import sys;sys.path.insert(0,'/root/w')
from riglib import *
D=sys.argv[1];NM='Old_Vindictive_Magician';bpy.ops.wm.open_mainfile(filepath=D+'/a.blend');o=bpy.data.objects[NM]
co,E=arr(o);p_=np.load(D+'/partes.npz');l=p_['l'];Kn=list(p_['K']);cls=p_['cls'];n=len(co);x,y,z=co.T;L=lambda *k:np.isin(l,[Kn.index(q) for q in k]);q=abs(x)
st=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));G=graph(co,E);nz=lambda v:A(v,float)/np.linalg.norm(v)
AZ,OU,VM,VI=cls==2,cls==4,cls==5,cls==6
# correcoes por posicao
def poe(m,k):l[m]=Kn.index(k)
poe(L('ombroL','ombroR')&(z>.735)&((q<.17)|(y>-.02)|(z>.80)),'casco');poe(L('ombroL','ombroR')&(y>.0),'casco')
poe(L('casco')&AZ&(z<.72),'bolsa');yb=np.interp(z,[.76,.85,.90,.94,.97],[-.108,-.106,-.094,-.074,-.051]);cp=L('capuz','casco','ombroL','ombroR')&(z>.768)&(q<.20);poe(cp&(y<yb),'capuz');poe(cp&(y>=yb),'casco');poe(L('capuz')&(z>.70)&(y>-.105),'casco')   # vao entre o capacete e o casco
poe(L('peito')&(q>.055)&(z>.58)&(y<-.15)&(VM|OU),'capuz');poe(L('tasset')&(y<-.17)&(z>.40)&(q<.13),'capuz')
poe(L('bracoL','bracoR')&AZ,'capa')
dist=lambda m:dijkstra(G,False,np.where(m)[0],min_only=True)
# --- mao esquerda: dedos a partir das pontas
TIP=dict(Index=(.312,-.53,.639),Middle=(.366,-.534,.602),Ring=(.358,-.503,.542),Little=(.325,-.455,.497),Thumb=(.154,-.468,.543))
mao=L('maoL');tp={k:np.linalg.norm(co-A(v),axis=1).argmin() for k,v in TIP.items()};DT={k:dijkstra(G,False,i) for k,i in tp.items()}
FD=list(TIP);T_=np.stack([DT[k] for k in FD]);dono=T_.argmin(0);CMP=dict(Index=.140,Middle=.135,Ring=.125,Little=.110,Thumb=.110);J={}
cen=lambda k,s:co[mao&(dono==FD.index(k))&(abs(DT[k]-s)<.011)].mean(0)
for k in FD:J[k]=[cen(k,CMP[k]*.97),cen(k,CMP[k]*.52),co[tp[k]]]
EL,WR={},{}
ringL=L('anteL')&(y>-.20);rL=co[ringL].mean(0);ml=mao&(y>-.312);WR['L']=co[ml].mean(0);print('anel L',rL,'punho L',WR['L'])
ringR=L('anteR')&(y>-.125);rR=co[ringR].mean(0);mr=L('maoR')&(y>-.235)&(x>-.25);WR['R']=co[mr].mean(0);print('anel R',rR,'punho R',WR['R'])
EL['L']=rL+[0,.030,-.004];EL['R']=rR+[0,.020,-.004];SH={'L':A([.195,-.075,.690]),'R':A([-.195,-.070,.690])}
palma=np.mean([J[k][0] for k in('Index','Middle','Ring','Little')],0);print('palma',palma,{k:[v.round(3).tolist() for v in w] for k,w in J.items()})
verd=(cls==1)&(x<-.10);grip=co[verd&(abs(z-.50)<.02)].mean(0);gt=co[verd&(abs(z-.63)<.02)].mean(0);g0=(grip+gt)/2;print('eixo',grip,gt)
B=[('Root',None,(0,0,0),(0,0,.1)),('Hips','Root',(0,.02,.40),(0,.02,.47)),('Spine','Hips',(0,.02,.47),(0,.01,.56)),('Chest','Spine',(0,.01,.56),(0,.01,.72)),('Head','Chest',(0,-.075,.715),(0,-.13,.90)),('Jaw','Head',(0,-.195,.705),(0,-.275,.650)),('Bag','Chest',(0,.12,.74),(0,.26,.50))]
for s in'LR':
    k=1 if s=='L' else -1
    B+=[('Shoulder.'+s,'Chest',(.09*k,-.05,.70),tuple(SH[s])),('UpperArm.'+s,'Shoulder.'+s,tuple(SH[s]),tuple(EL[s])),('Forearm.'+s,'UpperArm.'+s,tuple(EL[s]),tuple(WR[s])),('Hand.'+s,'Forearm.'+s,tuple(WR[s]),tuple(palma if s=='L' else g0))]
for k in FD:B+=[(k+'1','Hand.L',tuple(J[k][0]),tuple(J[k][1])),(k+'2',k+'1',tuple(J[k][1]),tuple(J[k][2]))]
B+=[('Staff','Hand.R',tuple(g0),tuple(g0+nz(gt-grip)*.2))]
NC=8;CA=np.radians([48,85,122,158,202,238,275,312]);cx,cy=0.,.02   # capa: aberta na frente. 0 = frente, + = lado L
an=np.arctan2(x-cx,-(y-cy))%(2*np.pi);rad=np.hypot(x-cx,y-cy);capa=L('capa')
for i,a in enumerate(CA):
    u=A([np.sin(a),-np.cos(a),0]);pp=[]
    for zz,h in((.60,.07),(.37,.05),(.13,.05)):
        m=capa&(abs(z-zz)<h)&(np.cos(an-a)>.95);r=np.median(rad[m]) if m.sum()>3 else (pp[-1][1] if pp else .20);pp.append((A([cx,cy,zz])+u*r,r))
    print('capa',i,[round(float(q_[1]),3) for q_ in pp]);B+=[(f'Cape{i}a','Chest',tuple(pp[0][0]),tuple(pp[1][0])),(f'Cape{i}b',f'Cape{i}a',tuple(pp[1][0]),tuple(pp[2][0]))]
NS=8;ms=L('manto')
for i in range(NS):
    a=2*np.pi*i/NS;u=A([np.sin(a),-np.cos(a),0])
    for nm,zz in(('Mid',.22),('Hem',.015)):
        m=ms&(abs(z-zz)<(.02 if nm=='Hem' else .05))&(np.cos(an-a)>.9);r=np.percentile(rad[m],70) if m.sum()>2 else .23;p=A([cx,cy,zz])+u*r;B+=[(f'{nm}{i}','Root',tuple(p),tuple(p+[0,0,.05]))]
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)));bd={b[0]:b for b in B}
def poep(m,**k):W[m]=0;[W.__setitem__((m,ix[a.replace('_','.')]),b[m] if hasattr(b,'shape') else b) for a,b in k.items()]
# tronco por altura
h1,h2=st((z-.42)/.10),st((z-.50)/.11);W[:,ix['Hips']]=1-h1;W[:,ix['Spine']]=h1*(1-h2);W[:,ix['Chest']]=h1*h2
poep(L('tasset'),Hips=np.ones(n));t_=L('tasset');k=st((z-.44)/.10);W[t_,ix['Hips']]=1-k[t_];W[t_,ix['Spine']]=k[t_]
pt=L('peito');k=st((z-.46)/.09);W[pt]=0;W[pt,ix['Spine']]=1-k[pt];W[pt,ix['Chest']]=k[pt]
m=L('casco');W[m]=0;W[m,ix['Chest']]=1
# capuz e rosto: uma peca so com a cabeca; as abas da frente descem para o peito
m=L('capuz','rosto');k=np.where(L('rosto'),np.where((y<-.205)|(cls==3),1.,st((z-.620)/.06)),st((z-.60)/.09));dcs=dist(L('casco'));k=np.where(L('capuz'),k*st(dcs/.050),k);W[m]=0;W[m,ix['Head']]=k[m];W[m,ix['Chest']]=1-k[m]   # perto do casco o capacete cede aos poucos
# queixo
k=st((.682-z)/.012)*st((-.212-y)/.02)*st((.052-q)/.016)*(L('rosto')&(cls!=3));print('queixo',(k>.5).sum())
W[:,ix['Jaw']]=W[:,ix['Head']]*k;W[:,ix['Head']]*=1-k
# bolsa das costas
m=L('bolsa');k=st((.74-z)/.16);W[m]=0;W[m,ix['Bag']]=k[m];W[m,ix['Chest']]=1-k[m]
# ombreiras
for s in'LR':m=L('ombro'+s);k=st((q-.085)/.045);W[m]=0;W[m,ix['Shoulder.'+s]]=k[m];W[m,ix['Chest']]=1-k[m]
# manga: do tronco ao cotovelo
for s in'LR':
    m=L('braco'+s);da=dist(L('ante'+s));dt=dist(L('peito','tasset','casco')|L('capa'));k=st((dt/(da+dt+1e-9)-.10)/.45);u=nz(EL[s]-SH[s]);W[m]*=(1-k[m])[:,None];W[m,ix['UpperArm.'+s]]+=k[m]
    m=L('ante'+s);W[m]=0;W[m,ix['Forearm.'+s]]=1
# mao direita e cajado
m=L('maoR');W[m]=0;W[m,ix['Hand.R']]=1;f=nz(WR['R']-EL['R']);k=st(((co-WR['R'])@f+.022)/.03);W[m,ix['Hand.R']]=k[m];W[m,ix['Forearm.R']]=1-k[m]
caj=L('cajado');W[caj]=0;W[caj,ix['Staff']]=1
# mao esquerda
W[mao]=0;f=nz(WR['L']-EL['L']);k=st(((co-WR['L'])@f+.018)/.036)
for i in np.where(mao|L('anteL'))[0]:
    if l[i]==Kn.index('anteL') and k[i]==0:continue
    if not mao[i]:W[i]=0;W[i,ix['Forearm.L']]=1-k[i]*.5;W[i,ix['Hand.L']]=k[i]*.5;continue
    d_=T_[:,i];j=dono[i];nm=FD[j];Lc=CMP[nm];s1=float(st((Lc*1.12-d_[j])/(Lc*.30)));s2=float(st((Lc*.62-d_[j])/(Lc*.20)));W[i,ix['Forearm.L']]=1-k[i];W[i,ix['Hand.L']]=k[i]*(1-s1);W[i,ix[nm+'1']]=k[i]*s1*(1-s2);W[i,ix[nm+'2']]=k[i]*s1*s2
# capa: correntes por angulo e altura; solta aos poucos do peito
k0=st((.68-z)/.20);lo=1-st((z-.27)/.17);ang=np.where(an<CA[0],CA[0],np.where(an>CA[-1],CA[-1],an));w=np.zeros((n,NC))
for i in range(NC-1):
    f=(ang-CA[i])/(CA[i+1]-CA[i]);m=(f>=0)&(f<=1);f=f*f*(3-2*f);w[m,i]=1-f[m];w[m,i+1]=f[m]
w/=w.sum(1)[:,None]
W[capa]=0;W[capa,ix['Chest']]=1-k0[capa]
for i in range(NC):W[capa,ix[f'Cape{i}a']]=(k0*w[:,i]*(1-lo))[capa];W[capa,ix[f'Cape{i}b']]=(k0*w[:,i]*lo)[capa]
# manto: quadril -> meio -> barra presa no chao
a=(an/(2*np.pi)*NS)%NS;i0=np.floor(a).astype(int);f=a-i0;f=f*f*(3-2*f);kb=st((.42-z)/.20);kh=1-st((z-.02)/.19)
W[ms]=0;h1_=st((z-.42)/.09);W[ms,ix['Hips']]=(1-kb)[ms]*(1-h1_[ms]);W[ms,ix['Spine']]=(1-kb)[ms]*h1_[ms]
for i in range(NS):
    wi=np.where(i0==i,1-f,0)+np.where((i0+1)%NS==i,f,0);W[ms,ix[f'Mid{i}']]+=(kb*wi*(1-kh))[ms];W[ms,ix[f'Hem{i}']]+=(kb*wi*kh)[ms]
# centro da base (fundo do manto) nao tem angulo: media de todos
rig=caj|L('maoR','anteR','casco')|mao|(L('anteL')&(y>-.27))|(L('rosto')&((y<-.205)|(cls==3)))|(L('capuz')&(z>.74)&(dcs>.050))|(ms&(z<.01))
it=np.where(L('bracoL','bracoR'),8,np.where(capa|ms,4,3));W=suaviza(E,W,it,rig)
W=quatro(W);dm=A(BN)[W.argmax(1)];print({k:int((dm==k).sum()) for k in BN});print('sem peso',(W.sum(1)<.99).sum())
m=o.data.materials[0]
monta(o,B,W,BN,NM,'/root/w/'+D+'/rig.blend')
