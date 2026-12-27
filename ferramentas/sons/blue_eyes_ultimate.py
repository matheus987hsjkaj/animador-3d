# Sons dos 7 clipes: camadas de gravacoes CC0 + energia sintetizada. uso: python som.py PASTA_FONTES PASTA_SAIDA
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
def rugido(c,q,d,g,forca=1.):  # tres cabecas: tres vozes com tom e tempo diferentes, mais o corpo grave
    c.por(q,som('monster_roar.wav',.1,d*1.0,1.0,fo=d*.45),.95*g,.5)
    c.por(q+0,som(SN,0,d*.62,.62,fo=.35),.85*g*forca,.6);c.por(q+2,som(SN,4.8,d*.74,.74,fo=.4),.62*g*forca,.6);c.por(q+4,som(SN,9.6,d*.52,.55,fo=.4),.62*g*forca,.6)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d,t,hi=2600,fi=.12,fo=.3),g,.35)
def asa(c,q,g,d=.55):c.por(q,ruido(d,90,900,[(0,0),(.35,1),(.55,.5),(1,0)]),.9*g,.3);c.por(q,som('dragonflap.wav',0,.9,1.2),.5*g)
def baque(c,q,g):c.por(q,som('stomp_01.ogg',tom=.75),.9*g,.4);c.por(q,som('bang_03.ogg',tom=.7,hi=900),.55*g,.4);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.7),.22*g,.3)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def idle(q):
    c=Clip(q);v=[(6,S3,0.,1.0,.55,.34),(48,'beast_growl_3.wav',.2,1.1,.8,.26),(84,SN,4.8,.75,.5,.30)] if q>100 else [(8,'beast_growl_3.wav',.2,1.0,.75,.30)]
    for a in v:rosnado(c,*a[:1],*a[1:5],a[5])
    c.por(4,ruido((q-8)/30,120,700,[(0,0),(.25,.8),(.5,.15),(.75,.8),(1,0)]),.16);return c
C={}
c=C['Summon']=Clip(165)
c.por(0,som('sfx100v2_thunder_01.ogg',.4,3.2,.7,hi=700,fi=.6,fo=1.2),.55,.2);c.por(0,ruido(2.8,40,260,[(0,0),(.3,.7),(.85,1),(1,0)],9),.8)
c.por(2,tom(2.7,90,300,[(0,0),(.25,.5),(.8,1),(1,0)],(1,.6,.5,.3),.01),.40,.5);c.por(10,ruido(2.4,900,5000,[(0,0),(.5,.4),(.92,1),(1,0)],13),.20,.5)
rosnado(c,46,S5,.3,1.0,.5,.45);baque(c,80,.9);asa(c,92,1.1,.6);c.por(97,som('bang_03.ogg',tom=.6),.6,.6);rugido(c,97,2.0,1.15);c.por(100,som('sfx100v2_thunder_01.ogg',.5,1.8,1.),.45,.4);asa(c,128,.8);rosnado(c,144,'beast_growl_3.wav',.3,.6,.8,.25)
C['Idle']=idle(120)
c=C['Attack']=Clip(122)
rosnado(c,4,SN,4.8,.75,.55,.5);asa(c,18,.8,.7)
for j in range(3):c.por(20+4*j,tom(1.05-.12*j,110*1.26**j,520*1.26**j,[(0,0),(.6,.6),(.96,1),(1,0)],(1,.5,.35,.2),.015),.24,.4)
c.por(20,ruido(1.05,1500,7000,[(0,0),(.7,.5),(.97,1),(1,0)],22),.30,.3);c.por(26,ruido(.85,60,300,[(0,0),(1,1)],14),.45)
c.por(52,som('cannon_02.ogg',tom=.75),.9,.5);rugido(c,51,1.35,.8,.9)
for j in range(3):c.por(52+j,tom(1.15,[95,120,151][j],[82,104,130][j],[(0,0),(.03,1),(.8,.85),(1,0)],(1,.7,.6,.45,.35,.25),.02),.30,.3)
c.por(52,ruido(1.2,300,6500,[(0,0),(.03,1),(.8,.8),(1,0)],31),.62,.35);c.por(52,ruido(1.25,40,180,[(0,0),(.05,1),(.85,.9),(1,0)],11),.8)
c.por(58,som('bang_03.ogg',tom=.55),1.0,.7);c.por(58,som('sfx100v2_thunder_01.ogg',.55,2.0,.9),.75,.4);c.por(68,som('bang_06.ogg',tom=.6),.45,.6);c.por(88,ruido(.8,100,900,[(0,.6),(1,0)]),.35,.5);rosnado(c,98,SN,9.6,.5,.6,.25)
c=C['Defense']=Clip(32);asa(c,3,.9,.5);rosnado(c,6,SN,0,.45,.6,.5);escudo(c,10)
C['Defense_Idle']=idle(60)
c=C['Damage']=Clip(34);c.por(0,som('bang_03.ogg',tom=.85),.9,.3);c.por(0,som('sfx100v2_stones_02.ogg',tom=.7),.25,.2);c.por(2,som(SA,0,1.1*.7,.7,fo=.3),.85,.5);c.por(3,som(SN,9.6,.5,.75,fo=.3),.6,.5);baque(c,9,.35)
c=C['Destroy']=Clip(128);c.por(0,som('bang_03.ogg',tom=.7),1.,.5);rugido(c,2,1.1,.85,1.);baque(c,21,.5);c.por(34,som(SA,10.3,.8,.5,fo=.4),.55,.6);baque(c,40,.45);baque(c,57,1.2);c.por(60,som('beast_growl_2.wav',0,1.6,.62,fo=1.2),.6,.6)
c.por(78,ruido(1.6,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],8),.75,.2);c.por(80,tom(1.5,260,60,[(0,0),(.2,.8),(1,0)],(1,.5,.4,.2)),.35,.6)
# nivel relativo entre os clipes (golpes altos, descanso baixo) e picos iguais em todo celular
EQ=dict(Defense_Idle=4.,Destroy=2.6,Summon=2.4,Defense=1.,Damage=1.)
ALVO=dict(Summon=.95,Attack=.95,Destroy=.90,Damage=.85,Defense=.60,Idle=.22,Defense_Idle=.22)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
