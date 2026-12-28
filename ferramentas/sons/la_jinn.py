# Sons do La Jinn (Idle e Defense_Idle ficam mudos): voz grave de gigante (CC0, rpg-sound-pack), fumaca e fogo sintetizados. uso: python la_jinn.py PASTA_FONTES PASTA_SAIDA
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
def voz(c,q,n,a,d,t,g,rev=.45,**k):c.por(q,som(f'giant{n}.wav',a,d,t,fi=.01,fo=min(.25,(d or 1)*.35),**k),g,rev);c.por(q,som(f'giant{n}.wav',a,d,t*.75,hi=900,fi=.02,fo=min(.25,(d or 1)*.35)),g*.45,rev)
def fumo(c,q,d,g,sobe=True):c.por(q,ruido(d,180,2600 if sobe else 1500,[(0,0),(.45,1),(1,0)],5),g,.35);c.por(q,tom(d,110 if sobe else 330,330 if sobe else 95,[(0,0),(.5,1),(1,0)],(1,.4,.2),.03),g*.30,.6)
C={}
# Summon: fumaca sobe em espiral (0-40), assenta (46), ri abrindo os bracos (54-76)
c=C['Summon']=Clip(92)
fumo(c,0,1.45,.95);c.por(3,ruido(1.35,40,260,[(0,0),(.4,.8),(.9,1),(1,0)],9),.60,.2);c.por(8,tom(1.0,420,1250,[(0,0),(.6,.6),(1,0)],(1,0,.3,0,.15),.02),.16,.9);c.por(45,som('bang_03.ogg',tom=.75,hi=1200),.60,.4)
for q,g,t in((54,1.0,.92),(60,.80,.97),(65,.95,.90),(70,.65,.86)):voz(c,q,1,0,.42,t,g)
fumo(c,54,.6,.30)
# Attack: puxa o ar e a fumaca (6-38), sopro de fogo (40-72), apaga (72-92)
c=C['Attack']=Clip(96)
voz(c,2,4,0,.45,.85,.45);c.por(8,ruido(1.05,350,3600,[(0,0),(.55,.45),(.95,1),(1,0)],0),.60,.3);fumo(c,8,1.05,.55);c.por(16,fogo(.80,[(0,0),(.7,.35),(1,.8)],60),.32,.2)
c.por(40,som('cannon_02.ogg',tom=.85),.75,.5);voz(c,39,2,0,1.15,.85,.75);c.por(40,fogo(1.28,[(0,.2),(.04,1),(.35,.88),(.8,1),(.92,.8),(1,0)],50),1.1,.35);c.por(40,ruido(1.25,38,190,[(0,0),(.05,1),(.88,.9),(1,0)],7),.60);c.por(50,som('bang_03.ogg',tom=.65),.80,.6);c.por(62,som('bang_03.ogg',tom=.78,hi=1800),.45,.6);c.por(72,fogo(.75,[(0,.7),(.4,.4),(1,0)],70),.42,.4);fumo(c,71,.75,.35,False)
# Defense: bufa, fecha os punhos (metal dos braceletes), escudo padrao
c=C['Defense']=Clip(30);voz(c,2,4,0,.40,.95,.60);c.por(12,som('metal_hit_03.ogg',tom=.9),.28,.3);escudo(c,11)
# Damage: pancada e gemido
c=C['Damage']=Clip(34);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.95,.3);c.por(0,som('metal_hit_03.ogg',tom=.9,fi=.002),.25,.25);voz(c,1.5,5,0,.80,.95,1.0);fumo(c,3,.6,.30,False)
# Destroy: golpe, cambaleia (20), grito (30), tomba (46-51) e a fumaca volta para a carta em espiral (60-100)
c=C['Destroy']=Clip(100);c.por(0,som('bang_03.ogg',tom=.82,fi=.002),1.,.5);c.por(0,som('metal_hit_03.ogg',tom=.8,fi=.002),.28,.3);voz(c,2,5,0,.60,.90,.85);voz(c,18,4,0,.40,.85,.40);voz(c,29,2,0,.85,.95,1.0,.6)
c.por(46,som('stomp_01.ogg',tom=.75),1.,.4);c.por(46,som('bang_03.ogg',tom=.7,hi=900),.65,.4);c.por(47,som('metal_falling_01.ogg',0,.7,.8),.24,.4);voz(c,54,1,0,.9,.62,.38,.7);fumo(c,60,1.30,.95,False);c.por(62,ruido(1.2,40,260,[(0,0),(.25,1),(.75,.8),(1,0)],8),.55,.2)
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
