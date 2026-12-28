# Sons da Magician of Faith (Idle e Defense_Idle ficam mudos): sinos e brilho da lua sintetizados, cajado de madeira, tecido, vento e pancadas CC0. uso: python magician_of_faith.py PASTA_FONTES PASTA_SAIDA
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
def sino(c,q,f,g,d=1.6,rev=.7):  # sino da lua: parciais que somem em tempos diferentes
    n=int(d*SR);t=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k/d) for r,a,k,p in((1,1,5,0),(2.0,.55,7,1),(2.76,.38,9,2),(5.4,.20,15,3)));c.por(q,borda(x*.22,.003,.2),g,rev)
def brilho(c,q0,q1,n,g,f0=1100,f1=3200):  # cintilar que sobe
    for i in range(n):u=i/max(n-1,1);e=[1,1.122,1.26,1.498,1.682][i%5];sino(c,q0+(q1-q0)*u,f0*(f1/f0)**u*e,g*(.5+.5*u)*rng.uniform(.6,1),.55,.6)
def tecido(c,q,d,g,lo=500,hi=4200):c.por(q,ruido(d,lo,hi,[(0,0),(.3,1),(.55,.5),(.7,.8),(1,0)],7),g,.15)
def passo(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.7,hi=1800),.40*g,.2);c.por(q,ruido(.10,900,4000,[(0,1),(1,0)]),.12*g,.1)
def cajado(c,q,g,t=1.):  # ponta de madeira batendo na carta
    n=int(.22*SR);a=np.arange(n)/SR;x=sum(k*np.sin(2*np.pi*f*t*a)*np.exp(-a*e) for f,k,e in((310,1,30),(720,.6,45),(1340,.35,70)));c.por(q,borda(x*.35,.001,.05),g,.35);c.por(q,som('stomp_01.ogg',tom=1.3*t,fi=.002),.45*g,.3)
def vento(c,q,d,g,lo=300,hi=3000):c.por(q,ruido(d,lo,hi,[(0,0),(.55,1),(1,0)]),g,.25)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta (1-40), apresenta o cajado (43-56), assenta e apoia o cajado (84)
c=C['Summon']=Clip(92)
c.por(1,ruido(1.35,60,360,[(0,0),(.3,.8),(.85,1),(1,0)],11),.45,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.8),.18,.3);tecido(c,16,.8,.22);brilho(c,14,38,7,.16,700,1500)
passo(c,42,.45);tecido(c,45,.50,.36);vento(c,46,.36,.24);sino(c,53,880,.55,1.3,.9);sino(c,54,1318,.36,1.3,.9);brilho(c,55,65,6,.18,1800,3400);tecido(c,69,.40,.28);cajado(c,85,.75)
# Attack: ergue o cajado (6-24), a lua carrega (9-38), golpe e disparo (39), a lua voa (39-48), estouro (48), volta e apoia o cajado (87)
c=C['Attack']=Clip(96)
tecido(c,5,.45,.34);vento(c,8,.40,.24);c.por(10,tom(.95,220,880,[(0,0),(.6,.5),(.96,1),(1,0)],(1,.45,.3,.15),.012),.34,.5);c.por(11,ruido(.92,2200,9000,[(0,0),(.9,.9),(1,0)],15),.16,.4);brilho(c,12,37,14,.26,900,3000)
passo(c,39,.8);tecido(c,34,.30,.45);vento(c,34.5,.22,.85,500,6000);c.por(36.2,som('swing.wav',tom=.95),.70,.3)
c.por(39,tom(.36,1700,640,[(0,1),(.5,.7),(1,0)],(1,.5,.35,.2),.02),.50,.5);sino(c,39,1568,.50,.9);c.por(39,ruido(.34,1200,8000,[(0,.8),(.6,.6),(1,0)],28),.34,.4)
c.por(48,som('bang_06.ogg',tom=1.05,fi=.002),.90,.5);c.por(48,som('bang_03.ogg',tom=.9,hi=1600,fi=.002),.75,.4);c.por(48,ruido(.6,700,7500,[(0,1),(.3,.45),(1,0)],21),.42,.5)
for f,g in((784,.62),(1175,.50),(1568,.38),(2349,.26)):sino(c,48,f,g,1.5,.9)
brilho(c,51,63,8,.18,3200,1500);tecido(c,68,.45,.26);passo(c,76,.45);cajado(c,87,.65)
# Defense: passos (10 e 17), cajado na frente, escudo padrao
c=C['Defense']=Clip(30);tecido(c,2,.5,.42);passo(c,10,.6);passo(c,17,.6);sino(c,14,1175,.18,.7);escudo(c,13)
# Damage: pancada, tecido, passo para tras (8), volta (24), cajado na carta (31)
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.15,fi=.002),.90,.3);c.por(0,som('stomp_01.ogg',tom=1.2,fi=.002),.6,.2);c.por(0,ruido(.16,900,6500,[(0,1),(1,0)]),.45,.3);sino(c,.6,1046,.24,.6);tecido(c,1.5,.35,.55);passo(c,8,.8);tecido(c,14,.30,.28);passo(c,24,.45);cajado(c,31,.5)
# Destroy: golpe, passo em falso (10), apoia no cajado (19), joelhos (36), tomba (55), a lua se apaga, afunda (57-96)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),1.,.5);c.por(0,som('stomp_01.ogg',tom=1.,fi=.002),.7,.3);c.por(0,ruido(.22,800,6000,[(0,1),(1,0)]),.45,.4);tecido(c,2,.4,.5);passo(c,10,.8);cajado(c,18.5,.95,.9);tecido(c,24,.5,.42)
c.por(35.5,som('stomp_01.ogg',tom=1.0),.85,.35);tecido(c,35,.45,.55);tecido(c,49,.40,.40);c.por(55,som('stomp_01.ogg',tom=.9),.75,.35);cajado(c,56,.6,.8)
for i,f in enumerate((1568,1318,1046,784,587)):sino(c,44+i*5,f,.30-.03*i,1.2,.9)
c.por(57,ruido(1.25,50,340,[(0,0),(.25,1),(.75,.8),(1,0)],9),.55,.2);c.por(63,som('sfx100v2_stones_01.ogg',tom=.75),.24,.3);c.por(75,som('sfx100v2_stones_02.ogg',tom=.75),.20,.3)
# nivel relativo entre os clipes e picos iguais em todo celular
EQ=dict(Destroy=1.2,Summon=1.3,Attack=.9,Defense=1.,Damage=.8)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
