# Sons do Sagan (Idle e Defense_Idle ficam mudos): voz de fera pequena (gravacoes CC0, mais agudas), energia da garra sintetizada, corte e pancada. uso: python sagan.py PASTA_FONTES PASTA_SAIDA
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;FF=os.environ.get('FFMPEG','ffmpeg');SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(19);cache={}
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
def grito(c,q,d,g,t=1.):  # bicho pequeno: agudo e rasgado
    c.por(q,som(SA,0,d*1.25*t,1.42*t,lo=260,fo=d*.35),.95*g,.45);c.por(q,som(SN,0,d*1.2,1.32*t,fo=.25),.65*g,.4);c.por(q,som('monster_roar.wav',.1,d*2.,2.05*t,fo=d*.4),.35*g,.4)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d*t,t,hi=3800,fi=.06,fo=.2),g,.3)
def risada(c,q,n,g,t=1.):  # risadinha: rosnados curtos em sequencia
    for i in range(n):c.por(q+i*3.4,som(SN,.05+.02*i,.17*t,(1.62+.07*(i%2)-.05*i)*t,lo=300,fi=.008,fo=.09),g*(1-.08*i),.35)
def pata(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.35),.7*g,.25);c.por(q,som('sfx100v2_stones_02.ogg',tom=1.45),.22*g,.2)
def corpo(c,q,g):c.por(q,som('stomp_01.ogg',tom=.92),.95*g,.35);c.por(q,som('bang_03.ogg',tom=.9,hi=900),.45*g,.35);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.95),.22*g,.3)
def sopro(c,q,d,g,lo=300,hi=3200):c.por(q,ruido(d,lo,hi,[(0,0),(.55,1),(1,0)]),g,.25)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta (2-40), agacha (46), pula (49), cai (57), ergue as garras e grita (62-77)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.35,55,380,[(0,0),(.3,.8),(.85,1),(1,0)],12),.55,.2);c.por(8,som('sfx100v2_stones_01.ogg',tom=.75),.26,.3);c.por(24,som('sfx100v2_stones_02.ogg',tom=.8),.22,.3);risada(c,24,4,.50);pata(c,40,.6);sopro(c,48,.26,.40);corpo(c,57,.65);grito(c,61.5,.62,1.1);rosnado(c,80,'beast_growl_3.wav',.3,.35,1.5,.22)
# Attack: arma a garra (4-23), energia carrega, salta (24), grito no ar, golpe (36-38), estouro (38), mortal para tras (54-72)
c=C['Attack']=Clip(96)
risada(c,3,3,.50);c.por(11,tom(.85,190,860,[(0,0),(.6,.5),(.96,1),(1,0)],(1,.5,.35,.2),.02),.34,.4);c.por(11,ruido(.85,900,5200,[(0,0),(.9,.9),(1,0)],19),.20,.3);pata(c,24,.7);sopro(c,24,.34,.42);grito(c,25,.42,.85,1.05)
c.por(34.4,som('swing.wav',tom=1.1),.85,.3);sopro(c,35,.16,.7,700,7000);c.por(38,som('bang_06.ogg',tom=1.,fi=.002),.95,.5);c.por(38,som('bang_03.ogg',tom=.85,fi=.002),.70,.4);c.por(38,som('sword.8.ogg',tom=.9,fi=.002),.32,.4);c.por(38,tom(.42,1500,170,[(0,1),(.4,.5),(1,0)],(1,.6,.45,.3)),.45,.5);c.por(38,ruido(.45,800,7000,[(0,1),(.4,.4),(1,0)],23),.45,.5)
risada(c,45,3,.36,1.05);pata(c,54,.55);sopro(c,55,.30,.42);sopro(c,62,.30,.36);corpo(c,72,.55);rosnado(c,78,SN,9.6,.32,1.35,.24)
# Defense: resmungo curto, bracos fecham, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,2,SN,0,.34,1.4,.60);escudo(c,13)
# Damage: pancada e ganido
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.15,fi=.002),.85,.3);c.por(0,som('stomp_01.ogg',tom=1.3,fi=.002),.5,.2);c.por(1.5,som(SA,0,.80,1.62,fo=.25),.95,.45);pata(c,17,.3);rosnado(c,21,'beast_growl_3.wav',.3,.33,1.6,.22)
# Destroy: golpe e grito, cambaleia (18, 27), ultimo grito (27), cai de costas (40), afunda (56-100)
c=C['Destroy']=Clip(100);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),1.,.5);grito(c,1.5,.48,.95,1.08);pata(c,18,.55);pata(c,27,.55);c.por(26,som(SA,10.3,.66,1.28,fo=.3),.80,.6);sopro(c,33,.25,.30);corpo(c,39.5,1.15);c.por(46,som('beast_growl_2.wav',0,1.1,1.45,fo=.6),.45,.5)
c.por(57,ruido(1.35,50,360,[(0,0),(.25,1),(.75,.8),(1,0)],10),.60,.2);c.por(62,som('sfx100v2_stones_01.ogg',tom=.72),.26,.3);c.por(76,som('sfx100v2_stones_02.ogg',tom=.72),.22,.3)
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
