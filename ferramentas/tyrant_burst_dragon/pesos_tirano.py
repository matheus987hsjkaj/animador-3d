# esqueleto e pesos do Tyrant Burst Dragon. coordenadas do modelo original na cena do Blender (x esquerda do monstro, -y frente, z altura)
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow,breadth_first_order as bfo,connected_components as cc
A=np.array;ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
# linha do corpo: ponta da cauda -> quadril -> cabeca
TAIL=[(.150,.335,.325),(.075,.290,.375),(.020,.262,.405),(-.035,.255,.450),(-.060,.268,.510),(-.056,.315,.575),(-.030,.375,.620),(.015,.432,.645),(.070,.475,.625),(.125,.492,.570),(.170,.480,.500),(.200,.445,.420),(.208,.395,.345),(.195,.335,.275),(.160,.270,.220),(.115,.205,.190)]
TRON=[(.080,.140,.185),(.055,.075,.205),(.050,.030,.285),(.042,-.020,.365),(.036,-.055,.430)]
PESC=[(.026,-.095,.485),(.010,-.135,.513),(-.008,-.175,.520),(-.024,-.212,.510),(-.034,-.243,.487)]
CAB=[(-.036,-.262,.440)]
NT=12
WG={'L':[(.085,-.020,.430),(.213,.040,.495),(.168,-.165,.668),(.585,-.005,.548)],'R':[(-.030,.000,.430),(-.186,.062,.438),(-.198,-.112,.620),(-.570,-.052,.412)]}
ARM={'L':[(.085,-.060,.410),(.160,-.110,.336),(.225,-.180,.352),(.250,-.225,.375),(.262,-.262,.365),(.262,-.292,.325)],'R':[(-.028,-.045,.410),(-.108,-.088,.310),(-.168,-.160,.300),(-.182,-.178,.290),(-.198,-.196,.272),(-.200,-.205,.235)]}
LEG={'L':[(.118,.020,.235),(.236,-.125,.170),(.196,.018,.092),(.222,-.032,.036),(.275,-.120,.012)],'R':[(-.030,.030,.232),(-.170,-.075,.140),(-.092,.072,.092),(-.118,.035,.036),(-.195,-.015,.014)]}
HJ=A([-.036,-.241,.434])
def proj(P,p,jan=None):
    P=A(P,float);sg=np.diff(P,axis=0);L=np.linalg.norm(sg,axis=1);cu=np.r_[0,np.cumsum(L)];best=np.full(len(p),1e9);s=np.zeros(len(p))
    for i in range(len(sg)):
        t=((p-P[i])@sg[i])/L[i]**2;t2=np.clip(t,-9 if i==0 else 0,9 if i==len(sg)-1 else 1);dd=np.linalg.norm(p-P[i]-np.clip(t,0,1)[:,None]*sg[i],axis=1)
        if jan is not None:dd=dd+1e3*((cu[i+1]<jan[:,0])|(cu[i]>jan[:,1]))
        m=dd<best;best[m]=dd[m];s[m]=cu[i]+t2[m]*L[i]
    return s,best,cu
def reamostra(P,n):
    P=A(P,float);c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,c[-1],n+1);return np.stack([np.interp(t,c,P[:,i]) for i in range(3)],1)
def corte(co,E,nr,fonte,ralo,reg):
    """corte minimo em vertices: separa fonte de ralo dentro de reg, preferindo dobras concavas"""
    ix=-np.ones(len(co),int);k=np.where(reg)[0];ix[k]=np.arange(len(k));m=len(k);e=E[reg[E[:,0]]&reg[E[:,1]]];d=co[e[:,1]]-co[e[:,0]];L=np.linalg.norm(d,axis=1);u=d/np.maximum(L,1e-9)[:,None]
    cv=np.maximum((u*nr[e[:,0]]).sum(1),0)+np.maximum(-(u*nr[e[:,1]]).sum(1),0);w=((.35*L+.002)*np.exp(-3.*cv)*2e5).astype(int)+1
    a,b=ix[e[:,0]],ix[e[:,1]];f=ix[np.where(fonte&reg)[0]];r=ix[np.where(ralo&reg)[0]];B=2*10**8
    G=coo_matrix((np.r_[w,w,np.full(len(f),B),np.full(len(r),B)].astype(np.int32),(np.r_[a,b,np.full(len(f),m),r],np.r_[b,a,f,np.full(len(r),m+1)])),(m+2,m+2)).tocsr()
    F=maximum_flow(G,m,m+1);R=G-F.flow;R.data[R.data<=0]=0;R.eliminate_zeros();v=bfo(R,m,True,False);o=np.zeros(len(co),bool);v=v[v<m];o[k[v]]=True;return o
