# Sons do Versago the Destroyer (Idle e Defense_Idle ficam mudos): asas, garras e voz de monstro (gravacoes CC0); sopro espectral, energia e escudo sintetizados. uso: python versago_the_destroyer.py PASTA_FONTES PASTA_SAIDA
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
PICO={'sword.1.ogg':.31,'sword.8.ogg':.23,'sword_clash.1.ogg':.17,'swing.wav':.06}
def asa(c,q,g,t=1.,a=.0,d=.55):c.por(q,som('dragonflap.wav',a,d,tom=t,lo=60,hi=5000,fo=.2),g,.3)
def voz(c,q,n,t,g,a=0,d=None,rev=.6):c.por(q,som(n,a,d,tom=t,lo=110,hi=5200,fo=.18),g,rev)
def garra(c,q,g,t=1.):  # corte: vento agudo e raspada de lamina
    c.por(q-1.5,som('swing.wav',tom=1.15*t),1.0*g,.3);c.por(q,som('sword.1.ogg',.24,tom=1.25*t,lo=700,fi=.002),.55*g,.5);c.por(q-1,ruido(.22,900,7000,[(0,0),(.45,1),(1,0)]),.75*g,.4)
def sopro(d,f0,f1,env):  # sussurro: ruido estreito que desliza, com duas vozes levemente fora
    n=int(d*SR);t=np.arange(n)/SR;out=np.zeros(n);w=int(.04*SR);jan=np.hanning(2*w)
    for i in range(0,n,w):
        f=f0*(f1/f0)**(i/n)
        b=sum(bp(rng.normal(size=2*w),f*k*.88,f*k*1.12,1) for k in(1,1.52,2.9))*jan;m=min(2*w,n-i);out[i:i+m]+=b[:m]
    out/=np.sqrt((out**2).mean())*4;return out*(.75+.25*np.sin(2*np.pi*5.5*t))*np.interp(t/d,*zip(*env))
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta com sussurro (0-40), assenta no ar (48), asas abrem de uma vez e ele grita (54-57), recolhe (78)
c=C['Summon']=Clip(92)
c.por(0,ruido(1.45,50,340,[(0,0),(.3,.7),(.85,1),(1,0)],7),.55,.2);c.por(3,sopro(1.5,320,760,[(0,0),(.4,.6),(.9,1),(1,0)]),.55,.7);asa(c,24,.30,.8);asa(c,47,.45,.85)
asa(c,53,1.0,1.05);c.por(53,ruido(.35,150,2600,[(0,0),(.45,1),(1,0)]),.50,.4);voz(c,55,'monster-snarls.ogg',.92,.95,0,1.1);voz(c,55,'monster_roar.wav',1.3,.45,0,1.0);c.por(56,tom(.8,190,150,[(0,0),(.1,1),(1,0)],(1,.7,.5,.4),.02),.22,.7);asa(c,77,.40,.9)
# Attack: encolhe (4), ergue as garras e junta energia (11-31), corte direito (32), corte esquerdo (35), o X voa (37-46), estoura (46)
c=C['Attack']=Clip(92)
asa(c,2,.35,.95);voz(c,8,'beast_growl_3.wav',1.1,.38,0,.6);asa(c,15,.70,1.);c.por(11,sopro(.75,420,1700,[(0,0),(.7,.7),(.96,1),(1,0)]),.55,.5);c.por(11,tom(.75,150,560,[(0,0),(.7,.6),(.97,1),(1,0)],(1,.5,.4,.3),.012),.34,.4)
voz(c,28,'monster-snarl-attack.ogg',1.1,.75,0,.7);garra(c,32,.95,1.);garra(c,35.6,1.15,.9)
c.por(37,ruido(.34,300,5200,[(0,1),(.4,.7),(1,.5)],23),.62,.4);c.por(37,tom(.34,900,340,[(0,1),(.8,.7),(1,0)],(1,.4,.5,.2),.01),.38,.5)
c.por(46,som('cannon_02.ogg',tom=1.05,hi=6000,fi=.002),.85,.6);c.por(46,som('bang_06.ogg',tom=.9,hi=3500,fi=.002),.60,.5);c.por(46,som('sword.8.ogg',tom=.8,lo=500,fi=.002),.55,.7);c.por(46,ruido(.9,250,4200,[(0,1),(.15,.6),(1,0)],16),.55,.6);c.por(47,sopro(1.0,1500,420,[(0,1),(.4,.5),(1,0)]),.35,.7)
asa(c,64,.40,.9)
# Defense: asas fecham na frente (6-14), escudo padrao
c=C['Defense']=Clip(30);asa(c,1,.45,1.05,0,.4);asa(c,8,.70,.9,0,.5);c.por(9,sopro(.35,700,420,[(0,0),(.3,1),(1,0)]),.30,.4);escudo(c,13)
# Damage: pancada seca no pano, grito curto, asas se debatem (3, 14)
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=.95,hi=2600,fi=.002),.80,.3);c.por(0,som('stomp_01.ogg',tom=1.15,fi=.002),.60,.3);c.por(0,ruido(.14,400,5000,[(0,1),(1,0)]),.55,.3);voz(c,1,'monster-snarl-5.ogg',1.12,.90,0,.8);asa(c,3,.55,1.1);asa(c,16,.38,.95)
# Destroy: golpe e grito (0-12), cambaleia (10-24), ultimo grito (28-40), desaba (45), afunda (61-92)
c=C['Destroy']=Clip(92);c.por(0,som('bang_03.ogg',tom=.85,hi=2600,fi=.002),.85,.4);c.por(0,som('stomp_01.ogg',tom=1.,fi=.002),.65,.3);c.por(0,ruido(.16,350,5000,[(0,1),(1,0)]),.55,.3);voz(c,1,'monster-snarl-5.ogg',1.,.85,0,.7);asa(c,4,.50,1.05);asa(c,16,.40,.85)
voz(c,27,'monster_roar.wav',1.18,1.0,0,.95);voz(c,28,'monsters-snarls-3.ogg',.9,.45,0,.9);asa(c,27,.65,1.);asa(c,38,.60,.8)
c.por(45,som('stomp_01.ogg',tom=.8),.95,.5);c.por(45,som('bang_06.ogg',tom=.75,hi=1300,fi=.002),.50,.4);asa(c,45,.70,.75);c.por(49,sopro(1.35,620,190,[(0,0),(.12,1),(.6,.6),(1,0)]),.60,.8)
c.por(60,ruido(1.05,45,330,[(0,0),(.25,1),(.75,.8),(1,0)],7),.60,.2)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.2,Summon=1.3,Attack=.9,Defense=1.,Damage=.8)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
