# Sons do Red-Eyes (Idle e Defense_Idle ficam mudos): rugidos, asas e estouros (gravacoes CC0) e fogo sintetizado. uso: python red_eyes.py PASTA_FONTES PASTA_SAIDA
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
def rugido(c,q,d,g,forca=1.):  # uma so cabeca: um grito principal, mais agudo que o do Ultimate, com corpo grave
    c.por(q,som('monster_roar.wav',.1,d*1.25,1.22,fo=d*.45),.85*g,.55);c.por(q,som(SN,0,d*.86,.80,fo=.4),.80*g*forca,.6);c.por(q+1,som(SA,0,d*.6,.92,lo=500,fo=.4),.35*g*forca,.6)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d,t,hi=2600,fi=.12,fo=.3),g,.35)
def asa(c,q,g,d=.55):c.por(q,ruido(d,90,900,[(0,0),(.35,1),(.55,.5),(1,0)]),.9*g,.3);c.por(q,som('dragonflap.wav',0,.9,1.2),.5*g)
def baque(c,q,g):c.por(q,som('stomp_01.ogg',tom=.75),.9*g,.4);c.por(q,som('bang_03.ogg',tom=.7,hi=900),.55*g,.4);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.7),.22*g,.3)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def rugido2(c,q,d,g,t=1.):  # mais grave e aspero que o do Blue-Eyes
    c.por(q,som('monster_roar.wav',.1,d*1.1,1.02*t,fo=d*.45),1.0*g,.55);c.por(q,som(SN,0,d*.9,.70*t,fo=.4),.80*g,.6);c.por(q+1,som(SA,0,d*.7,.82*t,lo=350,fo=.4),.45*g,.6)
def fogo(d,env,g=1.,lo=120,hi=2600,seed=1):  # chama: sopro grave que ondula + estalos
    r=np.random.default_rng(seed);n=int(d*SR);x=ruido(d,lo,hi,env,11);w=np.interp(np.arange(n),np.linspace(0,n,int(d*22)+2),r.uniform(.45,1,int(d*22)+2));e=np.zeros(n)
    for i in r.integers(0,n,int(d*38)):k=min(n-i,int(SR*.012));e[i:i+k]+=r.normal(size=k)*np.exp(-np.arange(k)/SR*420)*r.uniform(.2,1)
    return (x*w+.40*bp(e,900,7500)*np.interp(np.arange(n)/n,*zip(*env)))*g
def grave(d,f0,f1,env,g=1.):return tom(d,f0,f1,env,(1,.6,.35,.15),.006)*g
C={}
# Summon: sobe da carta com brasas (0-72), assenta (77), abre as asas e ruge (92-120)
c=C['Summon']=Clip(154)
c.por(0,ruido(2.7,40,260,[(0,0),(.3,.7),(.85,1),(1,0)],9),.70);c.por(4,fogo(2.9,[(0,0),(.35,.35),(.85,.9),(1,0)],seed=2),.55,.4);c.por(6,som('sfx100v2_stones_01.ogg',tom=.55),.24,.3);rosnado(c,44,S5,.3,1.1,.66,.48);baque(c,76,.8);rosnado(c,80,'beast_growl_3.wav',.3,.4,.78,.28)
asa(c,88,1.2,.6);c.por(92,som('bang_03.ogg',tom=.60),.50,.6);c.por(92,fogo(1.1,[(0,0),(.1,1),(.5,.45),(1,0)],seed=3),.55,.5);rugido2(c,93,1.45,1.15,.96);asa(c,105,.8,.5);asa(c,116,.6,.5);rosnado(c,136,'beast_growl_2.wav',0,.5,.82,.18)
# Attack: rosna (2), uma batida forte (15-23), sobe girando encolhido no vento (22-57), abre as asas e cospe no mesmo golpe (64), a bola explode (73), bate as asas e pousa (106)
c=C['Attack']=Clip(130)
rosnado(c,2,SN,4.8,.55,.60,.50);asa(c,15,1.1,.75);c.por(17,som('sfx100v2_stones_01.ogg',tom=.6),.24,.3);c.por(26,fogo(1.30,[(0,0),(.5,.40),(.95,1),(1,0)],seed=4),.62,.3);c.por(26,grave(1.27,70,240,[(0,0),(.6,.5),(.96,1),(1,0)]),.42,.3)
c.por(21,ruido(1.25,160,1500,[(0,0),(.18,1),(.45,.7),(.6,1),(.85,.6),(1,0)]),1.05,.35);c.por(22,ruido(.55,500,3400,[(0,0),(.45,1),(1,0)]),.60,.4);c.por(38,ruido(.60,450,3000,[(0,0),(.45,1),(1,0)]),.60,.4)
asa(c,60,.9,.95);c.por(60,ruido(.30,250,3500,[(0,0),(.45,1),(1,0)]),.80,.35)
c.por(63,som(SA,0,.75,.84,lo=250,fo=.4),.95,.5);c.por(64,som('cannon_02.ogg',tom=.82,fi=.002),.95,.4);c.por(64,ruido(.42,300,5000,[(0,1),(.5,.6),(1,0)]),.55,.3)
c.por(73,som('bang_03.ogg',tom=.62,fi=.002),1.2,.6);c.por(73,som('sfx100v2_thunder_01.ogg',.55,1.0,.8,fo=.6),.40,.4);c.por(73,fogo(1.35,[(0,1),(.25,.75),(.7,.4),(1,0)],lo=90,hi=3600,seed=5),.95,.4);c.por(74,som('sfx100v2_stones_01.ogg',tom=.7),.28,.3);asa(c,74,.7,.4);asa(c,92,.7,.5);baque(c,106,.70)
# Defense: rosnado curto, asas trazidas para a frente, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,3,SN,0,.42,.68,.45);asa(c,6,1.0,.42);escudo(c,11)
# Damage: pancada, urro de dor e asas
c=C['Damage']=Clip(33);c.por(0,som('bang_03.ogg',tom=.85,fi=.002),.95,.3);c.por(1.5,som(SA,0,.85,.80,fo=.3),.95,.5);asa(c,2,.45,.4);rosnado(c,20,'beast_growl_3.wav',.3,.36,.80,.20)
# Destroy: golpe, cambaleia (22), ultimo rugido (34), ajoelha (54) e afunda entre chamas (70-120)
c=C['Destroy']=Clip(120);c.por(0,som('bang_03.ogg',tom=.74,fi=.002),1.,.5);rugido2(c,2,.65,.80,1.);baque(c,21,.45);c.por(33,som(SA,10.3,.8,.66,fo=.4),.75,.6);c.por(33,som('monster_roar.wav',.1,.9,.92,fo=.35),.48,.5)
baque(c,53,1.10);asa(c,52,.6,.4);c.por(58,som('beast_growl_2.wav',0,1.4,.68,fo=1.),.50,.6);c.por(70,ruido(1.55,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],8),.60,.2);c.por(70,fogo(1.6,[(0,0),(.2,.9),(.7,.6),(1,0)],seed=6),.70,.4);c.por(76,som('sfx100v2_stones_01.ogg',tom=.55),.26,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=2.3,Summon=2.2,Attack=1.6,Defense=1.,Damage=1.)
ALVO=dict(Summon=.95,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
