# Sons da Quimera (Idle e Defense_Idle ficam mudos): duas vozes de fera grande (gravacoes CC0, uma grave e uma media), asas, vento sintetizado e pancada. uso: python quimera.py PASTA_FONTES PASTA_SAIDA
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;FF=os.environ.get('FFMPEG','ffmpeg');SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(41);cache={}
def bp(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def som(n,a=0,d=None,tom=1.,lo=None,hi=None,fi=.01,fo=.08):  # trecho, tom<1 = mais grave e lento
    if n not in cache:
        x=np.frombuffer(subprocess.run([FF,'-v','error','-i',f'{SRC}/{n}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float);assert len(x),n;cache[n]=x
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
def rugido(c,q,d,g):  # leao grave e, um instante depois, a outra cabeca mais aguda
    c.por(q,som('monster_roar.wav',.1,d*1.05,1.02,fo=d*.4),1.*g,.45);c.por(q,som('beast_growl_2.wav',0,d*.9,.88,fo=d*.4),.45*g,.35);c.por(q+3,som(SA,0,d*.95,.98,lo=160,fo=d*.35),.62*g,.4)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d*t,t,hi=3800,fi=.08,fo=.25),g,.3)
def asa(c,q,g,t=1.):c.por(q,som('dragonflap.wav',0,.55*t,t,fo=.15),.85*g,.3);c.por(q,ruido(.34,160,1900,[(0,0),(.4,1),(1,0)]),.45*g,.25)
def pata(c,q,g):c.por(q,som('stomp_01.ogg',tom=.95),.8*g,.25);c.por(q,som('sfx100v2_stones_02.ogg',tom=1.1),.2*g,.2)
def corpo(c,q,g):c.por(q,som('stomp_01.ogg',tom=.72),1.*g,.35);c.por(q,som('bang_03.ogg',tom=.7,hi=900),.5*g,.35);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.85),.25*g,.3)
def sopro(c,q,d,g,lo=300,hi=3200):c.por(q,ruido(d,lo,hi,[(0,0),(.55,1),(1,0)]),g,.25)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta (0-42), assenta (47), abre as asas e ruge (55-75)
c=C['Summon']=Clip(94)
c.por(1,ruido(1.45,50,360,[(0,0),(.3,.8),(.85,1),(1,0)],11),.60,.2);c.por(8,som('sfx100v2_stones_01.ogg',tom=.7),.28,.3);c.por(25,som('sfx100v2_stones_02.ogg',tom=.75),.24,.3);rosnado(c,18,'beast_growl_3.wav',.2,.9,.85,.45);corpo(c,45,.55);asa(c,51,.8);rugido(c,54.5,.92,1.15);asa(c,65,.4,1.15);rosnado(c,81,SN,9.6,.38,.9,.20)
# Attack: rosna encolhida (4-23), salta (27), ruge no ar, garras e rajada (41), pousa (44), volta com outra batida de asas (58-77)
c=C['Attack']=Clip(102)
rosnado(c,3,'beast_growl_3.wav',.1,.75,.82,.60);rosnado(c,10,SN,0,.45,.92,.32);asa(c,25,1.);pata(c,28,.5);sopro(c,28,.45,.45,250,4200);rugido(c,30,.50,.80);sopro(c,37,.17,.7,700,7500)
c.por(38.6,som('swing.wav',tom=.85),.8,.3);c.por(40.6,som('bang_06.ogg',tom=.85,fi=.002),.95,.5);c.por(40.6,som('bang_03.ogg',tom=.75,fi=.002),.75,.4);c.por(41.5,som('swing.wav',tom=1.15),.55,.3);c.por(41,ruido(.75,350,6500,[(0,1),(.25,.75),(1,0)],15),.55,.5);corpo(c,44,.8)
asa(c,57,.85);sopro(c,60,.42,.32,250,3200);asa(c,68,.45,1.1);corpo(c,77.5,.50);rosnado(c,84,SN,9.6,.36,.92,.22)
# Defense: rosnado curto, asas fecham, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,1,SN,0,.36,.92,.55);asa(c,8,.55,1.1);escudo(c,13)
# Damage: pancada e urro das duas
c=C['Damage']=Clip(35);c.por(0,som('bang_03.ogg',tom=1.,fi=.002),.9,.3);c.por(0,som('stomp_01.ogg',tom=1.05,fi=.002),.55,.2);c.por(1.5,som('monster_roar.wav',.1,.7,1.15,fo=.3),.8,.4);c.por(3,som(SA,0,.62,1.08,fo=.25),.6,.4);pata(c,10,.35);rosnado(c,20,'beast_growl_3.wav',.3,.36,1.,.22)
# Destroy: golpe, cambaleia (12, 21), ultimo rugido (30), as patas cedem (46), deita (56), afunda (58-98)
c=C['Destroy']=Clip(98);c.por(0,som('bang_03.ogg',tom=.85,fi=.002),1.,.5);c.por(1.5,som('monster_roar.wav',.1,.6,1.1,fo=.3),.8,.4);pata(c,12,.5);pata(c,21,.55);rugido(c,29,.68,.85);pata(c,46,.6);corpo(c,55.5,1.1);c.por(58,som('beast_growl_2.wav',0,1.0,.80,fo=.6),.42,.5)
c.por(60,ruido(1.22,45,340,[(0,0),(.25,1),(.75,.8),(1,0)],10),.60,.2);c.por(65,som('sfx100v2_stones_01.ogg',tom=.68),.26,.3);c.por(78,som('sfx100v2_stones_02.ogg',tom=.68),.22,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.6,Summon=1.6,Attack=1.,Defense=1.,Damage=1.)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run([FF,'-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run([FF,'-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