def pesos(co,E,nr,OW,ON):
    n=len(co);x,y,z=co.T;dom=A(ON)[OW.argmax(1)];t_=lambda P,a,b:((co-A(P[a]))@(A(P[b])-A(P[a])))/((A(P[b])-A(P[a]))**2).sum()
    cor=TRON+PESC;ds,dd,_=proj(cor,co)
    pt=np.full(n,'co',dtype='U3');nucleo=(x>-.012)&(x<.098)&(y>-.12)&(dd<.10)
    for s,q in(('L',1),('R',-1)):
        X=(x-.036)*q
        P=WG[s];f=((X>.165)&(z>.40))|((t_(P,0,1)>.42)&(X>.09)&(z>.40)&(y>-.05));f&=~A([d.startswith('Tail') for d in dom])&~((dom=='Head')|(dom=='Neck')|(dom=='Jaw'))&(y<.2)
        if s=='L':f&=~((y<-.09)&(z<.44))
        reg=(X>-.02)&(y<.13)&(z>.33)&~A([d.startswith('Tail') for d in dom]);w_=corte(co,E,nr,f,nucleo|((z<.40)&(X<.10)),reg);pt[w_]='w'+s
        P=ARM[s];f=(t_(P,0,1)>.40)&(X>.07)&(y<-.045)&(z<.45)&(z>.20)&(np.minimum(proj(P,co)[1],9)<.055)&(pt=='co')&((z>.27)|(y<-.15))
        if s=='L':f&=(z>.30)
        reg=(X>-.01)&(y<.04)&(z>.22)&(pt=='co')&((z>.28)|(y<-.13));a_=corte(co,E,nr,f,(nucleo&(X<.035))|((X<.075)&(y>-.02))|((pt=='co')&(z<.29)&(y>-.13)),reg);pt[a_]='a'+s
        P=LEG[s];f=((X>.125)&(y<.045)&(z<.29)&(y>-.24))|((z<.068)&(y<.16));f&=(X>.05)&(pt=='co')
        if s=='R':f&=~((y<-.13)&(z>.20))
        f&=~((s=='L')&(y>.05)&(z>.075))
        reg=(X>.015)&(z<.33)&(y<.14)&(pt=='co');l_=corte(co,E,nr,f,(nucleo&(X<.05))|((y>.095)&(z>.10))|((X<(.075 if s=='L' else .035))&(z<.23)&(z>.10)&(y<.10)&((y<-.02)|(z>.16)))|((s=='L')&(y>.045)&(z>.10)&(X<.125))|((s=='L')&(X<.075)&(z<.23)&(z>.07)),reg);pt[l_]='l'+s
    # cabeca/pescoco/tronco/cauda ao longo da linha do corpo
    T=A(TAIL);jt={'Tail6_aux1':(0,.42),'Tail6':(0,.50),'Tail5_aux1':(.10,.60),'Tail5':(.18,.75),'Tail4_aux1':(.35,.85),'Tail4':(.45,.95),'Tail3':(.6,1.15),'Tail2_aux1':(.75,1.3),'Tail2':(.85,1.4)}
    LN=np.r_[T,TRON,PESC,CAB];_,_,cu=proj(LN,co[:1]);jan=np.tile([cu[len(T)-3],99.],(n,1))
    for k,v in jt.items():jan[dom==k]=v
    jan[(pt!='co')]=[cu[len(T)],99];s_,d_,cu=proj(LN,co,jan)
    LN=np.r_[T,TRON,PESC,CAB];it0=len(T);cb=cu[it0]+.0
    tb=reamostra(LN[:it0+1][::-1],NT)   # Tail01 (base) .. Tail12 (ponta)
    B=[('Root',None,(0,0,0),(0,0,.05)),('Hips','Root',TRON[1],TRON[2]),('Spine','Hips',TRON[2],TRON[3]),('Chest','Spine',TRON[3],TRON[4])]
    ne=[TRON[4]]+PESC
    for i in range(5):B.append((f'Neck{i+1}','Chest' if i==0 else f'Neck{i}',ne[i],ne[i+1]))
    B+=[('Head','Neck5',PESC[4],(-.036,-.290,.400)),('Jaw','Head',tuple(HJ),(-.036,-.268,.370))]
    for i in range(NT):B.append((f'Tail{i+1:02d}','Hips' if i==0 else f'Tail{i:02d}',tuple(tb[i]),tuple(tb[i+1])))
    EIX={}
    for s in 'LR':
        a=ARM[s]
        for i,(b,p) in enumerate((('Shoulder','Chest'),('Forearm',0),('Hand',0),('Fingers',0),('Claws',0))):
            nm=['UpperArm','Forearm','Hand','Fingers','Claws'][i];B.append((f'{nm}.{s}','Chest' if i==0 else B[-1][0],a[i],a[i+1]))
        w=A(WG[s]);fd=nz(w[2]-w[1]);sp_=w[3]-w[2];sp_=sp_-fd*(sp_@fd);LS=np.linalg.norm(sp_);sp_=sp_/LS;md=(w[1]+w[2])/2;ts=[.0,.24,.48,.74,1.];EIX[s]=(w,fd,sp_,LS,md,ts)
        B.append((f'Wing1.{s}','Chest',tuple(w[0]),tuple(w[1])));B.append((f'Wing2.{s}',f'Wing1.{s}',tuple(w[1]),tuple(w[2])))
        for k in range(1,4):h=md+fd*[0,.02,.0,-.04][k]+sp_*LS*ts[k];tt=md+sp_*LS*ts[k+1];B.append((f'Wing{k+2}.{s}',f'Wing{k+1}.{s}',tuple(h),tuple(tt)))
        l=LEG[s]
        for i,nm in enumerate(('Thigh','Shin','Foot','Toes')):B.append((f'{nm}.{s}','Hips' if i==0 else B[-1][0],l[i],l[i+1]))
    BN=[b[0] for b in B];ix={k:i for i,k in enumerate(BN)};W=np.zeros((n,len(BN)))
    def chain(m,base,bones,S,wd):
        w=np.zeros((m.sum(),len(bones)+1));w[:,0]=1;wd=np.broadcast_to(wd,(len(bones),))
        for j,(b,t) in enumerate(bones):a=ss(S[m],t-wd[j],t+wd[j]);w[:,j+1]=w[:,j]*a;w[:,j]*=1-a
        if isinstance(base,str):W[m,ix[base]]+=w[:,0]
        else:W[m]+=base[m]*w[:,:1]
        for j,(b,_) in enumerate(bones):W[m,ix[b]]+=w[:,j+1]
    al=np.ones(n,bool);S=s_
    # corpo todo primeiro (serve de base para as raizes dos membros)
    frente=al&(S>=cb+.03);tras=~frente
    ct=cu[it0+1];chain(frente,'Hips',[('Spine',cu[it0+2]-.005),('Chest',cu[it0+3]-.01)]+[(f'Neck{i+1}',cu[it0+4+i]) for i in range(5)]+[('Head',cu[it0+9]-.004)],S,[.035,.035,.030,.024,.022,.022,.020,.018])
    Lt=cu[it0];chain(tras,'Hips',[(f'Tail{i+1:02d}',-(Lt*(1-i/NT))) for i in range(NT)],-S,[.045]+[.040]*(NT-1))
    CORPO=W.copy();W[pt!='co']=0
    for s,q in(('L',1),('R',-1)):
        m=pt=='a'+s;sv,_,c=proj(ARM[s],co);chain(m,CORPO,[(f'{b}.{s}',v) for b,v in zip(('UpperArm','Forearm','Hand','Fingers','Claws'),[.020,c[1],c[2],c[3],c[4]])],sv,[.024,.020,.018,.013,.014])
        m=pt=='l'+s;sv,_,c=proj(LEG[s],co)
        # coxa e canela se dobram uma sobre a outra: separa pelo plano do joelho
        l=A(LEG[s]);kn=l[1];b_=nz(nz(l[0]-kn)-nz(l[2]-kn));lado=(co-kn)@b_;can=1-ss(lado,-.020,.012);sv2=co@nz(l[2]-kn)-kn@nz(l[2]-kn);Lc=np.linalg.norm(l[2]-kn)
        baixo=ss(-(z-.092),-.020,.016);ball=A(LEG[s][3]);fr=nz((l[4]-l[3])*[1,1,0]);toe=ss((co-ball)@fr-.35*(z-.036),-.014,.014)*(z<.075)
        coxa=(1-can)*(1-baixo);w=np.zeros((n,4));w[:,3]=baixo*toe;w[:,2]=baixo*(1-toe);w[:,1]=can*(1-baixo);w[:,0]=coxa
        esp=((co-kn)@nz(l[1]-l[2])>.028);w[esp&(z>.09)]=[1,0,0,0]   # espinho do joelho acompanha a coxa
        r=ss((co-l[0])@nz(kn-l[0]),-.045,.045)*1.;r=np.maximum(r,1-(1-can)*(1-baixo))
        W[m]=CORPO[m]*(1-r[m])[:,None]
        for i,nm in enumerate(('Thigh','Shin','Foot','Toes')):W[m,ix[f'{nm}.{s}']]+=w[m,i]*r[m]
        m=pt=='w'+s;w,fd,sp_,LS,md,ts=EIX[s];u=(co-md)@sp_/LS;h=(co-w[1])@fd/np.linalg.norm(w[2]-w[1]);hu=(co-w[0])@(w[1]-w[0])/((w[1]-w[0])**2).sum()
        braco=(hu<.93)&(h<.20)&((q*(co[:,0]-w[1][0]))<.004)&(h<.10+.5*(1-hu))
        c1=np.where(braco|(h<.02)&(u<.05),0,1.)
        W[m]=0;m1=m&(c1==0);sv=hu;chain(m1,CORPO,[(f'Wing1.{s}',.13)],sv,[.16])
        m2=m&(c1==1);chain(m2,f'Wing2.{s}',[(f'Wing{k+2}.{s}',ts[k]-.03) for k in range(1,4)],u,[.10,.11,.11])
    # cabeca e mandibula
    m=(pt=='co')&(S>cu[it0+8]);lin=-.256-(.424-z)*.45;larg=.0015+.012*ss(z,.405,.432)
    j=ss(y-lin,-larg,larg)*(1-ss(z,.418,.446))*(1-ss(abs(x+.037)-.0,.0335,.037))*(1-ss(y,-.226,-.205)*.6);j[~m]=0
    W=W*(1-j)[:,None];W[:,ix['Jaw']]+=j
    # chifres e crista sao da cabeca, nao do pescoco
    hm=(pt=='co')&(((x>.013)&(y<-.215)&(z>.45))|((x<-.087)&(y<-.16)&(z>.45))|((z>.53)&(y<-.247+(z-.54)*.32)&(y<-.19)))
    W[hm]=0;W[hm,ix['Head']]=1
    # emendas entre partes
    W/=np.maximum(W.sum(1),1e-9)[:,None];d=np.maximum(np.bincount(E.ravel(),minlength=n),1)
    def lap(M):
        o=np.zeros_like(M)
        for c in np.where(M.any(0))[0]:o[:,c]=(np.bincount(E[:,0],M[E[:,1],c],n)+np.bincount(E[:,1],M[E[:,0],c],n))/d
        return o
    jn=np.zeros(n);q=E[pt[E[:,0]]!=pt[E[:,1]]].ravel();jn[q]=1
    for _ in range(4):jn=np.maximum(jn,(lap(jn[:,None])[:,0]>0))
    boca=(j>.02)|((z<.45)&(y<-.25)&(pt=='co'))
    for _ in range(14):N=.5*W+.5*lap(W);k=(jn>0)&~boca;W[k]=N[k]
    for _ in range(4):N=.5*W+.5*lap(W);k=~boca;W[k]=N[k]
    return W,B,BN,pt,S,cu,LN,EIX,j
def nz(v):v=np.asarray(v,float);return v/max(np.linalg.norm(v),1e-9)
def quatro(W):
    W=W.copy();np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W[W<.015]=0;return W/W.sum(1)[:,None]
