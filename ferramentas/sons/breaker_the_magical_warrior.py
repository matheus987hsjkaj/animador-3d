# Sons do Breaker the Magical Warrior (Idle e Defense_Idle ficam mudos): espada, armadura e passos de metal (gravacoes CC0); magia da pedra, laminas de energia, capa e escudo. uso: python breaker_the_magical_warrior.py PASTA_FONTES PASTA_SAIDA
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
def aco(c,q,n,t,g,rev=.4,**k):c.por(q-PICO.get(n,0)/t*30,som(n,tom=t,**k),g,rev)  # q = quadro do pico
def passo(c,q,g,i=1):c.por(q,som('step_metal_%d.ogg'%(1+i%4),tom=.9),.75*g,.3);c.por(q,som('stomp_01.ogg',tom=1.25),.45*g,.25);c.por(q+1,som('chainmail2.wav',tom=1.),.14*g,.2)
def placas(c,q,g,t=1.):c.por(q,som('armor-light.wav',tom=t),.55*g,.25);c.por(q+1,som('chainmail1.wav',tom=t),.40*g,.25)
def capa(c,q,g,t=1.1):c.por(q,som('dragonflap.wav',tom=t,lo=200),.5*g,.2)
def tombo(c,q,g):c.por(q,som('metal_slam_01.ogg',tom=.8),.70*g,.5);c.por(q,som('stomp_01.ogg',tom=.8),.95*g,.4);c.por(q,som('bang_06.ogg',tom=.7,hi=1200,fi=.002),.5*g,.4);placas(c,q+1,.8*g,.8)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def sino(f,d=1.4,b=2.4):  # pedra magica: sino de vidro
    t=np.arange(int(d*SR))/SR;return .22*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b*(1+.7*i)) for i,(r,a) in enumerate(((1,1),(2.01,.55),(2.98,.42),(4.23,.25),(5.41,.16))))*np.minimum(1,t/.002)
def lamina(c,q,g,t=1.):  # corte: espada no ar + lamina de energia que sai voando (9 quadros) e estoura
    aco(c,q-.5,'swing.wav',.75*t,.95*g,.3);aco(c,q,'sword.8.ogg',.95*t,.60*g,.5)
    c.por(q,tom(.34,1150*t,360*t,[(0,1),(.6,.7),(1,0)],(1,.6,.4,.25),.03),.62*g,.5);c.por(q,ruido(.34,700,6500,[(0,1),(.5,.6),(1,.2)],27),.42*g,.4)
    c.por(q+9,som('bang_03.ogg',tom=.95*t,hi=4500,fi=.002),.62*g,.5);c.por(q+9,sino(620*t,.9,3.4),.55*g,.7);c.por(q+9,ruido(.35,400,3800,[(0,1),(1,0)],19),.36*g,.5)
C={}
# Summon: sobe da carta (4-40), assenta (40, 47), capa abre e espada ergue (52-58) com brilho na pedra, volta (85)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.4,60,420,[(0,0),(.3,.8),(.85,1),(1,0)],9),.50,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.7),.22,.3)
for q,g,t in((12,.35,1.),(24,.45,1.05),(33,.5,1.)):placas(c,q,g,t)
capa(c,18,.5);passo(c,40,1.,1);passo(c,47,.6,2);capa(c,51,1.);c.por(50,som('sword-unsheathe.wav',tom=1.),.55,.5);aco(c,56,'swing.wav',.95,.55,.3);c.por(58,som('metal-ringing.wav',tom=1.15),.34,.8);c.por(58,sino(1175,1.3,2.6),.38,.8);capa(c,74,.5);placas(c,80,.35,1.05)
# Attack: ergue a espada (4-17), a pedra acende e lampeja (19-22), arma (24-34), cortes em 38, 48 e 60; estouros em 47, 57 e 69
c=C['Attack']=Clip(96)
placas(c,3,.4,1.05);c.por(7,som('sword-unsheathe3.wav',tom=1.05),.40,.5);c.por(9,tom(.95,150,620,[(0,0),(.7,.6),(.97,1),(1,0)],(1,.5,.35,.2),.012),.40,.4);c.por(9,ruido(.95,900,5200,[(0,0),(.7,.5),(1,0)],15),.22,.3);c.por(20,sino(988,1.2,2.6),.70,.7);c.por(20,sino(1480,1.,3.),.42,.7);capa(c,27,.6);passo(c,38,.6,1)
lamina(c,38,1.,1.);lamina(c,48,1.,1.12);capa(c,51,.5);passo(c,60,.9,2);lamina(c,60,1.18,.82);c.por(69,som('cannon_02.ogg',tom=1.,hi=5000,fi=.002),.80,.6);c.por(69,som('bang_06.ogg',tom=.8,hi=2600,fi=.002),.45,.5)
placas(c,80,.35,1.);passo(c,89,.45,3)
# Defense: dois passos (9 e 15), escudo dele na frente, escudo padrao
c=C['Defense']=Clip(30);placas(c,2,.5,1.05);capa(c,4,.4);passo(c,9,.55,2);passo(c,15,.6,1);c.por(13,som('metal_hit_03.ogg',tom=.95),.30,.4);escudo(c,13)
# Damage: pancada na armadura, escudo sacode, passo para tras (8) e volta (27)
c=C['Damage']=Clip(36);c.por(0,som('sword_clash.1.ogg',.13,tom=.95,fi=.002),.80,.5);c.por(0,som('metal_slam_01.ogg',.04,tom=1.1,fi=.002),.70,.3);c.por(0,som('bang_03.ogg',tom=1.05,hi=2200),.42,.2);capa(c,2,.6);c.por(3,som('metal_sheet_03.ogg',tom=1.05),.30,.4);passo(c,8,.7,1);placas(c,16,.4,1.);passo(c,27,.4,2)
# Destroy: golpe, cambaleia (10), joelho e espada no chao (28), tomba (46), escudo e espada batem (44-47), afunda (60-90)
c=C['Destroy']=Clip(92);c.por(0,som('sword_clash.1.ogg',.13,tom=.85,fi=.002),.80,.6);c.por(0,som('metal_slam_01.ogg',.04,tom=.95,fi=.002),.80,.4);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.5,.4);capa(c,2,.6)
passo(c,10,.7,1);passo(c,18,.4,3);passo(c,28,.9,2);placas(c,29,.6,.95);c.por(28,som('sword_clash.4.ogg',tom=.85),.36,.6);capa(c,38,.8,.9);tombo(c,45,1.);c.por(46,som('metal_falling_01.ogg',tom=1.1,fo=.5),.48,.5);c.por(47,som('metal_sheet_03.ogg',tom=.9),.45,.6);c.por(49,sino(330,1.3,2.4),.35,.7);capa(c,49,.4,.8)
c.por(60,ruido(1.05,55,380,[(0,0),(.25,1),(.75,.8),(1,0)],8),.55,.2);c.por(66,som('sfx100v2_stones_01.ogg',tom=.7),.24,.3)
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
