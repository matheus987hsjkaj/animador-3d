# esqueleto e pesos do Chaos Emperor Dragon, so com numpy. coordenadas do glb original (x lado, y altura, z frente)
import numpy as np
A=np.array;ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
NK=[(0,.372,.178),(0,.412,.173),(0,.447,.171),(0,.477,.189),(0,.487,.222),(0,.486,.260)]
TL=[(.004,.180,.020),(.024,.156,-.028),(.044,.133,-.080),(.068,.124,-.138),(.100,.132,-.190),(.133,.149,-.235),(.165,.161,-.268),(.198,.162,-.295),(.230,.146,-.320),(.254,.120,-.336),(.272,.088,-.346)]
MJ=[(0,.522,.262),(0,.530,.212),(0,.508,.162),(0,.472,.114),(0,.425,.078),(0,.372,.052)]
AR=[(.040,.338,.178),(.078,.332,.184),(.148,.317,.194),(.214,.313,.210),(.246,.300,.221),(.276,.297,.226),(.306,.288,.227)]
WG=[(.036,.358,.162),(.115,.385,.158),(.180,.430,.160),(.255,.455,.160),(.330,.410,.163),(.405,.340,.168),(.480,.200,.180)]
LG=[(.048,.200,.090),(.100,.120,.155),(.099,.086,.056),(.106,.030,.072),(.135,.008,.170)]
HJ=A([0,.4815,.281])
B=[('Root',None,(0,0,0),(0,.05,0)),('Hips','Root',(0,.195,.062),(0,.245,.105)),('Spine','Hips',(0,.250,.115),(0,.300,.150)),('Chest','Spine',(0,.302,.150),(0,.365,.175))]
for i in range(5):B.append((f'Neck{i+1}','Chest' if i==0 else f'Neck{i}',NK[i],NK[i+1]))
B+=[('Head','Neck5',NK[5],(0,.500,.330)),('Jaw','Head',tuple(HJ),(0,.447,.318))]
for i in range(5):B.append((f'Mane{i+1}','Head' if i==0 else f'Mane{i}',MJ[i],MJ[i+1]))
for i in range(10):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',TL[i],TL[i+1]))
for s,q in(('L',1),('R',-1)):
    m=lambda p:(p[0]*q,p[1],p[2])
    for i,(b,p) in enumerate((('Shoulder','Chest'),('UpperArm','Shoulder'),('Forearm','UpperArm'),('Hand','Forearm'),('Fingers','Hand'),('Claws','Fingers'))):B.append((f'{b}.{s}',p if p=='Chest' else f'{p}.{s}',m(AR[i]),m(AR[i+1])))
    for i in range(6):B.append((f'Wing{i+1}.{s}','Chest' if i==0 else f'Wing{i}.{s}',m(WG[i]),m(WG[i+1])))
    for i,(b,p) in enumerate((('Thigh','Hips'),('Shin','Thigh'),('Foot','Shin'),('Toes','Foot'))):B.append((f'{b}.{s}',p if p=='Hips' else f'{p}.{s}',m(LG[i]),m(LG[i+1])))
BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)}
def proj(P,p):
    P=A(P,float);sg=np.diff(P,axis=0);L=np.linalg.norm(sg,axis=1);cu=np.r_[0,np.cumsum(L)];best=np.full(len(p),1e9);s=np.zeros(len(p))
    for i in range(len(sg)):
        t=((p-P[i])@sg[i])/L[i]**2;t2=np.clip(t,-9 if i==0 else 0,9 if i==len(sg)-1 else 1);dd=np.linalg.norm(p-P[i]-np.clip(t,0,1)[:,None]*sg[i],axis=1);m=dd<best;best[m]=dd[m];s[m]=cu[i]+t2[m]*L[i]
    return s,best,cu
def ilhas(n,E,m=None):
    l=np.arange(n);e=E if m is None else E[m[E[:,0]]&m[E[:,1]]]
    while 1:
        a=np.minimum(l[e[:,0]],l[e[:,1]]);k=l.copy();np.minimum.at(k,e[:,0],a);np.minimum.at(k,e[:,1],a);k=k[k]
        if (k==l).all():return l
        l=k
