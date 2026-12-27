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
SN,SA,S3,S5='monster-snarls.ogg','monster-snarl-attack.ogg','monsters-snarls-3.ogg','monster-snarl-5.ogg'
def rugido(c,q,d,g,forca=1.):  # uma so cabeca: um grito principal, mais agudo que o do Ultimate, com corpo grave
    c.por(q,som('monster_roar.wav',.1,d*1.25,1.22,fo=d*.45),.85*g,.55);c.por(q,som(SN,0,d*.86,.80,fo=.4),.80*g*forca,.6);c.por(q+1,som(SA,0,d*.6,.92,lo=500,fo=.4),.35*g*forca,.6)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d,t,hi=2600,fi=.12,fo=.3),g,.35)
def asa(c,q,g,d=.55):c.por(q,ruido(d,90,900,[(0,0),(.35,1),(.55,.5),(1,0)]),.9*g,.3);c.por(q,som('dragonflap.wav',0,.9,1.2),.5*g)
def baque(c,q,g):c.por(q,som('stomp_01.ogg',tom=.75),.9*g,.4);c.por(q,som('bang_03.ogg',tom=.7,hi=900),.55*g,.4);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.7),.22*g,.3)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
c=C['Summon']=Clip(142)
c.por(0,ruido(2.5,40,260,[(0,0),(.3,.7),(.85,1),(1,0)],9),.75);c.por(2,tom(2.5,110,330,[(0,0),(.25,.5),(.8,1),(1,0)],(1,.6,.5,.3),.01),.42,.5);c.por(8,ruido(2.2,900,5000,[(0,0),(.5,.4),(.92,1),(1,0)],13),.18,.5)
rosnado(c,40,S5,.3,.9,.7,.40);asa(c,46,.7);baque(c,66,.65);asa(c,80,1.15,.6);c.por(84,som('bang_03.ogg',tom=.65),.45,.6);rugido(c,86,1.5,1.15);asa(c,98,.85);rosnado(c,124,'beast_growl_3.wav',.3,.5,.95,.22)
c=C['Attack']=Clip(106)
rosnado(c,3,SN,4.8,.6,.75,.45);asa(c,13,.8,.6);asa(c,42,.9);asa(c,64,.6)
c.por(16,tom(1.0,130,760,[(0,0),(.6,.6),(.96,1),(1,0)],(1,.5,.35,.2),.015),.42,.4);c.por(16,ruido(1.0,1500,7000,[(0,0),(.7,.5),(.97,1),(1,0)],22),.28,.3);c.por(22,ruido(.8,60,300,[(0,0),(1,1)],14),.40)
c.por(46,som('cannon_02.ogg',tom=.9),.85,.5);rugido(c,45,1.0,.7,.9);c.por(46,tom(1.05,142,122,[(0,0),(.03,1),(.8,.85),(1,0)],(1,.7,.6,.45,.35,.25),.02),.48,.3)
c.por(46,ruido(1.1,400,7500,[(0,0),(.03,1),(.8,.8),(1,0)],31),.60,.35);c.por(46,ruido(1.1,45,200,[(0,0),(.05,1),(.85,.9),(1,0)],11),.65)
c.por(53,som('bang_03.ogg',tom=.65),.95,.7);c.por(53,som('sfx100v2_thunder_01.ogg',.55,1.6,1.05),.5,.4);c.por(76,ruido(.7,100,900,[(0,.6),(1,0)]),.32,.5);rosnado(c,86,SN,9.6,.45,.8,.22)
c=C['Defense']=Clip(30);asa(c,3,.8,.45);rosnado(c,5,SN,0,.4,.8,.45);escudo(c,10)
c=C['Damage']=Clip(32);c.por(0,som('bang_03.ogg',tom=.95),.9,.3);c.por(0,som('sfx100v2_stones_02.ogg',tom=.8),.22,.2);c.por(2,som(SA,0,.85,.95,fo=.3),.95,.5);baque(c,9,.3)
c=C['Destroy']=Clip(112);c.por(0,som('bang_03.ogg',tom=.8),1.,.5);rugido(c,2,.85,.85,1.);baque(c,20,.45);c.por(30,som(SA,10.3,.8,.72,fo=.4),.65,.6);baque(c,50,1.05);c.por(53,som('beast_growl_2.wav',0,1.4,.80,fo=1.),.55,.6)
c.por(66,ruido(1.45,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],8),.7,.2);c.por(68,tom(1.4,300,70,[(0,0),(.2,.8),(1,0)],(1,.5,.4,.2)),.35,.6)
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
