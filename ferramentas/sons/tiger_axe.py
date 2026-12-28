# Sons do Tiger Axe (Idle e Defense_Idle ficam mudos): patas, armadura, machado e rugido de fera (gravacoes CC0); energia das garras e escudo sintetizados. uso: python tiger_axe.py PASTA_FONTES PASTA_SAIDA
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(11);cache={}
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
def voz(c,q,n,t,g,a=0,d=None):c.por(q,som(n,a,d,tom=t,lo=130,hi=5200,fo=.15),g,.4)  # tigre: gravacoes de fera, mais agudas que as do touro
def pata(c,q,g,i=1):c.por(q,som('stomp_01.ogg',tom=1.25),.60*g,.25);c.por(q,som('sfx100v2_stones_0%d.ogg'%(1+i%2),tom=1.15),.20*g,.2);c.por(q+1,som('chainmail2.wav',tom=1.1),.14*g,.2)
def vento(d,a,b,env):return ruido(d,a,b,env)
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
# Summon: sobe da carta (4-40), patas assentam (40, 47), ergue o machado e ruge (52-70), volta a guarda (82)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.45,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.60,.2);c.por(5,som('sfx100v2_stones_01.ogg',tom=.7),.30,.3);c.por(20,som('sfx100v2_stones_02.ogg',tom=.75),.26,.3)
for q,g,t in((12,.35,1.),(24,.45,1.1),(33,.45,1.05)):placas(c,q,g,t)
voz(c,28,'beast_growl_3.wav',1.15,.35,0,.6);pata(c,40,1.,1);pata(c,47,.7,2);c.por(49,som('sword-unsheathe3.wav',tom=.95),.40,.6);aco(c,54,'swing.wav',.85,.55,.3);voz(c,54,'monster_roar.wav',1.32,1.10,.0,1.25);c.por(57,som('metal-ringing.wav',tom=1.1),.20,.8);placas(c,80,.35,1.05)
# Attack: rosna agachado e o fio acende (11-33), arrancada (27), rugido no salto (28), machado corta o ar (32), pousa e solta as garras (34), elas rasgam o ar (35-43) e estouram no alvo (43), pula de volta (52-62)
c=C['Attack']=Clip(84)
voz(c,4,'beast_growl_2.wav',1.12,.50,0,.7);placas(c,4,.45,1.05);c.por(9,som('sword-unsheathe.wav',tom=.9),.32,.5);c.por(11,brasa(.72,500,2600,[(0,0),(.6,.5),(.96,1),(1,0)]),.36,.3);c.por(11,tom(.72,140,460,[(0,0),(.7,.6),(.97,1),(1,0)],(1,.6,.4,.2),.01),.22,.4)
pata(c,27,.9,1);c.por(27,vento(.25,250,2400,[(0,0),(.5,1),(1,0)]),.40,.3);voz(c,27,'monster-snarl-attack.ogg',1.12,.90,0,.75)
aco(c,32,'swing.wav',.75,1.0,.3);aco(c,33,'sword.8.ogg',.85,.65,.4);aco(c,34,'sword.1.ogg',.8,.70,.5);pata(c,34,1.2,2);c.por(34,som('bang_06.ogg',tom=.9,hi=3000,fi=.002),.55,.4)
for i,q in enumerate((34,35,35.6)):c.por(q,brasa(.34,3400-500*i,1300,[(0,.8),(.7,1),(1,0)]),.48,.35);c.por(q,vento(.30,1500+500*i,8000,[(0,.2),(.25,1),(1,0)]),.30,.4)
for i,q in enumerate((43,44,45)):c.por(q,som('sword_clash.4.ogg',tom=.85+.12*i,fi=.002),.42,.6)
c.por(43,som('cannon_02.ogg',tom=1.1,hi=6000,fi=.002),.80,.6);c.por(43,brasa(.7,2400,450,[(0,1),(.2,.8),(1,0)]),.55,.5);c.por(45,som('sfx100v2_stones_01.ogg',tom=.75),.30,.4)
pata(c,50,.5,1);c.por(51,vento(.30,200,1500,[(0,0),(.5,1),(1,0)]),.22,.2);pata(c,61,.8,2);placas(c,61,.45,1.05);voz(c,64,'beast_growl_3.wav',1.2,.20,0,.45)
# Defense: dois passos (10 e 16), machado atravessado nas duas maos, escudo padrao
c=C['Defense']=Clip(30);placas(c,2,.5,1.05);pata(c,10,.6,2);pata(c,16,.65,1);c.por(12,som('metal_hit_03.ogg',tom=.95),.32,.4);escudo(c,13)
# Damage: pancada na armadura, rosnado curto, passo para tras (8) e volta (26)
c=C['Damage']=Clip(35);c.por(0,som('sword_clash.1.ogg',.13,tom=.9,fi=.002),.75,.5);c.por(0,som('metal_slam_01.ogg',.04,tom=1.1,fi=.002),.65,.3);c.por(0,som('bang_03.ogg',tom=1.05,hi=2400),.45,.2);voz(c,1,'monster-snarl-5.ogg',1.18,.90,0,.7);pata(c,8,.8,1);placas(c,15,.35,1.05);pata(c,26,.45,2)
# Destroy: golpe e urro (0-20), passo (10), ajoelha com o machado cravado (28), tomba de frente (46), afunda (60-90)
c=C['Destroy']=Clip(92);c.por(0,som('sword_clash.1.ogg',.13,tom=.85,fi=.002),.80,.6);c.por(0,som('metal_slam_01.ogg',.04,tom=.95,fi=.002),.75,.4);c.por(0,som('bang_03.ogg',tom=.95),.50,.4);voz(c,2,'monster_roar.wav',1.22,.95,0,.75)
pata(c,10,.8,1);c.por(24,som('metal_hit_03.ogg',tom=.8),.38,.5);pata(c,28,1.1,2);placas(c,28,.5,.95);voz(c,32,'beast_growl_2.wav',.95,.50);tombo(c,46,1.);c.por(45,som('metal_falling_01.ogg',tom=1.05,fo=.5),.45,.5);c.por(45,som('sword_clash.4.ogg',tom=.75),.40,.6)
c.por(60,ruido(1.05,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.62,.2);c.por(64,som('sfx100v2_stones_01.ogg',tom=.65),.30,.3);c.por(75,som('sfx100v2_stones_02.ogg',tom=.65),.24,.3)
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
