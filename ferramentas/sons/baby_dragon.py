# Sons do Baby Dragon (Idle e Defense_Idle ficam mudos): rugidos agudos de filhote e asas pequenas (gravacoes CC0), fogo e fumaca sintetizados. uso: python baby_dragon.py PASTA_FONTES PASTA_SAIDA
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
def rugido2(c,q,d,g,t=1.):  # mais grave e aspero que o do Blue-Eyes
    c.por(q,som('monster_roar.wav',.1,d*1.1,1.02*t,fo=d*.45),1.0*g,.55);c.por(q,som(SN,0,d*.9,.70*t,fo=.4),.80*g,.6);c.por(q+1,som(SA,0,d*.7,.82*t,lo=350,fo=.4),.45*g,.6)
def fogo(d,env,estalo=45,lo=90,hi=5200):  # labareda: sopro grave que ondula + estalos soltos
    n=int(d*SR);on=bp(rng.normal(size=n),None,9,1);on/=abs(on).max();x=bp(rng.normal(size=n),lo,700)*1.5;x/=np.sqrt((x**2).mean());y=bp(rng.normal(size=n),500,hi);y/=np.sqrt((y**2).mean());x=(x+.62*y)*(.72+.45*on);k=int(estalo*d)
    for p in (rng.random(k)*n).astype(int):m=int(SR*rng.uniform(.001,.008));b=rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(1.,5.);x[p:p+m]+=b[:max(0,n-p)]
    return x/(np.sqrt((x**2).mean())*4)*np.interp(np.arange(n)/SR/d,*zip(*env))
def grito(c,q,d,g,t=1.):  # filhote: as mesmas gravacoes bem mais agudas e curtas
    c.por(q,som('monster_roar.wav',.1,d*2.1,2.05*t,lo=260,fo=d*.8),.80*g,.35);c.por(q,som(SA,0,d*1.7,1.75*t,lo=400,fo=d*.6),.75*g,.35);c.por(q+.5,som(SN,0,d*1.5,1.55*t,lo=300,fo=d*.6),.40*g,.3)
def resmungo(c,q,n,a,d,t,g):c.por(q,som(n,a,d*t,t,lo=200,hi=4200,fi=.05,fo=.12),g,.25)
def asinha(c,q,g):c.por(q,ruido(.26,260,1900,[(0,0),(.3,1),(.55,.45),(1,0)]),.70*g,.2);c.por(q,som('dragonflap.wav',0,.75,2.1),.45*g,.1)
def tum(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.25),.85*g,.3);c.por(q,som('bang_03.ogg',tom=1.15,hi=1100),.35*g,.3)
C={}
# Summon: sobe encolhido e girando (0-40), toma impulso (46), dispara para cima com um grito (47-53) e bate as asas (47, 62, 77)
c=C['Summon']=Clip(92)
c.por(1,ruido(1.3,60,420,[(0,0),(.3,.8),(.85,1),(1,0)],9),.55,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.9),.28,.3);c.por(22,som('sfx100v2_stones_02.ogg',tom=1.),.24,.3);resmungo(c,24,S5,.3,.45,1.7,.40)
resmungo(c,40,'beast_growl_3.wav',.3,.22,1.9,.35);c.por(47,ruido(.30,500,3600,[(0,0),(.5,1),(1,0)]),.35,.2);asinha(c,47,1.2);grito(c,50,.75,1.25);asinha(c,62.3,.85);asinha(c,77.6,.7);resmungo(c,80,'beast_growl_2.wav',.1,.25,2.,.25)
# asas do Attack: uma batida a cada 18 quadros, como na animacao
# Attack: bufa (6-10), puxa o ar (14-35), sopro de fogo (36-66), foguinhos apagam (66-80), soluco de fumaca (75)
c=C['Attack']=Clip(90)
c.por(5,ruido(.18,900,5200,[(0,0),(.3,1),(1,0)]),.28,.2);c.por(9,ruido(.18,900,5200,[(0,0),(.3,1),(1,0)]),.24,.2);resmungo(c,3,SN,4.8,.35,1.7,.35);asinha(c,1,.45);asinha(c,19,.7);c.por(13,ruido(.76,500,4200,[(0,0),(.55,.5),(.95,1),(1,0)]),.50,.25);c.por(20,tom(.52,240,640,[(0,0),(.7,.6),(1,0)],(1,.5,.3),.01),.20,.3)
grito(c,35.5,.55,.95,.92);c.por(36,som('cannon_02.ogg',tom=1.15),.55,.4);c.por(36,fogo(1.12,[(0,.2),(.05,1),(.4,.85),(.85,1),(.95,.7),(1,0)],60,130,6000),1.10,.3);c.por(36,ruido(1.05,60,260,[(0,0),(.06,1),(.9,.9),(1,0)],9),.35);c.por(45,som('bang_03.ogg',tom=.95),.60,.5);asinha(c,37,.4);asinha(c,55,.5);asinha(c,73,.5);c.por(65,fogo(.50,[(0,.7),(.4,.4),(1,0)],70,200,6000),.45,.3)
c.por(75,tom(.13,300,620,[(0,0),(.2,1),(.7,.8),(1,0)],(1,.7,.45,.25),.0),.80,.3);c.por(75,ruido(.30,700,4200,[(0,1),(.3,.6),(1,0)]),.35,.3)
# Defense: resmungo, asas e punhos fecham, escudo padrao
c=C['Defense']=Clip(30);resmungo(c,3,SN,0,.28,1.7,.45);asinha(c,1,.6);asinha(c,16,.6);escudo(c,11)
# Damage: pancada, ganido e asas correndo para se segurar no ar
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.1,fi=.002),.90,.3);c.por(0,som('metal_hit_03.ogg',tom=1.1,fi=.002),.16,.2);grito(c,1.5,.42,.95,1.12);asinha(c,2,.5);asinha(c,13,.75);asinha(c,25,.6);resmungo(c,20,'beast_growl_3.wav',.3,.20,1.9,.28)
# Destroy: golpe, ganido, cambaleia, ultimo grito (27), cai sentado (37), resmunga tonto (46) e afunda (60-96)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),1.,.4);c.por(0,som('metal_hit_03.ogg',tom=1.,fi=.002),.18,.2);grito(c,2,.45,.80,1.06);asinha(c,2,.5);asinha(c,13,.75);asinha(c,25,.55);grito(c,27,.45,.60,.92);tum(c,38,1.15);c.por(38,som('sfx100v2_stones_01.ogg',tom=.9),.22,.3);asinha(c,40,.45)
c.por(46,som('beast_growl_2.wav',0,1.3,1.55,lo=180,fo=.5),.50,.4);c.por(60,ruido(1.10,60,420,[(0,0),(.25,1),(.75,.8),(1,0)],8),.55,.2);c.por(64,som('sfx100v2_stones_01.ogg',tom=.75),.26,.3);c.por(78,som('sfx100v2_stones_02.ogg',tom=.75),.22,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=2.3,Summon=2.2,Attack=1.6,Defense=1.,Damage=1.)
ALVO=dict(Summon=.95,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
