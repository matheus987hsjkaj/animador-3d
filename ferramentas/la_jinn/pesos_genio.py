# esqueleto e pesos do La Jinn, so com numpy. coordenadas: glb original girado -22 graus (x lado, y altura, z frente)
import numpy as np,heapq
A=np.array;ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
_t=np.radians(-22);GIRO=A([[np.cos(_t),0,-np.sin(_t)],[0,1,0],[np.sin(_t),0,np.cos(_t)]]).T   # P=V@GIRO
AL=[(.150,.745,-.020),(.262,.680,-.290),(.225,.395,-.268),(.160,.235,-.195)]
AR=[(-.140,.625,.030),(-.250,.285,-.040),(-.152,.200,.160),(-.065,.190,.310)]
TL=[(.085,.395,-.080),(.065,.330,-.030),(.070,.268,-.060),(.080,.245,-.145),(.082,.185,-.160),(.066,.130,-.100),(.055,.100,-.015),(.054,.045,.030),(.060,.035,-.045),(.072,.088,-.115),(.100,.062,-.215)]
NK=[(.040,.715,.080),(.042,.730,.150),(.043,.735,.215)]
BL=[(.108,.655,.335),(.122,.580,.335),(.128,.500,.330),(.133,.415,.325)];BR=[(-.055,.655,.335),(-.066,.570,.340),(-.070,.470,.335),(-.052,.365,.325)]
LAB=A([.043,.643,.362])
B=[('Root',None,(0,0,0),(0,.05,0)),('Hips','Root',(.088,.430,-.110),(.075,.500,-.095)),('Spine','Hips',(.075,.500,-.095),(.055,.580,-.055)),('Chest','Spine',(.055,.580,-.055),(.040,.710,.060)),
 ('Neck1','Chest',NK[0],NK[1]),('Neck2','Neck1',NK[1],NK[2]),('Head','Neck2',NK[2],(.043,.86,.30)),('Jaw','Head',(.043,.655,.255),(.043,.560,.325))]
for s,Q in(('L',BL),('R',BR)):
    for i in range(3):B.append((f'Beard{i+1}.{s}','Head' if i==0 else f'Beard{i}.{s}',Q[i],Q[i+1]))
for i in range(10):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',TL[i],TL[i+1]))
for s,Q,c in(('L',AL,(.070,.720,-.010)),('R',AR,(.000,.655,.030))):
    B.append((f'Shoulder.{s}','Chest',c,Q[0]))
    for i,k in enumerate(('UpperArm','Forearm','Hand')):B.append((f'{k}.{s}',f"{['Shoulder','UpperArm','Forearm'][i]}.{s}",Q[i],Q[i+1]))
B+=[('Puff1','Shoulder.L',(.225,.850,-.010),(.225,.955,-.005)),('Puff2','Puff1',(.262,.845,.020),(.280,.735,.025))]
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
def geod(co,E,sem):  # rotulo pela superficie a partir das sementes (-1 = sem rotulo)
    n=len(co);L=np.linalg.norm(co[E[:,0]]-co[E[:,1]],axis=1);nb=[[] for _ in range(n)]
    for (a,b),d in zip(E.tolist(),L.tolist()):nb[a].append((b,d));nb[b].append((a,d))
    D=[1e9]*n;l=sem.tolist();h=[]
    for i in np.where(sem>=0)[0].tolist():D[i]=0.;h.append((0.,i))
    heapq.heapify(h)
    while h:
        d,i=heapq.heappop(h)
        if d>D[i]:continue
        for k,w in nb[i]:
            q=d+w
            if q<D[k]:D[k]=q;l[k]=l[i];heapq.heappush(h,(q,k))
    return A(l)
