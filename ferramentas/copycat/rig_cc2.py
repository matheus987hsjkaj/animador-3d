if CORTA:   # solta o espelho da faixa do chapeu (o Tripo colou)
    lab=W1.argmax(1);em=lambda *k:np.isin(lab,[kx[q] for q in k]);n0=len(o.data.vertices)
    pc=o.data.attributes.new('peca','INT','POINT');pc.data.foreach_set('value',lab)
    corta(o,em('espelho'),em('bola','faixa','gola','chapeu','anelL','anelR'),liso=2)
    print('vertices',n0,'->',len(o.data.vertices),'tris',sum(len(p.vertices)-2 for p in o.data.polygons));open('cc/pecas.txt','w').write(' '.join(K))
    bpy.ops.wm.save_as_mainfile(filepath='cc/b.blend');sys.exit()
BN=[q[0] for q in B];ix={k:i for i,k in enumerate(BN)};HB={q[0]:A(q[2],float) for q in B};TB={q[0]:A(q[3],float) for q in B}
st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));W=np.zeros((n,len(BN)))
def rep(m,ks,p):
    for k,v in zip(ks,p):W[m,ix[k]]+=v
def arco(m,pts):
    P=A(pts);L=np.linalg.norm(np.diff(P,axis=0),axis=1);C=np.r_[0,np.cumsum(L)];best=np.full(m.sum(),9.);s=np.zeros(m.sum())
    for i in range(len(L)):
        d,t=seg(co[m],P[i],P[i+1]);h=d<best;best[h]=d[h];s[h]=C[i]+t[h]*L[i]
    return s,C
def cadeia(m,ks,pts,w0,meia):   # ks: ossos em ordem; w0: osso fixo antes do primeiro; troca suave de meia largura em cada junta
    a,C=arco(m,pts);c=[st((a-(C[i]))/(2*meia)+.5) for i in range(len(ks))];r=[1-c[0]]+[c[i]*(1-c[i+1] if i+1<len(c) else 1) for i in range(len(c))]
    acc=np.ones(m.sum());rep(m,[w0],[1-c[0]]);acc=c[0]
    for i,k in enumerate(ks):
        nx=c[i+1] if i+1<len(ks) else np.zeros(m.sum());rep(m,[k],[acc*(1-nx)]);acc=acc*nx
rep(is_('espelho'),['Mirror'],[1.]);rep(is_('maoR'),['Hand.R'],[1.]);rep(is_('aba'),['Tail'],[1.])
for s,q in(('L',1),('R',-1)):
    m=is_('braco'+s);S_,E_,W_=HB['UpperArm.'+s],HB['Forearm.'+s],HB['Hand.'+s];a,_=arco(m,[S_,E_,W_]);l1=np.linalg.norm(E_-S_);k=st((a-l1+.034)/.068);f=st((x[m]*q-.088)/.060);f=np.where(z[m]<.47,1,f)
    rep(m,['Chest','Shoulder.'+s,'UpperArm.'+s,'Forearm.'+s],[(1-f)*.6,(1-f)*.4,f*(1-k),f*k]);rep(is_('bota'+s),['Foot.'+s],[1.]);rep(is_('anel'+s),['Ring.'+s],[1.])
    m=is_('perna'+s);h=z[m];kh=1-st((h-.262)/.075);kj=st((.215+.026-h)/.052);ka=st((.112-h)/.03);rep(m,['Hips','Thigh.'+s,'Shin.'+s,'Foot.'+s],[1-kh,kh*(1-kj),kh*kj*(1-ka),kh*kj*ka])
