# Sons do Thunder Dragon (Idle e Defense_Idle ficam mudos): rugidos e asas (gravacoes CC0), trovao (CC0) e crepitar eletrico sintetizado. uso: python thunder_dragon.py PASTA_FONTES PASTA_SAIDA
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
def rugido2(c,q,d,g,t=1.):  # dragao de porte medio: mais claro que o Chaos Emperor, mais aspero que o Blue-Eyes
    c.por(q,som('monster_roar.wav',.1,d*1.2,1.14*t,fo=d*.45),.95*g,.55);c.por(q,som(SN,0,d*.9,.78*t,fo=.4),.75*g,.6);c.por(q+1,som(SA,0,d*.7,.96*t,lo=420,fo=.4),.45*g,.6)
def trovao(c,q,g,t=1.,d=1.6):c.por(q,som('sfx100v2_thunder_01.ogg',.55,d,t,fi=.002,fo=.7),.95*g,.45);c.por(q,som('bang_06.ogg',tom=.9*t,fi=.002),.75*g,.5);c.por(q,ruido(.10,900,9000,[(0,1),(1,0)]),.8*g,.4)
def eletrico(d,env,dens=60,lo=1400,hi=9000):  # crepitar: estalos curtos ao acaso sobre um zumbido de 120 Hz
    n=int(d*SR);x=np.zeros(n);k=int(dens*d);pos=(np.sort(rng.random(k))*n).astype(int)
    for p in pos:
        m=int(SR*rng.uniform(.002,.018));b=rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(.3,1.)**2;x[p:p+m]+=b[:max(0,n-p)]
    x=bp(x,lo,hi);x/=np.sqrt((x**2).mean())*4+1e-9;t=np.arange(n)/SR;z=np.sign(np.sin(2*np.pi*118*t))*.5+np.sin(2*np.pi*237*t)*.4;z=bp(z,200,3500)*(.6+.4*rng.random(n//600+1).repeat(600)[:n]);z/=np.sqrt((z**2).mean())*6
    return (x+z)*np.interp(t/d,*zip(*env))
C={}
# Summon: sobe em espiral de dentro da carta (0-40), assenta (47), abre as asas e ruge (54-76)
c=C['Summon']=Clip(92)
c.por(1,ruido(1.35,40,280,[(0,0),(.3,.8),(.85,1),(1,0)],9),.70,.2);c.por(5,som('sfx100v2_stones_01.ogg',tom=.6),.26,.3);c.por(8,ruido(1.15,250,1500,[(0,0),(.5,.7),(.85,1),(1,0)],3),.42,.3);rosnado(c,16,S5,.3,.95,.78,.48);asa(c,40,.60,.45);asa(c,49,1.10,.55);rugido2(c,53,.98,1.20);asa(c,61,.75,.45);asa(c,70,.65,.5);rosnado(c,80,'beast_growl_3.wav',.3,.38,.95,.20)
# Attack: rosna e arma (2), carga eletrica entre os chifres e na boca (12-37), raio (38-74) com estouro no alvo (41) e reforco (56), apaga (79)
c=C['Attack']=Clip(94)
rosnado(c,2,SN,4.8,.55,.80,.45);asa(c,11,.8,.6);c.por(12,eletrico(.87,[(0,0),(.5,.40),(.95,1),(1,.2)],70),.62,.3);c.por(13,tom(.83,140,980,[(0,0),(.6,.5),(.96,1),(1,0)],(1,.5,.35,.2),.015),.32,.4);c.por(18,som(SN,0,.62,.62,hi=1200,fi=.2,fo=.15),.40,.3)
trovao(c,38,1.05,1.05,1.7);rugido2(c,37,1.05,.55);c.por(38,eletrico(1.22,[(0,1),(.12,.75),(.5,.8),(.55,1),(.92,.75),(1,0)],150,1100,10500),.95,.4);c.por(38,tom(.42,1600,170,[(0,1),(.4,.5),(1,0)],(1,.6,.45,.3)),.40,.5);c.por(39,ruido(1.2,38,170,[(0,0),(.05,1),(.88,.9),(1,0)],11),.60)
c.por(41,som('bang_03.ogg',tom=.65,fi=.002),.85,.6);trovao(c,56,.55,.85,1.2);asa(c,54,.45);asa(c,64,.45);c.por(75,eletrico(.28,[(0,.7),(1,0)],45),.30,.5);asa(c,80,.55,.45);rosnado(c,82,SN,9.6,.36,.85,.20)
# Defense: rosnado curto, asas fecham como manto, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,3,SN,0,.42,.82,.45);asa(c,6,1.0,.42);escudo(c,11)
# Damage: pancada, faiscas, urro de dor e asas
c=C['Damage']=Clip(34);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.95,.3);c.por(0,eletrico(.30,[(0,.9),(1,0)],60),.28,.3);c.por(1.5,som(SA,0,.80,.98,fo=.3),.95,.5);asa(c,2,.45,.4);asa(c,14,.40,.4);rosnado(c,21,'beast_growl_3.wav',.3,.38,.95,.18)
# Destroy: golpe, urro, cambaleia (20), ultimo rugido (30), despenca na carta (45-49) e afunda (56-96)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.82,fi=.002),1.,.5);c.por(0,eletrico(.32,[(0,.9),(1,0)],60),.28,.3);rugido2(c,2,.58,.80,1.08);asa(c,17,.55,.45);c.por(29,som(SA,10.3,.60,.82,fo=.35),.75,.6);c.por(29,som('monster_roar.wav',.1,.75,1.06,fo=.3),.50,.5);asa(c,37,.6,.4);baque(c,45,1.10);c.por(48,som('stomp_01.ogg',tom=1.05),.40,.35);c.por(51,som('beast_growl_2.wav',0,1.25,.82,fo=.9),.50,.6)
c.por(57,ruido(1.27,40,280,[(0,0),(.25,1),(.75,.8),(1,0)],8),.65,.2);c.por(61,som('sfx100v2_stones_01.ogg',tom=.6),.28,.3);c.por(76,som('sfx100v2_stones_02.ogg',tom=.6),.22,.3)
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
