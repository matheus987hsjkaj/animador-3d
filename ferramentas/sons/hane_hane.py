# Sons do Hane-Hane (Idle e Defense_Idle ficam mudos): penas, vento e laminas de luz sintetizados; voz, golpe de machado, metal e baque de gravacoes CC0. uso: python hane_hane.py PASTA_FONTES PASTA_SAIDA
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(7);cache={}
def bp(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def som(n,a=0,d=None,tom=1.,lo=None,hi=None,fi=.01,fo=.08):  # trecho, tom<1 = mais grave e lento
    if n not in cache:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{SRC}/{n}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float);assert len(x),n;cache[n]=x
    x=cache[n][int(a*SR):];x=x[:int(d*SR)] if d else x
    x=np.interp(np.arange(0,len(x)-1,tom),np.arange(len(x)),x);x=bp(x,lo,hi);x=x/(np.sqrt((x**2).mean())*4+1e-9)
    return borda(x,fi,fo)
def borda(x,fi,fo):
    x=x.copy();a,b=min(int(fi*SR),len(x)),min(int(fo*SR),len(x))
    if a:x[:a]*=np.sin(np.linspace(0,np.pi/2,a))**2
    if b:x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))**2
    return x
def ruido(d,lo,hi,env=None,tr=0):  # energia/vento: ruido filtrado, tr = tremor em Hz
    n=int(d*SR);x=bp(rng.normal(size=n),lo,hi);x/=np.sqrt((x**2).mean())*4;t=np.arange(n)/SR
    if tr:x*=.7+.3*np.sin(2*np.pi*tr*t)
    return x*np.interp(t/d,*zip(*env)) if env else x
def tom(d,f0,f1,env,harm=(1,.5,.3,.2),vib=0):  # zumbido que desliza de f0 a f1
    n=int(d*SR);t=np.arange(n)/SR;f=f0*(f1/f0)**(t/d)*(1+vib*np.sin(2*np.pi*7*t));ph=2*np.pi*np.cumsum(f)/SR
    return .25*sum(a*np.sin(ph*(i+1)*(1+.003*i)) for i,a in enumerate(harm))*np.interp(t/d,*zip(*env))
class Clip:
    def __init__(s,q):s.n=int(round(q/30*SR));s.x=np.zeros(s.n);s.r=np.zeros(s.n)
    def por(s,q,x,g=1.,rev=.0):  # q = quadro (30 fps)
        i=int(q/30*SR);x=x[:max(0,s.n-i)]*g;s.x[i:i+len(x)]+=x;s.r[i:i+len(x)]+=x*rev
n=int(1.3*SR);IR=bp(rng.normal(size=n)*np.exp(-np.arange(n)/SR*4.5),150,4500);IR/=np.sqrt((IR**2).sum())
SN,SA,S3,S5='monster-snarls.ogg','monster-snarl-attack.ogg','monsters-snarls-3.ogg','monster-snarl-5.ogg'
def penas(c,q,d,g=1.,taxa=17,f=(900,7000)):   # farfalhar: ruido em batidas curtas e irregulares
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros(n);p=0
    while p<n:
        L=min(int(rng.uniform(.018,.045)*SR),n-p)
        if L<200:break
        x=bp(rng.normal(size=L),f[0]*rng.uniform(.8,1.3),f[1]);x/=np.sqrt((x**2).mean())*4+1e-9;o[p:p+L]+=x*np.hanning(L)*rng.uniform(.4,1.);p+=max(1,int(SR/taxa*rng.uniform(.6,1.3)))
    c.por(q,borda(o,.02,min(.2,d*.4)),g,.25)
def vento(c,q,d,g,lo=250,hi=2600,env=((0,0),(.3,1),(1,0)),gira=0):c.por(q,ruido(d,lo,hi,list(env),gira),g,.35)
def gume(c,q,g=1.,f=2100):   # brilho do aco
    n=int(.7*SR);t=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*k*t) for k,a in((1,.5),(1.51,.35),(2.37,.25),(3.1,.15)))*np.exp(-t*6.5)*np.minimum(1,t/.003);c.por(q,x*.35,g,.6)
