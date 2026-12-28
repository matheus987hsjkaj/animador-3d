# Sons do Thousand Dragon (Idle e Defense_Idle ficam mudos): rugidos e asas (gravacoes CC0) e fogo sintetizado. uso: python thousand_dragon.py PASTA_FONTES PASTA_SAIDA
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
C={}
# dragao milenar: voz mais grave e rouca que a dos outros (tom .84)
def bufo(c,q,g,d=.45):c.por(q,ruido(d,500,3400,[(0,0),(.12,1),(.5,.5),(1,0)]),.8*g,.3);c.por(q,som('beast_growl_3.wav',.3,d,.7,hi=1400,fo=d*.5),.4*g,.3)   # sopro pelas narinas
# Summon: sobe da carta com as asas fechadas (0-39), assenta (45), abre as asas e ruge (50-74)
c=C['Summon']=Clip(92)
c.por(1,ruido(1.4,40,280,[(0,0),(.3,.8),(.85,1),(1,0)],9),.70,.2);c.por(5,som('sfx100v2_stones_01.ogg',tom=.55),.28,.3);c.por(20,som('sfx100v2_stones_02.ogg',tom=.6),.24,.3);rosnado(c,13,S5,.3,1.0,.60,.50);baque(c,42,.80);asa(c,48,1.10,.55);rugido2(c,53,1.0,1.20,.84);asa(c,66,.6,.5);bufo(c,80,.30,.36)
# Attack: rosna e se encolhe (2-10), puxa o ar pelas narinas (13-37), fogo pelas duas narinas (38-72), estoura no alvo (45), chamas apagam (74-94), bufa fumaca
c=C['Attack']=Clip(96)
rosnado(c,1,SN,4.8,.5,.60,.45);asa(c,13,.7,.6);c.por(13,ruido(.82,700,4200,[(0,0),(.55,.45),(.95,1),(1,0)],0),.50,.3);c.por(15,fogo(.76,[(0,0),(.7,.3),(1,.75)],70),.34,.2);c.por(16,som(SN,0,.7,.50,hi=900,fi=.2,fo=.2),.40,.3)
c.por(38,som('cannon_02.ogg',tom=.80),.75,.5);rugido2(c,37.5,.9,.42,.80);c.por(38,fogo(1.28,[(0,.3),(.04,1),(.35,.88),(.8,1),(.9,.8),(1,0)],60),1.15,.35);c.por(38,ruido(1.2,900,6500,[(0,.4),(.04,1),(.85,.8),(1,0)],11),.40);c.por(38,ruido(1.25,38,170,[(0,0),(.05,1),(.88,.9),(1,0)],7),.60)
c.por(45,som('bang_03.ogg',tom=.60),.95,.6);c.por(56,som('bang_03.ogg',tom=.75,hi=1800),.40,.5);asa(c,54,.45);c.por(74,fogo(.7,[(0,.75),(.4,.45),(1,0)],80),.50,.4);bufo(c,76,.42)
# Defense: rosnado curto, asas fecham, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,3,SN,0,.42,.62,.45);asa(c,6,1.0,.42);escudo(c,11)
# Damage: pancada, urro de dor e asas
c=C['Damage']=Clip(34);c.por(0,som('bang_03.ogg',tom=.9,fi=.002),.95,.3);c.por(0,som('stomp_01.ogg',tom=.9,fi=.002),.40,.25);c.por(1.5,som(SA,0,.85,.72,fo=.3),.95,.5);asa(c,2,.45,.4);bufo(c,20,.26,.38)
# Destroy: golpe, urro, cambaleia (21), ultimo rugido (31), cai sobre as garras (46-50) e afunda (60-98)
c=C['Destroy']=Clip(98);c.por(0,som('bang_03.ogg',tom=.78,fi=.002),1.,.5);rugido2(c,2,.60,.80,.90);baque(c,20,.45);c.por(30,som(SA,10.3,.65,.62,fo=.35),.75,.6);c.por(30,som('monster_roar.wav',.1,.8,.80,fo=.3),.50,.5);baque(c,46,1.10);baque(c,49,.5);asa(c,44,.6,.4);c.por(52,som('beast_growl_2.wav',0,1.2,.62,fo=.9),.50,.6)
c.por(60,ruido(1.25,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],8),.65,.2);c.por(65,som('sfx100v2_stones_01.ogg',tom=.55),.28,.3);c.por(79,som('sfx100v2_stones_02.ogg',tom=.55),.22,.3)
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
