# Sons do Time Magician (Idle e Defense_Idle ficam mudos): tique-taque, corda, mola, sinos e magia sintetizados; batidas e tecido de gravacoes CC0. uso: python time_magician.py PASTA_FONTES PASTA_SAIDA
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
def tique(c,q,g=.5,alto=1):  # clique de relogio: dois estalos curtos com corpo de madeira
    n=int(.05*SR);t=np.arange(n)/SR;f=2350 if alto else 1650
    x=(np.sin(2*np.pi*f*t)*.6+np.sin(2*np.pi*f*2.63*t)*.35)*np.exp(-t*210)+bp(rng.normal(size=n),1800,9000)*np.exp(-t*480)*.8;c.por(q,x*.6,g,.25)
def corda(c,q0,q1,d0,d1,g=.35):  # catraca de dar corda: intervalo vai de d0 a d1 quadros
    q=q0;i=0
    while q<q1:u=(q-q0)/(q1-q0);tique(c,q,g*(.7+.3*(i%2)),i%2);q+=d0+(d1-d0)*u;i+=1
def sino(f,d=1.4,b=2.4):  # sininho de mesa
    t=np.arange(int(d*SR))/SR;return .22*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b*(1+.7*i)) for i,(r,a) in enumerate(((1,1),(2.01,.55),(2.98,.42),(4.23,.25),(5.41,.16))))*np.minimum(1,t/.002)
def mola(d=.6,f0=190,f1=420,v=17):  # mola solta
    t=np.arange(int(d*SR))/SR;f=(f0+(f1-f0)*t/d)*(1+.22*np.exp(-t*3)*np.sin(2*np.pi*v*t));ph=2*np.pi*np.cumsum(f)/SR;return .26*(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*np.exp(-t*4.5)*np.minimum(1,t/.004)
def pulinho(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.45),.55*g,.2);c.por(q,som('bang_03.ogg',tom=1.5,hi=1200,fi=.002),.22*g,.2);tique(c,q,.25*g,0)
def pano(c,q,g,t=1.3):c.por(q,som('dragonflap.wav',tom=t,lo=250),.5*g,.2)
def brilho(d,f0,f1,env,n=22):  # chuva de sininhos que sobe ou desce
    N=int(d*SR);o=np.zeros(N+SR);
    for i in range(n):
        u=i/n;p=int(u*N);x=sino(f0*(f1/f0)**u*(1,1.25,1.5,2)[i%4],.45,7);o[p:p+len(x)]+=x*.6
    o=o[:N];return o*np.interp(np.arange(N)/N,*zip(*env))
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe girando com barulho de corda (2-38), pousa (40), pulo (52-62), sino na pose (56)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.3,60,420,[(0,0),(.3,.8),(.85,1),(1,0)],9),.42,.2);corda(c,3,39,1.5,3.4,.55);pano(c,16,.6);pano(c,28,.7);pulinho(c,40,1.);tique(c,45,.4,1);tique(c,49,.4,0)
c.por(52,mola(.45,210,480),.75,.3);pano(c,54,.9);c.por(56,sino(1175,1.5),1.0,.7);c.por(58,sino(1568,1.4),.8,.7);c.por(56,brilho(.8,900,2400,[(0,0),(.1,1),(1,0)],14),.55,.6);pulinho(c,62,1.);tique(c,76,.35,1);tique(c,84,.35,0)
# Attack: luz junta no cajado (10-33) com corda acelerando, saltinhos (22, 28), dispara no pouso (34), voa (34-44), estoura no alvo (44), volta (71)
c=C['Attack']=Clip(84)
tique(c,2,.4,0);corda(c,9,33,3.2,1.0,.5);c.por(10,brilho(.78,500,2600,[(0,0),(.6,.6),(.95,1),(1,0)],26),.75,.4);c.por(10,tom(.80,160,640,[(0,0),(.7,.6),(.97,1),(1,0)],(1,.5,.3,.15),.02),.38,.4)
pulinho(c,22,.6);pulinho(c,28,.55);c.por(28,mola(.30,240,560),.55,.2);c.por(31,som('swing.wav',tom=.8),.6,.2);pulinho(c,34,1.1)
c.por(34,som('bang_03.ogg',tom=.9,fi=.002),.7,.4);c.por(34,sino(784,1.3),.95,.6);c.por(34,tom(.36,1500,520,[(0,1),(.7,.8),(1,0)],(1,.6,.35,.2),.05),.70,.4);c.por(34,ruido(.36,900,6000,[(0,.8),(.8,1),(1,0)],24),.45,.3)
c.por(44,som('cannon_02.ogg',tom=1.05,hi=6000,fi=.002),.85,.6);c.por(44,sino(523,1.3,2.),1.1,.8);c.por(44,sino(1047,1.2),.7,.8);c.por(45,brilho(.75,2600,800,[(0,1),(1,0)],22),.75,.6);corda(c,46,64,1.4,3.6,.32);pulinho(c,71,.7)
# Defense: pulinho para a guarda (14), escudo padrao
c=C['Defense']=Clip(30);tique(c,2,.45,1);pano(c,6,.5);pulinho(c,14,.8);tique(c,15,.45,0);escudo(c,13)
# Damage: pancada metalica, mola solta, pousa (8), volta (29)
c=C['Damage']=Clip(36);c.por(0,som('metal_slam_01.ogg',.04,tom=1.2,fi=.002),.80,.3);c.por(0,som('metal_hit_03.ogg',tom=1.1,fi=.002),.6,.4);c.por(0,som('bang_03.ogg',tom=1.1,hi=2500,fi=.002),.45,.2);c.por(1,sino(415,.8,5),.6,.4);c.por(3,mola(.55,330,190,15),.95,.3);pulinho(c,8,.8);tique(c,15,.35,1);tique(c,21,.3,0);pulinho(c,29,.6)
# Destroy: golpe, roda tonto com a corda acabando (10-40), cai de cara (49), mola e sino fraco, afunda (60-90)
c=C['Destroy']=Clip(92);c.por(0,som('metal_slam_01.ogg',.04,tom=1.1,fi=.002),.85,.4);c.por(0,som('metal_hit_03.ogg',tom=.95,fi=.002),.65,.4);c.por(0,som('bang_03.ogg',tom=1.,fi=.002),.5,.3);c.por(2,mola(.5,360,200,15),.8,.3)
corda(c,9,41,1.3,6.5,.6)
for q in(15.4,21.4,27.4,34.6):pulinho(c,q,.65)
c.por(12,tom(1.05,620,300,[(0,0),(.1,.7),(.8,.6),(1,0)],(1,.25,.1),.06),.32,.4);c.por(40,tom(.30,900,220,[(0,.5),(.8,1),(1,0)],(1,.3,.1)),.55,.3)
c.por(49,som('stomp_01.ogg',tom=.95),1.0,.4);c.por(49,som('metal_slam_01.ogg',tom=.95),.7,.5);c.por(49,som('metal_falling_01.ogg',tom=1.15,fo=.5),.4,.4);c.por(50,mola(.8,150,330,11),.8,.4);c.por(55,sino(392,1.3,2.4),.6,.7)
c.por(60,ruido(1.05,55,380,[(0,0),(.25,1),(.75,.8),(1,0)],8),.50,.2)
for q,a in((62,1),(70,0),(81,1)):tique(c,q,.38,a)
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
