# Sons do Battle Ox / Touro Guerreiro (Idle e Defense_Idle ficam mudos): cascos, armadura, machado e voz de fera (gravacoes CC0); brasa e escudo sintetizados. uso: python battle_ox.py PASTA_FONTES PASTA_SAIDA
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
def casco(c,q,g,i=1):c.por(q,som('stomp_01.ogg',tom=.95),.85*g,.35);c.por(q,som('bang_03.ogg',tom=.75,hi=900,fi=.002),.35*g,.3);c.por(q,som('sfx100v2_stones_0%d.ogg'%(1+i%2),tom=.9),.18*g,.2);c.por(q+1,som('chainmail2.wav',tom=.9),.16*g,.2)
def placas(c,q,g,t=1.):c.por(q,som('armor-light.wav',tom=t),.55*g,.25);c.por(q+1,som('chainmail1.wav',tom=t),.40*g,.25)
def voz(c,q,n,t,g,a=0,d=None):c.por(q,som(n,a,d,tom=t,lo=90,hi=3600,fo=.15),g,.4)  # touro: gravacoes de fera, mais graves
def tombo(c,q,g):c.por(q,som('metal_slam_01.ogg',tom=.8),.70*g,.5);c.por(q,som('stomp_01.ogg',tom=.8),.95*g,.4);c.por(q,som('bang_06.ogg',tom=.7,hi=1200,fi=.002),.5*g,.4);placas(c,q+1,.8*g,.8)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def brasa(d,f0,f1,env):  # fogo/brasa: sopro que desliza de f0 a f1 com estalos
    n=int(d*SR);t=np.arange(n)/SR;out=np.zeros(n);w=int(.05*SR);jan=np.hanning(2*w)
    for i in range(0,n,w):
        f=f0*(f1/f0)**(i/n);b=bp(rng.normal(size=2*w),f*.45,min(f*1.8,16000))*jan;e=min(2*w,n-i);out[i:i+e]+=b[:e]
    out/=np.sqrt((out**2).mean())*4;out*=.75+.25*np.sin(2*np.pi*13*t+2*np.sin(2*np.pi*3.1*t))
    for _ in range(int(34*d)):
        p=int(rng.random()*n);m=int(SR*rng.uniform(.004,.016));out[p:p+m]+=(rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(.2,.7))[:n-p]
    return out*np.interp(t/d,*zip(*env))
C={}
# Summon: sobe da carta (4-40), cascos assentam (40, 47), ergue o machado e muge (54-60), volta a guarda (80)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.45,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.60,.2);c.por(5,som('sfx100v2_stones_01.ogg',tom=.6),.32,.3);c.por(20,som('sfx100v2_stones_02.ogg',tom=.65),.28,.3)
for q,g,t in((12,.40,.85),(24,.50,.95),(33,.55,.9)):placas(c,q,g,t)
casco(c,40,1.,1);casco(c,47,.7,2);voz(c,40,'beast_growl_2.wav',.85,.35);c.por(51,som('sword-unsheathe3.wav',tom=.75),.40,.6);aco(c,56,'swing.wav',.7,.45,.3);voz(c,55,'monster_roar.wav',1.05,1.05,.0,1.15);c.por(58,som('metal-ringing.wav',tom=.95),.20,.8);placas(c,79,.35,.95)
# Attack: bufa (2), ergue o machado e a lamina acende (13-34), passo a frente (34), golpe no chao (36), rachadura corre (36-46), estoura no alvo (46), casco volta (70)
c=C['Attack']=Clip(90)
voz(c,2,'beast_growl_3.wav',.95,.40,0,.5);placas(c,5,.5,.9);c.por(11,som('sword-unsheathe.wav',tom=.7),.32,.5);c.por(13,brasa(.72,350,1900,[(0,0),(.6,.5),(.96,1),(1,0)]),.42,.3);c.por(13,tom(.72,90,300,[(0,0),(.7,.6),(.97,1),(1,0)],(1,.6,.4,.2),.01),.26,.4)
voz(c,27,'monster-snarl-attack.ogg',.85,.80,0,.8);aco(c,34,'swing.wav',.5,1.0,.3);aco(c,34.5,'sword.8.ogg',.65,.60,.4);casco(c,34,.6,1)
c.por(36,som('metal_slam_01.ogg',tom=.7,fi=.002),.95,.5);c.por(36,som('bang_06.ogg',tom=.65,hi=2600,fi=.002),.95,.5);c.por(36,som('sword_clash.4.ogg',tom=.6,fi=.002),.45,.6);c.por(36,som('stomp_01.ogg',tom=.7,fi=.002),.8,.4)
c.por(36,ruido(.42,60,520,[(0,1),(.5,.8),(1,.6)],17),.70,.3);c.por(36,brasa(.40,2600,1100,[(0,.6),(.8,1),(1,0)]),.60,.3);c.por(37,som('sfx100v2_stones_01.ogg',tom=.75),.55,.3);c.por(41,som('sfx100v2_stones_02.ogg',tom=.8),.50,.3)
c.por(46,som('cannon_02.ogg',tom=.9,hi=5000,fi=.002),.80,.6);c.por(46,brasa(.9,1800,350,[(0,1),(.2,.8),(1,0)]),.62,.5);c.por(48,som('sfx100v2_stones_01.ogg',tom=.6),.40,.4)
placas(c,60,.40,.9);casco(c,70,.55,2);placas(c,78,.25)
# Defense: dois cascos (9 e 15), machado na frente, escudo padrao
c=C['Defense']=Clip(30);placas(c,2,.6,.9);casco(c,9,.55,2);casco(c,15,.6,1);c.por(12,som('metal_hit_03.ogg',tom=.75),.32,.4);escudo(c,13)
# Damage: pancada na armadura, urro curto, casco para tras (8) e volta (27)
c=C['Damage']=Clip(36);c.por(0,som('sword_clash.1.ogg',.13,tom=.8,fi=.002),.78,.5);c.por(0,som('metal_slam_01.ogg',.04,fi=.002),.72,.3);c.por(0,som('bang_03.ogg',tom=.95,hi=2000),.45,.2);voz(c,2,'monster-snarl-5.ogg',.90,.80,0,.8);casco(c,8,.7,1);placas(c,17,.4,.9);casco(c,27,.35,2)
# Destroy: golpe e urro (0-20), casco (10), joelho (28), tomba de frente (46), machado bate na carta (47), afunda (60-90)
c=C['Destroy']=Clip(92);c.por(0,som('sword_clash.1.ogg',.13,tom=.70,fi=.002),.80,.6);c.por(0,som('metal_slam_01.ogg',.04,tom=.8,fi=.002),.80,.4);c.por(0,som('bang_03.ogg',tom=.85),.55,.4);voz(c,2,'monster_roar.wav',.90,.95,0,.75)
casco(c,10,.7,1);casco(c,28,.95,2);placas(c,29,.6,.85);voz(c,33,'beast_growl_2.wav',.72,.50);tombo(c,46,1.2);c.por(47,som('metal_falling_01.ogg',tom=.95,fo=.5),.45,.5);c.por(47,som('sword_clash.4.ogg',tom=.6),.42,.6)
c.por(60,ruido(1.05,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.62,.2);c.por(64,som('sfx100v2_stones_01.ogg',tom=.6),.30,.3);c.por(75,som('sfx100v2_stones_02.ogg',tom=.6),.24,.3)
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
