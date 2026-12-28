# Mago do Caos: magia, relampago e cajado. Copiado de blue_eyes.py, sem rugidos.
# Sons dos 5 clipes de acao (Idle e Defense_Idle ficam mudos): camadas de gravacoes CC0 + energia sintetizada. uso: python blue_eyes.py PASTA_FONTES PASTA_SAIDA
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
def estalos(d,taxa,env,lo=1400,hi=9000,seed=1):  # relampago pequeno: estalos soltos com cauda curta e chiado
    r=np.random.default_rng(seed);n=int(d*SR);x=np.zeros(n)
    for p in np.cumsum(r.exponential(1/taxa,int(d*taxa*2)+4)):
        i=int(p*SR)
        if i>=n:break
        m=min(n-i,int(r.uniform(.006,.05)*SR));x[i:i+m]+=r.normal(size=m)*np.exp(-np.arange(m)/m*5)*r.uniform(.3,1.)
    x=bp(x,lo,hi);return x/(np.sqrt((x**2).mean())*6+1e-9)*np.interp(np.arange(n)/n,*zip(*env))
def trovao(c,q,g,t=1.,d=1.4):c.por(q,som('sfx100v2_thunder_01.ogg',.55,d,t),g,.5)
def giro(c,q,g,t=1.):c.por(q,som('swing.wav',tom=t),g,.25)
def crava(c,q,g):  # base do cajado no chao
    c.por(q,som('metal_slam_01.ogg',tom=.9),.6*g,.45);c.por(q,som('metal-ringing.wav',0,1.2,.8,lo=500,fo=.8),.35*g,.7);c.por(q,som('bang_03.ogg',tom=.65),.9*g,.5);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.75),.22*g,.3)
def baque(c,q,g):c.por(q,som('stomp_01.ogg',tom=.85),.8*g,.35);c.por(q,som('armor-light.wav',0,.5,.9),.35*g,.25)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
c=C['Summon']=Clip(150)   # portal, subida, giro do cajado, cravada com relampagos
c.por(0,ruido(2.7,40,260,[(0,0),(.3,.7),(.85,1),(1,0)],7),.75);c.por(2,tom(2.7,92,277,[(0,0),(.25,.5),(.85,1),(1,0)],(1,.7,.55,.4,.25),.012),.40,.55);c.por(2,tom(2.7,110,330,[(0,0),(.4,.4),(.85,.8),(1,0)],(1,.4,.3),.02),.22,.6)
c.por(8,ruido(2.4,900,5000,[(0,0),(.5,.4),(.92,1),(1,0)],11),.16,.5);c.por(28,estalos(1.6,22,[(0,0),(.3,.8),(1,.5)],seed=3),.42,.5);c.por(64,som('bang_03.ogg',tom=.7),.35,.6)
giro(c,79,.75,.85);giro(c,84,.85,1.);giro(c,89,.7,1.15);c.por(82,tom(.55,300,900,[(0,0),(.9,1),(1,0)],(1,.4,.25)),.25,.5)
crava(c,98,1.15);trovao(c,98,.75);c.por(98,estalos(1.0,45,[(0,1),(.4,.6),(1,0)],seed=4),.55,.5);c.por(99,tom(1.3,196,185,[(0,0),(.03,1),(1,0)],(1,.7,.5,.3)),.35,.7)
c=C['Attack']=Clip(110)   # Chaos Scepter Blast: sobe no q11, carga (0,5 a 1,5 s), arremesso no q47, estouro no q56, pousa no q90
giro(c,8,.45,.8);c.por(16,tom(1.03,110,880,[(0,0),(.6,.6),(.96,1),(1,0)],(1,.55,.4,.25),.018),.42,.4);c.por(16,ruido(1.03,1500,7000,[(0,0),(.7,.5),(.97,1),(1,0)],19),.24,.3);c.por(20,ruido(.9,60,300,[(0,0),(1,1)],13),.42)
c.por(16,estalos(1.03,38,[(0,.1),(.5,.6),(1,1)],seed=5),.60,.4);giro(c,42,1.1,.8)
c.por(47,som('cannon_02.ogg',tom=1.05),.75,.5);c.por(47,tom(.34,900,260,[(0,1),(.7,.8),(1,0)],(1,.6,.4,.3)),.45,.4);c.por(47,ruido(.36,400,7000,[(0,1),(.6,.6),(1,.9)],27),.45,.3)
c.por(56,som('bang_03.ogg',tom=.6),1.05,.7);c.por(56,som('bang_06.ogg',tom=.75),.6,.6);trovao(c,56,.95,.95,1.7);c.por(56,estalos(1.0,50,[(0,1),(.4,.7),(1,0)],seed=6),.60,.5);c.por(56,ruido(1.1,45,220,[(0,1),(.5,.6),(1,0)],10),.65);c.por(94,som('metal_hit_03.ogg',tom=.9),.16,.4)
c.por(9,ruido(.75,150,2600,[(0,0),(.35,1),(1,0)],23),.55,.4);c.por(11,tom(.8,130,330,[(0,0),(.5,1),(1,0)],(1,.5,.3),.02),.28,.5);c.por(68,ruido(.75,120,1800,[(0,0),(.6,1),(1,0)],24),.32,.35);c.por(68,tom(.75,300,120,[(0,0),(.4,1),(1,0)],(1,.5,.3),.02),.18,.5);baque(c,90,.45)   # levita e pousa
c=C['Defense']=Clip(30);giro(c,3,.55,1.);c.por(8,som('armor-light.wav',0,.5),.30,.3);c.por(13,som('metal_hit_03.ogg',tom=1.),.28,.4);escudo(c,10)
c=C['Damage']=Clip(34);c.por(0,som('bang_03.ogg',tom=.95),.95,.3);c.por(0,estalos(.4,60,[(0,1),(1,0)],seed=8),.35,.3);c.por(1,som('armor-light.wav',0,.6,.85),.55,.3);c.por(2,som('metal-ringing.wav',0,.8,1.,lo=600,fo=.5),.22,.5);baque(c,8,.5);baque(c,26,.25)
c=C['Destroy']=Clip(122);c.por(0,som('bang_03.ogg',tom=.8),1.,.5);c.por(1,som('armor-light.wav',0,.6,.8),.5,.3);baque(c,11,.45);crava(c,19,.55)
c.por(28,tom(.8,220,660,[(0,0),(.6,1),(1,0)],(1,.6,.4,.3),.03),.40,.6);c.por(29,estalos(.75,40,[(0,.4),(.5,1),(1,0)],seed=9),.55,.5);trovao(c,34,.45,1.1,.9)
baque(c,55,1.1);c.por(55,som('metal_hit_03.ogg',tom=.75),.30,.5);c.por(66,ruido(1.8,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],7),.7,.25);c.por(66,tom(1.8,330,65,[(0,0),(.2,.8),(1,0)],(1,.6,.45,.3)),.40,.6);c.por(74,estalos(1.2,18,[(0,.6),(1,0)],seed=10),.30,.5);c.por(103,som('bang_03.ogg',tom=.6),.32,.7)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=2.6,Summon=2.4,Defense=1.,Damage=1.)
ALVO=dict(Summon=.95,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
