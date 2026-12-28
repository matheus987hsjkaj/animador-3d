# arredonda o corpo: cada direcao a partir do centro ganha uma escala propria (lisa), levando a casca para a forma de tomate.
# como a escala depende so da direcao, a malha nao se cruza e o relevo do rosto (olhos, nariz, labio, dobras) fica. python forma_tomate.py
import sys;sys.path.insert(0,'/root/w')
from riglib import *
from scipy.spatial import cKDTree
d=np.load('tomate/d.npz');p_=np.load('tomate/p.npz');co=d['co'].copy();E=d['E'];K=list(p_['K']);l=p_['l'];eh=lambda k:l==K.index(k)
C=A([0,.085,.375]);v=co-C;r=np.linalg.norm(v,axis=1);u=v/r[:,None];n=len(co)
casca=(eh('pele')|eh('folha'))
# direcoes de amostra (esfera de fibonacci)
m=6000;i=np.arange(m)+.5;ph=np.arccos(1-2*i/m);th=np.pi*(1+5**.5)*i;D=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
T=cKDTree(D);idx=np.where(casca)[0]
# raio de fora em cada direcao: media dos vertices que estao perto do maximo local
Tv=cKDTree(u[idx]);ro=np.full(m,np.nan)
for k,q in enumerate(Tv.query_ball_point(D,.055)):
    if len(q)>=3:rq=r[idx[q]];ro[k]=np.average(rq,weights=np.exp((rq-rq.max())/.015))
ok=~np.isnan(ro)
def liso(val,w,sg,tg=D):
    out=np.zeros(len(tg))
    for a in range(0,len(tg),1000):
        c=tg[a:a+1000]@D.T;k=np.exp((c-1)/(sg*sg))*w[None];out[a:a+1000]=(k*val[None]).sum(1)/k.sum(1)
    return out
f0=np.where(ok,ro,0);w=ok.astype(float)
# a cavidade da boca fica bem abaixo do labio: sai da conta
for _ in range(4):s=liso(f0,w,.30);w=ok*(f0>s-.055)
print('amostras usadas',int(w.sum()),'de',m)
fino=liso(f0,w,.075);medio=liso(f0,w,.24)
# forma alvo: elipsoide achatado, base e topo mais planos, covinha no cabo e gomos bem de leve
a_,h_=.475,.428
def alvo(D):
    x,y,z=D.T;s=np.hypot(x,y);e=2.10;rt=((s/a_)**e+(abs(z)/h_)**e)**(-1/e);az=np.arctan2(y,x)
    rt*=1+.011*np.cos(5*az+.6)*s**2
    cd=(D@nz(A([0,.02,1.])));rt-=.055*np.exp((cd-1)/.040);rt-=.012*np.exp((-z-1)/.06);return rt
nz=lambda q:q/np.linalg.norm(q)
# quanto do relevo antigo fica: tudo no rosto, quase nada nos lados e atras (eram as quinas de pimentao)
x,y,z=D.T;st=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
ros=nz(A([0,-1,.02]));g=np.degrees(np.arccos(np.clip(D@ros,-1,1)));k=.12+.80*(1-st((g-38)/26))
cima=np.degrees(np.arccos(np.clip(z,-1,1)));k=np.maximum(k,.40*(1-st((cima-14)/26)));k*=1-.80*st((cima-112)/22)   # queixo de baixo: redondo
res=np.log(fino/medio);res=np.clip(res,-.16,.16)
novo=alvo(D)*np.exp(res*k);esc=novo/fino;esc=np.exp(liso(np.log(esc),np.ones(m),.055))
print('escala min/max',esc.min().round(3),esc.max().round(3))
# aplica: dentro da casca multiplica; fora dela (lingua) desloca, para nao crescer
def campo(U,val):
    dd,ii=T.query(U,k=12);w=np.exp(-(dd/.035)**2)+1e-12;return (w*val[ii]).sum(1)/w.sum(1)
S=campo(u,esc);RO=campo(u,fino);fora=np.maximum(r-RO,0);rn=np.where(r<=RO,r*S,RO*S+(r-RO)*(1+(S-1)*np.exp(-fora/.10)))
nv=C+u*rn[:,None]
# cabo: anda inteiro com a base dele
cb=eh('cabo');base=co[cb&(co[:,2]<np.quantile(co[cb,2],.12))].mean(0);ub=(base-C)/np.linalg.norm(base-C);Sb=campo(ub[None],esc)[0];Rb=campo(ub[None],fino)[0];db=ub*Rb*(Sb-1);print('cabo desce/sobe',db.round(3))
tt=st((co[:,2]-.715)/.05)*(cb|eh('folha'));tt[cb]=np.maximum(tt[cb],st((co[cb,2]-.70)/.05));nv=nv*(1-tt[:,None])+(co+db)*tt[:,None]
F=d['F'];ar=lambda c:np.linalg.norm(np.cross(c[F[:,1]]-c[F[:,0]],c[F[:,2]]-c[F[:,0]]),axis=1)
def estica(c0,c1):  # maior e menor esticada da textura por triangulo
    def e(c):
        a=c[F[:,1]]-c[F[:,0]];b=c[F[:,2]]-c[F[:,0]];la=np.linalg.norm(a,axis=1);X=a/la[:,None];bx=(b*X).sum(1);by=np.linalg.norm(b-bx[:,None]*X,axis=1);M=np.zeros((len(F),2,2));M[:,0,0]=la;M[:,0,1]=bx;M[:,1,1]=by;return M
    A0,A1=e(c0),e(c1);good=(A0[:,0,0]*A0[:,1,1])>1e-8;J=A1[good]@np.linalg.inv(A0[good]);sv=np.linalg.svd(J,compute_uv=False);return sv[:,0],sv[:,1],good
s0,s1,good=estica(co,nv);w0=ar(co)[good];o_=np.argsort(s0);cw=np.cumsum(w0[o_])/w0.sum();an=s0/s1;oa=np.argsort(an);ca=np.cumsum(w0[oa])/w0.sum()
print('esticada (maior eixo) mediana/95%/99%',*[round(float(s0[o_][np.searchsorted(cw,q)]),2) for q in(.5,.95,.99)],'| anisotropia mediana/95%/99%',*[round(float(an[oa][np.searchsorted(ca,q)]),2) for q in(.5,.95,.99)])
corpo=eh('pele')
for nome,c in(('antes',co),('depois',nv)):
    q=c[corpo];e=q.max(0)-q.min(0);print(nome,'corpo L x P x A',e.round(3),'altura total',(c[:,2].max()-c[:,2].min()).round(3))
bpy.ops.wm.open_mainfile(filepath='tomate/a0.blend');o=bpy.data.objects['Mystic_Tomato'];nv[:,2]-=nv[:,2].min();o.data.vertices.foreach_set('co',nv.ravel());o.data.update();np.save('tomate/novo.npy',nv);bpy.ops.wm.save_as_mainfile(filepath='tomate/b0.blend')
