# fogo simulado (fluido 2D com empuxo, turbulencia e resfriamento) -> formatos de chama para as texturas. uso: python sim_fogo.py saida.npz
import sys,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter as gf
W,H=int(__import__('os').environ.get('LW','128')),int(__import__('os').environ.get('LH','320'));kx=np.fft.fftfreq(W)*2*np.pi;ky=np.fft.rfftfreq(H)*2*np.pi;K2=kx[None,:]**2+ky[:,None]**2;K2[0,0]=1
yy,xx=np.mgrid[0:H,0:W].astype(float)
def proj(u,v):
    U=np.fft.fft(np.fft.rfft(u,axis=0),axis=1);V=np.fft.fft(np.fft.rfft(v,axis=0),axis=1);d=(kx[None,:]*U+ky[:,None]*V)/K2
    f=lambda A:np.fft.irfft(np.fft.ifft(A,axis=1),n=H,axis=0).real
    U-=kx[None,:]*d;V-=ky[:,None]*d;return np.fft.irfft(np.fft.ifft(U,axis=1),n=H,axis=0),np.fft.irfft(np.fft.ifft(V,axis=1),n=H,axis=0)
def adv(q,u,v,dt):return map_coordinates(q,[yy-dt*v,xx-dt*u],order=1,mode='nearest')
def sim(seed,larg,frio,emp,quadros,de=170,salto=9,vor=.35,mult=1,fundo=1.1):   # fundo: ar que sobe em volta e deixa as pontas finas
    r=np.random.default_rng(seed);u=np.zeros((H,W));v=u.copy();T=u.copy();out=[];dt=1.
    for t in range(de+salto*quadros):
        n=gf(r.normal(size=W),5,mode='wrap')*9;x=np.arange(W)-W/2+6*np.sin(t*.05+seed)
        if mult==1:s=np.exp(-(abs(x)/larg)**4)
        elif mult==0:s=np.clip(.72+.55*gf(np.random.default_rng(seed+50+t//22).normal(size=W),9,mode='wrap')*6,0,1.1)
        else:s=sum(np.exp(-(abs(x-c)/larg)**4) for c in np.linspace(-1,1,mult)*32)
        S=np.clip(s*(.95+.35*n),0,1.15);T[6:14]=np.maximum(T[6:14],S[None]);v[4:14]=v[4:14]*.6+.9*s
        w=np.gradient(v,axis=1)-np.gradient(u,axis=0);g0,g1=np.gradient(abs(w));m=np.hypot(g0,g1)+1e-5;u+=dt*vor*(g0/m)*w;v-=dt*vor*(g1/m)*w
        v+=dt*emp*T;u+=dt*.10*gf(r.normal(size=(H,W)),(7,5))*7*(T>.05)
        u,v=proj(u,v);u*=.992;v*=.992;v[-40:]*=.93;u[:4]=0
        vb=v+fundo;u,v,T=adv(u,u,vb,dt),adv(v,u,vb,dt),adv(T,u,vb,dt);T=np.clip(T-dt*frio*(.35+T**2),0,1.2);T[-6:]=0
        if t>=de and (t-de)%salto==0:out.append(T[8:].copy())
    return np.array(out)
def laco(T,K=8):   # K quadros seguidos que fecham em volta: melhor emenda da simulacao longa, com os 3 ultimos fundidos no que vem antes do primeiro
    n=len(T);e=[(float(((gf(T[t+K],2)-gf(T[t],2))**2).mean()+((gf(T[t+K-1],2)-gf(T[t-1],2))**2).mean()),t) for t in range(K,n-K)];t=min(e)[1];o=[T[t+k].copy() for k in range(K)]
    for j,w in((K-3,.2),(K-2,.45),(K-1,.72)):a,b=T[t+j],T[t+j-K];o[j]=np.maximum(a*(1-w)+b*w,.55*np.maximum(a*(1-w),b*w)*1.6)
    return np.array(o)
JOBS={'fina':lambda:laco(sim(3,12,.017,.085,60,salto=6,vor=.22)),'media':lambda:laco(sim(5,20,.017,.08,60,salto=6,vor=.22)),'larga':lambda:laco(sim(8,12,.018,.08,60,salto=6,vor=.22,mult=3)),'linha':lambda:sim(4,1,.029,.09,4,salto=40,de=160,vor=.22,mult=0)}
if __name__=='__main__':
    import subprocess,os
    if len(sys.argv)>2:T=JOBS[sys.argv[2]]();np.save(sys.argv[1]+'.'+sys.argv[2]+'.npy',(T*200).astype('u1'));sys.exit()
    P=[subprocess.Popen([sys.executable,sys.argv[0],sys.argv[1],k],env={**os.environ,'OMP_NUM_THREADS':'1',**({'LW':'256','LH':'160'} if k=='linha' else {'LH':'288'})}) for k in JOBS]
    assert all(p.wait()==0 for p in P);R_={k:np.load(f'{sys.argv[1]}.{k}.npy') for k in JOBS};[os.remove(f'{sys.argv[1]}.{k}.npy') for k in JOBS];np.savez_compressed(sys.argv[1],**R_);print({k:v.shape for k,v in R_.items()})