m=is_('tronco');h=z[m];a=st((h-.372)/.062);b_=st((h-.448)/.062);cx=abs(x[m]);s_=st((cx-.055)/.06)*st((h-.50)/.04)*.45;rep(m,['Hips','Spine','Chest'],[1-a,a*(1-b_),a*b_*(1-s_)])
for s,q in(('L',1),('R',-1)):rep(m,['Shoulder.'+s],[a*b_*s_*(x[m]*q>0)])
# mao esquerda: palma e 5 dedos de 2 ossos, por distancia ao eixo de cada dedo
m=np.where(is_('maoL'))[0];p=co[m];ds=np.stack([np.minimum(seg(p,HB[k+'1.L'],TB[k+'1.L'])[0],seg(p,HB[k+'2.L'],TB[k+'2.L']+(TB[k+'2.L']-HB[k+'2.L'])*.3)[0]) for k in DD],1);w_=np.argmin(ds,1)
for j,k in enumerate(DD):
    q=m[w_==j];p=co[q];d0=nz_=TB[k+'1.L']-HB[k+'1.L'];L1_=np.linalg.norm(d0);a=(p-HB[k+'1.L'])@(d0/L1_);d1=TB[k+'2.L']-HB[k+'2.L'];a2=(p-HB[k+'2.L'])@(d1/np.linalg.norm(d1));u=st((a+.008)/.022);v=st((a2+.010)/.020)*u
    W[q,ix['Hand.L']]+=1-u;W[q,ix[k+'1.L']]+=u-v;W[q,ix[k+'2.L']]+=v
# cabeca
for k in('bola','gola'):m=is_(k);kk=st((z[m]-.598)/.035);rep(m,['Chest','Head'],[1-kk,kk])
m=is_('chapeu');cadeia(m,['Hat1','Hat2','Hat3'],[HB['Hat1'],HB['Hat2'],HB['Hat3'],TB['Hat3']],'Head',.020)
m=is_('faixa');xm=x[m]
for s,q in(('L',1),('R',-1)):
    mm=is_('faixa')&(x*q>=(.04 if q>0 else 0));cadeia(mm,['Band.'+s,'BandT.'+s],[HB['Band.'+s]-(TB['Band.'+s]-HB['Band.'+s])*.0,TB['Band.'+s],TB['BandT.'+s]],'Head',.022)
    # perto do comeco da ponta o arco e zero: solta aos poucos
    a=(co[mm]-HB['Band.'+s])@((TB['Band.'+s]-HB['Band.'+s])/np.linalg.norm(TB['Band.'+s]-HB['Band.'+s]));u=st((a+.03)/.06);W[mm,ix['Head']]=0;W[mm]*=u[:,None]/np.maximum(W[mm].sum(1),1e-6)[:,None];W[mm,ix['Head']]=1-u
mm=is_('faixa')&(x<.04)&(x>=0);rep(mm,['Head'],[1.])
# capa: 5 cadeias em leque, presas no peito e nos ombros
m=np.where(is_('capa'))[0];t=np.clip(np.arctan2(x[m],y[m]-.02),CTH[0],CTH[-1]);f=np.interp(t,CTH,np.arange(5));i0=np.minimum(f.astype(int),3);fr=st(f-i0);h=z[m];top=st((h-.525)/.065)
j1=st((CZ[1]+.045-h)/.09);j2=st((CZ[2]+.045-h)/.09)
for i in range(5):
    w=np.where(i0==i,1-fr,0)+np.where(i0+1==i,fr,0);w=w*(1-top);W[m,ix[f'Cape{i}a']]+=w*(1-j1);W[m,ix[f'Cape{i}b']]+=w*j1*(1-j2);W[m,ix[f'Cape{i}c']]+=w*j1*j2
so=st((abs(x[m])-.07)/.08)*.6
W[m,ix['Chest']]+=top*(1-so)
for s,q in(('L',1),('R',-1)):W[m,ix['Shoulder.'+s]]+=top*so*(x[m]*q>0)
rig=np.zeros(n,bool)
for k in('Head','Mirror','Hand.R','Foot.L','Foot.R','Ring.L','Ring.R'):rig|=W[:,ix[k]]>.99
W/=W.sum(1)[:,None];it=np.full(n,3);it[is_('capa')]=6;it[is_('bracoL')|is_('bracoR')|is_('tronco')]=5;it[is_('maoL')]=2
W=quatro(suaviza(E,W,it,rig));dm=W.argmax(1);np.savez('cc/w.npz',W=W,BN=BN,K=K,L=L1);print({k:int((dm==i).sum()) for i,k in enumerate(BN)})
if 'ver' in sys.argv:PAL=np.random.default_rng(3).random((80,3))*.9+.08;pinta_lab('cc/ver.blend',W@(PAL[:len(BN)]**1.4));sys.exit()
monta(o,B,W,BN,'Copycat','cc/rig.blend')
