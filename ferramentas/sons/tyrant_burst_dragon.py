# Sons do Tyrant Burst Dragon (Idle e Defense_Idle ficam mudos): rugidos, asas e estouros (gravacoes CC0) e luz sintetizada. uso: python tyrant_burst_dragon.py PASTA_FONTES PASTA_SAIDA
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
def luz(d,f0,f1,env,g=1.):  # energia de luz: acorde agudo que sobe + chiado fino
    return (tom(d,f0,f1,env,(1,.55,.45,.25,.18),.008)+.55*tom(d,f0*1.5,f1*1.5,env,(1,.3,.2),.011)+.30*ruido(d,3000,9500,env,17))*g
def rajada(c,q,g,t):  # disparo, voo de 6 quadros e estouro
    c.por(q,som('cannon_02.ogg',tom=1.05*t,fi=.002),.85*g,.4);c.por(q,tom(.34,1150*t,260*t,[(0,1),(.5,.6),(1,0)],(1,.6,.45,.3,.2)),.75*g,.4);c.por(q,ruido(.32,900,7000,[(0,1),(.4,.5),(1,0)]),.45*g,.3);c.por(q-1,som(SA,0,.36,1.02*t,lo=300,fo=.18),.55*g,.4)
    c.por(q+6,som('bang_03.ogg',tom=.80*t,fi=.002),1.0*g,.6);c.por(q+6,luz(.55,820*t,420*t,[(0,1),(.25,.5),(1,0)]),.42*g,.7);c.por(q+6,som('sfx100v2_thunder_01.ogg',.55,.9,1.0*t,fo=.6),.30*g,.4)
C={}
# Summon: sobe da carta na coluna de luz (0-74), assenta (74-83), abre as asas de luz e ruge (90-118)
c=C['Summon']=Clip(150)
c.por(0,ruido(2.6,40,260,[(0,0),(.3,.7),(.85,1),(1,0)],9),.70);c.por(4,luz(2.75,150,460,[(0,0),(.3,.35),(.85,1),(1,0)]),.40,.6);c.por(6,som('sfx100v2_stones_01.ogg',tom=.55),.24,.3);rosnado(c,44,S5,.3,1.0,.68,.45);baque(c,73,.75);rosnado(c,79,'beast_growl_3.wav',.3,.4,.8,.25)
asa(c,86,1.2,.6);c.por(89,som('bang_03.ogg',tom=.62),.50,.6);c.por(89,luz(1.3,520,1040,[(0,0),(.08,1),(.4,.5),(1,0)]),.50,.8);rugido2(c,90,1.45,1.15,1.04);asa(c,102,.8,.5);asa(c,113,.6,.5);rosnado(c,132,'beast_growl_2.wav',0,.5,.85,.18)
# Attack: rosna (2-12), asas acendem e a joia carrega (20-45), tres rajadas (46, 58, 70) que estouram 6 quadros depois
c=C['Attack']=Clip(110)
rosnado(c,2,SN,4.8,.6,.70,.45);asa(c,16,.9,.6);c.por(20,luz(.87,240,980,[(0,0),(.5,.45),(.95,1),(1,0)]),.55,.4);c.por(18,ruido(.93,300,3200,[(0,0),(.55,.4),(.95,1),(1,0)]),.34,.3);c.por(24,som(SN,0,.7,.60,hi=900,fi=.2,fo=.2),.36,.3)
rajada(c,46,.80,1.06);asa(c,53,.45,.4);rajada(c,58,.88,1.);asa(c,65,.5,.4);rajada(c,70,1.12,.86);c.por(77,luz(.9,620,300,[(0,.8),(.4,.35),(1,0)]),.25,.7);rosnado(c,93,SN,9.6,.42,.75,.20)
# Defense: rosnado curto, asas fecham como manto, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,3,SN,0,.42,.72,.45);asa(c,6,1.0,.42);escudo(c,11)
# Damage: pancada, urro de dor e asas
c=C['Damage']=Clip(33);c.por(0,som('bang_03.ogg',tom=.9,fi=.002),.95,.3);c.por(0,som('metal_hit_03.ogg',tom=.8,fi=.002),.22,.25);c.por(1.5,som(SA,0,.85,.88,fo=.3),.95,.5);asa(c,2,.45,.4);rosnado(c,20,'beast_growl_3.wav',.3,.36,.85,.20)
# Destroy: golpe, urro, cambaleia (22), ultimo rugido com as asas falhando (33), ajoelha (50) e afunda na luz (68-118)
c=C['Destroy']=Clip(118);c.por(0,som('bang_03.ogg',tom=.78,fi=.002),1.,.5);rugido2(c,2,.65,.80,1.06);baque(c,21,.45);c.por(28,luz(.5,700,900,[(0,0),(.2,1),(.45,.2),(.6,.8),(1,0)]),.26,.6);c.por(32,som(SA,10.3,.75,.72,fo=.4),.75,.6);c.por(32,som('monster_roar.wav',.1,.85,1.0,fo=.35),.45,.5);c.por(41,luz(.45,800,170,[(0,1),(.5,.5),(1,0)]),.24,.6)
baque(c,51,1.10);asa(c,50,.6,.4);c.por(56,som('beast_growl_2.wav',0,1.4,.72,fo=1.),.50,.6);c.por(68,ruido(1.55,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],8),.65,.2);c.por(68,luz(1.6,480,130,[(0,0),(.2,.8),(.7,.6),(1,0)]),.30,.7);c.por(74,som('sfx100v2_stones_01.ogg',tom=.55),.26,.3)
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