PT=['torso','bracoL','bracoR','cabeca','pesc','bigL','bigR','cauda','puff','aro']
def pesos(co,E,col):
    n=len(co);x,y,z=co.T;r,g,b=col.T;W=np.zeros((n,len(BN)));sem=np.full(n,-1);dst=lambda c:np.linalg.norm(co-A(c),axis=1)
    ouro=(r>.62*g)&(b<.6*r)&(r>.06);preto=(col.max(1)<.05)
    sL,dL,cL=proj(AL,co);sR,dR,cR=proj(AR,co);sT,dT,cT=proj(TL,co);_,bl,_=proj(BL,co);_,br_,_=proj(BR,co);_,dn,_=proj(NK,co)
    # aro do pescoco: anel inclinado
    ca=A([.043,.710,.150]);na=A([0,-.27,.96]);na/=np.linalg.norm(na);q=co-ca;h=q@na;ra=np.linalg.norm(q-h[:,None]*na,axis=1);aro=(ra>.125)&(ra<.195)&(abs(h)<.045)
    sem[(dst((.03,.62,-.09))<.13)|(dst((.07,.50,-.12))<.10)]=0
    for c,rd in(((.00,.46,.13),.06),((.13,.50,.08),.055),((-.05,.49,.17),.05),((.0,.80,-.06),.10),((-.08,.74,-.03),.08),((.08,.42,-.08),.05)):sem[dst(c)<rd]=0
    sem[(dL<.085)&(sL>.12)&~((x<.115)&(y<.33))]=1;sem[(dst((.235,.74,.00))<.09)&(x>.20)&(y<.83)]=1
    sem[(dR<.080)&(sR>.10)&(x<-.13)]=2;sem[(dR<.09)&(sR>.42)]=2;sem[(dst((-.25,.60,.06))<.10)&(x<-.19)]=2
    sem[(dst((.165,.27,-.205))<.085)&(x>.110)]=1
    sem[(dst((.043,.72,.30))<.085)]=3;sem[(z>.285)&(y>.60)&(abs(x-.043)<.06)]=3
    sem[(dn<.10)&(z>.13)&(z<.185)&(ra<.105)]=4
    sem[(bl<.016)&preto&(y<.645)]=5;sem[(br_<.016)&preto&(y<.645)]=6
    sem[(dT<.05)&(y<.36)&(x<.125)&(x>-.0)]=7
    sem[(y>.90)&(x>.17)&(z>-.07)]=8;clr=(g>.42)&(r>.30)&(y>.68)&(x>.17);sem[clr&(z>-.09)&(y>.86)]=8
    anel=(ra>.112)&(ra<.205)&(abs(h)<.060);sem[ouro&aro]=9;sem[(dst((.122,.715,.235))<.050)&(x>.092)]=3;sem[(dst((-.066,.715,.240))<.050)&(x<-.040)]=3
    sem[(y>.80)&(y<.895)&(x>.03)&(x<.165)&(z<-.075)&(z>-.15)]=0
    l=geod(co,E,sem);solto=l<0
    if solto.any():
        k=np.where(~solto)[0]
        for i in np.where(solto)[0]:l[i]=l[k[((co[k]-co[i])**2).sum(1).argmin()]]
    pt=l.copy()
    def chain(m,par,bones,X,width):
        w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1;wd=np.broadcast_to(width,(len(bones),))
        for j,(bn,st) in enumerate(bones):a=ss(X[m],st-wd[j],st+wd[j]);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
        W[m,ix[par]]+=w[:,0]
        for j,(bn,_) in enumerate(bones):W[m,ix[bn]]+=w[:,j+1]
    m=pt==0;t=.8*(y-.43)+.6*(z+.11);a=ss(t,.000,.075);c=ss(t,.065,.150);W[m,ix['Hips']]=(1-a)[m];W[m,ix['Spine']]=(a*(1-c))[m];W[m,ix['Chest']]=(a*c)[m]
    # ombros puxam a parte de cima do tronco
    for s,cc,rr in(('L',(.17,.78,-.04),.17),('R',(-.15,.68,.02),.17)):
        k=.75*(1-ss(dst(cc),.07,rr))*m*ss(y,.45,.58);W*=(1-k)[:,None];W[:,ix['Shoulder.'+s]]+=k
    m=pt==9;W[m,ix['Chest']]=1
    m=pt==4;chain(m,'Chest',[('Neck1',.022),('Neck2',.072),('Head',.128)],proj(NK,co)[0],[.03,.028,.024])
    m=pt==3;W[m,ix['Head']]=1
    # queixo: abaixo da linha da boca, ate a dobradica
    lin=LAB[1]+.10*(LAB[2]-z);jw=ss(lin-y,-.003,.012)*ss(z,.258,.292)*m;W[:,ix['Head']]-=jw*W[:,ix['Head']];W[:,ix['Jaw']]+=jw
    for k,s,Q in((5,'L',BL),(6,'R',BR)):m=pt==k;chain(m,'Head',[(f'Beard1.{s}',.012),(f'Beard2.{s}',.078),(f'Beard3.{s}',.160)],proj(Q,co)[0],[.010,.028,.03])
    m=pt==7;chain(m,'Hips',[(f'Tail{i+1:02d}',cT[i]) for i in range(10)],sT,[.03,.026,.022,.022,.022,.022,.020,.018,.018,.018])
    m=pt==8;c2=(y<.845)&(z>-.03);W[m,ix['Puff1']]=1;k=ss(-y,-.875,-.835)*(m&(x>.23));W[:,ix['Puff1']]*=1-k;W[:,ix['Puff2']]+=k
    m=pt==1;chain(m,'Shoulder.L',[('UpperArm.L',.05),('Forearm.L',cL[1]),('Hand.L',cL[2]+.005)],sL,[.05,.05,.014])
    m=pt==2;chain(m,'Shoulder.R',[('UpperArm.R',.05),('Forearm.R',cR[1]),('Hand.R',cR[2]+.040)],sR,[.05,.05,.014])
    W/=np.maximum(W.sum(1),1e-9)[:,None];d=np.maximum(np.bincount(E.ravel(),minlength=n),1)
    def lap(M):
        o=np.zeros_like(M)
        for c in np.where(M.any(0))[0]:o[:,c]=(np.bincount(E[:,0],M[E[:,1],c],n)+np.bincount(E[:,1],M[E[:,0],c],n))/d
        return o
    face=(pt==3)&(z>.285);bj=np.zeros(n);q=E[pt[E[:,0]]!=pt[E[:,1]]];gr=lambda a,b_:q[((pt[q[:,0]]==a)&(pt[q[:,1]]==b_))|((pt[q[:,0]]==b_)&(pt[q[:,1]]==a))].ravel()
    for a_,b_,k in((0,1,22),(0,2,22),(0,7,12),(3,4,6),(0,4,5),(0,8,3),(1,8,3)):bj[gr(a_,b_)]=np.maximum(bj[gr(a_,b_)],k)
    al=bj.copy()
    for _ in range(22):al=np.maximum(al,np.maximum.reduceat(np.zeros(1),[0])[0]);N=al.copy();np.maximum.at(N,E[:,0],al[E[:,1]]-1);np.maximum.at(N,E[:,1],al[E[:,0]]-1);al=N
    hold=face|(pt==9)|(pt==5)|(pt==6)
    for it in range(26):N=.45*W+.55*lap(W);k=(al>0)&~hold;W[k]=N[k]
    for _ in range(4):N=.5*W+.5*lap(W);k=~hold;W[k]=N[k]
    # pecas de ouro rigidas: colar no peito, braceletes no antebraco, argolas no braco, brincos na cabeca
    isl=ilhas(n,E,ouro);rg={}
    for c in np.unique(isl[ouro]):
        q=ouro&(isl==c);m_=co[q].mean(0)
        if q.sum()<8 or m_[1]<.13 or (pt[q]==8).mean()>.3 or (m_[0]>.2 and m_[2]>-.05):continue
        if anel[q].mean()>.6 and q.sum()>40:b='Chest'
        else:
            w=W[q].mean(0);cand=['Head','Chest','UpperArm.L','UpperArm.R','Forearm.L','Forearm.R'];b=cand[int(np.argmax([w[ix[k]] for k in cand]))]
            if np.linalg.norm(m_-[.21,.76,-.16])<.12:b='UpperArm.L'
            if np.linalg.norm(m_-[-.23,.45,.07])<.12:b='UpperArm.R'
            if w[ix[b]]<.05:continue
        for _ in range(2):  # inclui a borda da peca
            v=q[E[:,0]]|q[E[:,1]]
            if b in('Forearm.L','Forearm.R'):break
            k=np.zeros(n,bool);k[E[v].ravel()]=1;k&=(anel if b=='Chest' else ~face);q=q|k
            break
        W[q]=0;W[q,ix[b]]=1;rg[int(c)]=(b,int(q.sum()),m_.round(2).tolist())
    return W,pt,rg,int(solto.sum())
def quatro(W):
    W=W.copy();np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W[W<.015]=0;return W/W.sum(1)[:,None]
