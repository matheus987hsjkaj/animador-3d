# Sons do Jack's Knight (Idle e Defense_Idle ficam mudos): espada, armadura e passos de metal e trovao (gravacoes CC0); eletricidade e escudo sintetizados. uso: python jacks_knight.py PASTA_FONTES PASTA_SAIDA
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
def sino(f,d=1.4,b=2.4):  # brilho do metal: sino
    t=np.arange(int(d*SR))/SR;return .22*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b*(1+.7*i)) for i,(r,a) in enumerate(((1,1),(2.01,.55),(2.98,.42),(4.23,.25),(5.41,.16))))*np.minimum(1,t/.002)
def eletrico(d,env,dens=60,lo=1400,hi=9000):  # crepitar: estalos curtos ao acaso sobre um zumbido de 120 Hz
    n=int(d*SR);x=np.zeros(n);k=int(dens*d);pos=(np.sort(rng.random(k))*n).astype(int)
    for p in pos:
        m=int(SR*rng.uniform(.002,.018));b=rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(.3,1.)**2;x[p:p+m]+=b[:max(0,n-p)]
    x=bp(x,lo,hi);x/=np.sqrt((x**2).mean())*4+1e-9;t=np.arange(n)/SR;z=np.sign(np.sin(2*np.pi*118*t))*.5+np.sin(2*np.pi*237*t)*.4;z=bp(z,200,3500)*(.6+.4*rng.random(n//600+1).repeat(600)[:n]);z/=np.sqrt((z**2).mean())*6
    return (x+z)*np.interp(t/d,*zip(*env))
def cai(c,q,g,t=1.):  # raio que cai: estalo seco, trovao e crepitar
    c.por(q,som('bang_06.ogg',tom=1.1*t,fi=.002),.55*g,.4);c.por(q,som('sfx100v2_thunder_01.ogg',.55,1.0,1.25*t,fi=.002,fo=.5),.70*g,.4);c.por(q,eletrico(.28,[(0,1),(.5,.7),(1,0)],130,1500,11000),.75*g,.4);c.por(q,tom(.22,2100*t,260*t,[(0,1),(.4,.4),(1,0)],(1,.6,.45,.3)),.30*g,.5)
C={}
# Summon: sobe da carta (4-40), assenta (40, 46), saudacao com a espada (52) e corte para o lado (58), volta (85)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.4,60,420,[(0,0),(.3,.8),(.85,1),(1,0)],9),.50,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.7),.22,.3)
for q,g,t in((12,.35,1.),(24,.45,1.05),(33,.5,1.)):placas(c,q,g,t)
passo(c,40,1.,1);passo(c,46,.55,2);c.por(47,som('sword-unsheathe.wav',tom=1.05),.55,.5);placas(c,51,.4,1.05);c.por(52,som('metal-ringing.wav',tom=1.2),.26,.8);aco(c,58,'swing.wav',.85,.95,.35);aco(c,58.5,'sword.8.ogg',1.,.50,.6);c.por(59,sino(1320,1.2,2.8),.26,.8);placas(c,60,.45,1.);placas(c,79,.35,1.05)
# Attack: abaixa e ergue a espada (4-15), raios caem nela (16, 21, 26), arma (30), corta (36), o raio corre (37-41) e cai no alvo (41, 45, 48), pe volta (75)
c=C['Attack']=Clip(88)
placas(c,3,.4,1.05);c.por(7,som('sword-unsheathe3.wav',tom=1.05),.45,.5);aco(c,11,'swing.wav',.95,.40,.3)
for q,g,t in((16,.62,1.15),(21,.72,1.05),(26,.85,.95)):cai(c,q,g,t)
c.por(16,eletrico(.70,[(0,.2),(.6,.7),(1,.9)],70),.55,.3);c.por(17,tom(.62,170,900,[(0,0),(.6,.5),(.96,1),(1,0)],(1,.5,.35,.2),.015),.30,.4);placas(c,30,.35,1.)
passo(c,36,.9,2);aco(c,35.5,'swing.wav',.70,1.05,.3);aco(c,36,'sword.1.ogg',.85,.70,.5);c.por(36,eletrico(.24,[(0,.8),(1,1)],150,1200,11000),.95,.3);c.por(36,tom(.20,500,1900,[(0,.4),(1,1)],(1,.6,.45,.3)),.30,.4)
cai(c,41,1.45,.82);c.por(41,som('cannon_02.ogg',tom=.95,hi=5000,fi=.002),.90,.6);cai(c,45,.70,1.05);cai(c,48,.75,.95);c.por(42,eletrico(.85,[(0,1),(.5,.5),(1,0)],60),.45,.5);c.por(43,som('sfx100v2_stones_01.ogg',tom=.85),.30,.4)
placas(c,65,.35,1.);passo(c,75,.5,3)
# Defense: dois passos (9 e 15), escudo dele na frente, escudo padrao
c=C['Defense']=Clip(30);placas(c,2,.5,1.05);passo(c,9,.55,2);passo(c,15,.6,1);c.por(13,som('metal_hit_03.ogg',tom=.95),.30,.4);escudo(c,13)
# Damage: pancada na armadura, passo para tras (8) e volta (27)
c=C['Damage']=Clip(36);c.por(0,som('sword_clash.1.ogg',.13,tom=1.,fi=.002),.80,.5);c.por(0,som('metal_slam_01.ogg',.04,tom=1.15,fi=.002),.70,.3);c.por(0,som('bang_03.ogg',tom=1.05,hi=2200),.42,.2);c.por(3,som('metal_sheet_03.ogg',tom=1.1),.30,.4);passo(c,8,.7,1);placas(c,16,.4,1.);passo(c,27,.4,2)
# Destroy: golpe, cambaleia (10, 18), ajoelha apoiado na espada (28), tomba (46), escudo e espada batem (47-49), afunda (60-90)
c=C['Destroy']=Clip(92);c.por(0,som('sword_clash.1.ogg',.13,tom=.9,fi=.002),.80,.6);c.por(0,som('metal_slam_01.ogg',.04,tom=1.,fi=.002),.80,.4);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.5,.4)
passo(c,10,.7,1);passo(c,18,.4,3);passo(c,28,.9,2);placas(c,29,.6,.95);c.por(28,som('sword_clash.4.ogg',tom=.9),.36,.6);placas(c,38,.45,.95);tombo(c,46,1.);c.por(47,som('metal_falling_01.ogg',tom=1.1,fo=.5),.48,.5);c.por(48,som('metal_sheet_03.ogg',tom=.9),.45,.6);c.por(49,som('metal-ringing.wav',tom=.85),.22,.7)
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