def pesos(co,E,col,OW,ON):
    n=len(co);x,y,z=co.T;ax=abs(x);sd=np.where(x>0,'L','R');r,g,b=col.T
    gr=lambda *q:OW[:,[any(t in k for t in q) for k in ON]].sum(1)
    pt=A(['wg','ar','lg','tl','nk','hd','mn','to'],dtype='U4')[np.stack([gr('Wing'),gr('Shoulder','Arm','Hand','Index','Middle','Ring'),gr('Leg','Foot','Toes'),gr('Tail'),gr('Neck'),gr('Head','Jaw'),gr('Mane'),gr('Hips','Spine','Chest','Root')],1).argmax(1)]
    lar=(r>.30)&(r>1.75*b)&(r>1.55*g)&(y>.33)&(ax<.06)&(z<.292)&(y<.553)&((y>.505)|(z<.165))
    pt[pt=='mn']='nk';pt[(z>.262)&(y>.42)&(ax<.07)]='hd';pt[(pt=='hd')&(z<.250)&(y<.512)&(ax<.028)]='nk';pt[(pt=='nk')&(y>.512)]='hd';pt[(pt=='nk')&(z<.135)&(y>.36)&(ax<.05)]='mn';pt[lar]='mn'
    pt[(pt=='wg')&(ax<.042)&(z>.17)]='to';pt[(pt=='ar')&(ax<.045)]='to'
    # limpa ilhas pequenas de rotulo
    for _ in range(6):
        e=E[pt[E[:,0]]==pt[E[:,1]]];l=ilhas(n,e);sz=np.bincount(l,minlength=n);cr=E[l[E[:,0]]!=l[E[:,1]]];cr=np.r_[cr,cr[:,::-1]];k=0
        for c in np.unique(l):
            if sz[c]<90:
                q=cr[l[cr[:,0]]==c]
                if len(q):
                    v=max(q[:,1],key=lambda v:sz[l[v]])
                    if sz[l[v]]>sz[c]:pt[l==c]=pt[v];k+=1
        if not k:break
    W=np.zeros((n,len(BN)))
    def chain(m,par,bones,X,width):
        w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1;wd=np.broadcast_to(width,(len(bones),))
        for j,(bn,st) in enumerate(bones):a=ss(X[m],st-wd[j],st+wd[j]);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
        if callable(par):par(m,w[:,0])
        else:W[m,ix[par]]+=w[:,0]
        for j,(bn,_) in enumerate(bones):W[m,ix[bn]]+=w[:,j+1]
    def torso(m,w=1.):
        t=(y+.55*(z-.12))[m];a=ss(t,.235,.265);c=ss(t,.285,.312);w=np.ones(m.sum())*w;W[m,ix['Hips']]+=w*(1-a);W[m,ix['Spine']]+=w*a*(1-c);W[m,ix['Chest']]+=w*a*c
    torso(pt=='to')
    m=pt=='nk';s,_,cu=proj(NK,co);chain(m,'Chest',[(f'Neck{i+1}',cu[i]+(.006 if i==0 else 0)) for i in range(5)],s,.014)
    m=pt=='tl';s,_,cu=proj(TL,co);chain(m,'Hips',[(f'Tail{i+1:02d}',cu[i]+(.012 if i==0 else 0)) for i in range(10)],s,[.030]+[.018]*9)
    # cabeca e mandibula
    m=pt=='hd';lin=.4785-.8*(z-.30);sg_=y-np.maximum(np.minimum(lin,.4935),.44);larg=.0012+.010*ss(-z,-.292,-.272)
    j=(1-ss(sg_,-larg,larg))*ss(z,.262,.284)*(y<.492)
    e=ilhas(n,E);cn=np.bincount(e,minlength=n)
    for c in np.unique(e):  # dentes soltos inteiros
        if cn[c]<200:q=e==c;v=co[q].mean(0);j[q]=float(v[1]<.475-.75*(v[2]-.30));m=m|q;W[q]=0;pt[q]='hd'
    W[m,ix['Jaw']]=j[m];W[m,ix['Head']]=1-j[m]
    m=pt=='mn';s,_,cu=proj(MJ,co);chain(m,'Head',[(f'Mane{i+1}',cu[i]+(.012 if i==0 else 0)) for i in range(5)],s,.022)
    ow=lambda *q:gr(*q)
    for S,q in(('L',1),('R',-1)):
        sel=sd==S;c2=co*[q,1,1]
        m=(pt=='ar')&sel;s,_,cu=proj(AR[1:],c2);chain(m,'Shoulder.'+S,[('UpperArm.'+S,.012),('Forearm.'+S,cu[1]),('Hand.'+S,cu[2]),('Fingers.'+S,cu[3]),('Claws.'+S,cu[4])],s,[.008,.013,.012,.011,.010])
        m=(pt=='wg')&sel;fin=m&(ax<.166)&(y<.4765)&(y>np.maximum(.385+(ax-.09)*.45,.383));w2=m&~fin
        chain(w2,'Chest',[(f'Wing{i+1}.{S}',WG[i][0]+(.014 if i==0 else 0)) for i in range(6)],ax,[.016,.026,.028,.030,.030,.030])
        W[fin,ix['Chest']]=.30;W[fin,ix['Wing1.'+S]]=.70
        m=(pt=='lg')&sel;P='Left' if S=='L' else 'Right';o=np.stack([ow(P+'UpperLeg'),ow(P+'LowerLeg'),ow(P+'Foot'),ow(P+'Toes')],1);l=o.argmax(1)
        l=np.where((z<.045)&(y<.115)&(l<2)&(y>.055),2,l);l=np.where((y<.030)|((z>.105)&(y<.055)),3,l);l=np.where((l==3)&(z<.055)&(y>.012),2,l)
        for i,k in enumerate(('Thigh','Shin','Foot','Toes')):W[m&(l==i),ix[f'{k}.{S}']]=1
    bad=W.sum(1)<.5;W[bad,ix['Hips']]=1;W/=W.sum(1)[:,None]
    d=np.maximum(np.bincount(E.ravel(),minlength=n),1)
    def lap(M):
        o=np.zeros_like(M)
        for c in np.where(M.any(0))[0]:o[:,c]=(np.bincount(E[:,0],M[E[:,1],c],n)+np.bincount(E[:,1],M[E[:,0],c],n))/d
        return o
    hold=((pt=='hd')&(z>.284))|(cn[e]<200)
    jt=np.zeros(n);q=E[pt[E[:,0]]!=pt[E[:,1]]].ravel();jt[q]=1;dm=W.argmax(1);q=E[(dm[E[:,0]]!=dm[E[:,1]])&(pt[E[:,0]]=='lg')&(pt[E[:,1]]=='lg')].ravel();jt[q]=1
    for _ in range(3):jt=np.maximum(jt,(lap(jt[:,None])[:,0]>0))
    for _ in range(12):N=.5*W+.5*lap(W);k=(jt>0)&~hold;W[k]=N[k]
    for _ in range(3):N=.5*W+.5*lap(W);k=~hold;W[k]=N[k]
    return W,pt,int(bad.sum())
def quatro(W):
    W=W.copy();np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W[W<.015]=0;return W/W.sum(1)[:,None]