def lamina(c,q,g=1.,f0=1500,f1=420,d=.34):c.por(q,tom(d,f0,f1,[(0,1),(.5,.7),(1,0)],(1,.5,.4,.25),.02),.55*g,.4);c.por(q,ruido(d,1500,8000,[(0,1),(.4,.6),(1,0)]),.45*g,.3)
def voz(c,q,n,a,d,t,g,lo=None,hi=None):c.por(q,som(n,a,d*t,t,lo=lo,hi=hi,fi=.02,fo=min(.25,d*.4)),g,.35)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
SW,MR,MF,MH='swing.wav','metal-ringing.wav','metal_falling_01.ogg','metal_hit_03.ogg'
# Summon: sobe girando (2-40), assenta (46), roda o machado (47-60), crava a pose (60) e ri (62-82)
c=C['Summon']=Clip(92)
vento(c,1,1.35,.55,90,620,((0,0),(.3,.8),(.85,1),(1,0)),6);penas(c,6,1.1,.40,14);voz(c,14,S5,.3,.8,1.15,.30,hi=2800);c.por(41,som('stomp_01.ogg',tom=1.25),.45,.2)
for q,t,g in((47,1.0,.8),(51.5,1.15,.9),(56,1.3,1.)):c.por(q,som(SW,tom=t),g,.3)
gume(c,59,1.0);c.por(60,som(MH,tom=1.2,d=.35),.45,.4);penas(c,59,.35,.75,30);voz(c,60,SA,0,.40,1.55,.85)
for i,q in enumerate((65,69.5,74,78.5)):voz(c,q,SN,(0,4.8,9.6,.05)[i],.16,1.80-.07*i,.90-.10*i,lo=260)
# Attack: ergue o machado e as penas entram na lamina (8-35), corte e disparo (36), as laminas voam (36-44), batem (44) e viram redemoinho (45-72), volta (74-84)
c=C['Attack']=Clip(90)
c.por(6,som(SW,tom=.70),.45,.2);penas(c,10,.85,.75,22);c.por(9,tom(.88,170,760,[(0,0),(.6,.5),(.97,1),(1,0)],(1,.5,.4,.25),.02),.42,.4);c.por(18,som(MR,tom=1.1,d=.6),.30,.4);voz(c,20,S5,.3,.50,1.1,.45,hi=3200)
c.por(31.5,som(SW,tom=.95),1.0,.3);voz(c,32.5,SA,0,.40,1.45,.95);c.por(36,som('bang_03.ogg',tom=1.15,fi=.002),.75,.35);gume(c,36,.9,1800)
lamina(c,36,1.15);lamina(c,37.5,.8,1750,520);lamina(c,39,.7,1350,380)
c.por(44,som('cannon_02.ogg',tom=1.15,hi=6500,fi=.002),.95,.5);c.por(44,som('sword_clash.1.ogg',tom=1.1,d=.5),.55,.5);c.por(47,som('sword_clash.4.ogg',tom=1.2,d=.4),.45,.5);c.por(44,tom(.40,260,60,[(0,1),(1,0)],(1,.5,.3)),.75,.4)
vento(c,45,1.0,.95,300,2800,((0,0),(.15,1),(.6,.7),(1,0)),7);c.por(45,tom(.9,300,760,[(0,0),(.2,.6),(1,0)],(1,.3,.2),.05),.28,.5);penas(c,46,.95,.75,24)
c.por(72,som(SW,tom=.80),.35,.2)
# Defense: recua, fecha a gola atras do machado, escudo padrao
c=C['Defense']=Clip(30);c.por(4,som(SW,tom=1.1),.45,.2);penas(c,8,.30,.70,28);c.por(14,som(MH,tom=1.35,d=.25),.35,.3);voz(c,12,SN,4.8,.30,1.35,.35,hi=2800);escudo(c,13)
# Damage: pancada, grito fino, penas soltas, o machado chacoalha
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.05,fi=.002),.90,.3);voz(c,1.2,SA,0,.40,1.70,.95);penas(c,1,.55,.75,30);c.por(1,som(MH,tom=1.1,d=.35),.45,.3);c.por(12,som(SW,tom=1.2),.35,.2)
# Destroy: golpe, gira tonto (10-34), geme caindo, bate de costas (45), o machado tomba (45-50), afunda (57-96)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.95,.4);voz(c,1.5,SA,0,.45,1.50,.95);penas(c,1,.60,.70,30);c.por(1,som(MH,tom=1.0,d=.4),.45,.3)
for q,t in((12,.95),(21,.85)):c.por(q,som(SW,tom=t),.40,.2)
c.por(11,tom(.95,620,260,[(0,0),(.1,.6),(.8,.6),(1,0)],(1,.3,.15),.06),.30,.4);voz(c,32,'beast_growl_2.wav',0,.55,1.35,.80);vento(c,34,.40,.45,200,1600,((0,0),(.9,1),(1,0)))
c.por(45,som('stomp_01.ogg',tom=.95),1.1,.3);c.por(45,tom(.22,150,60,[(0,1),(1,0)],(1,.4)),.9,.2);penas(c,45,.45,.85,30,(500,5000));c.por(45.5,som(MF,tom=1.0,d=.9),.75,.4)
vento(c,57,1.2,.55,60,480,((0,0),(.25,1),(.75,.8),(1,0)),7);c.por(56,tom(.95,300,90,[(0,0),(.1,.7),(1,0)],(1,.6,.4),.03),.35,.3);penas(c,60,.9,.35,10)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.4,Summon=1.4,Attack=1.,Defense=1.,Damage=.9)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
