# Sons do Des Feral Imp (Idle e Defense_Idle ficam mudos): rosnados e gritos de fera (gravacoes CC0) e eletricidade do chifre (crepitar sintetizado + trovao CC0). uso: python des_feral_imp.py PASTA_FONTES PASTA_SAIDA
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
def grito(c,q,d,g,t=1.):  # fera de porte medio: mais agudo e rasgado que os dragoes
    c.por(q,som(SA,0,d*t,1.18*t,lo=220,fo=d*.35),.95*g,.5);c.por(q,som(SN,0,d*.9,1.05*t,fo=.3),.70*g,.5);c.por(q,som('monster_roar.wav',.1,d*1.5,1.55*t,fo=d*.4),.45*g,.5)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d,t,hi=3200,fi=.10,fo=.25),g,.35)
def garra(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.1),.75*g,.3);c.por(q,som('sfx100v2_stones_02.ogg',tom=1.25),.28*g,.25)
def corpo(c,q,g):c.por(q,som('stomp_01.ogg',tom=.78),.95*g,.4);c.por(q,som('bang_03.ogg',tom=.75,hi=900),.55*g,.4);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.8),.24*g,.3)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def eletrico(d,env,dens=60,lo=1400,hi=9000):  # crepitar: estalos curtos ao acaso sobre um zumbido de 120 Hz
    n=int(d*SR);x=np.zeros(n);k=int(dens*d);pos=(np.sort(rng.random(k))*n).astype(int)
    for p in pos:
        m=int(SR*rng.uniform(.002,.018));b=rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(.3,1.)**2;x[p:p+m]+=b[:max(0,n-p)]
    x=bp(x,lo,hi);x/=np.sqrt((x**2).mean())*4+1e-9;t=np.arange(n)/SR;z=np.sign(np.sin(2*np.pi*118*t))*.5+np.sin(2*np.pi*237*t)*.4;z=bp(z,200,3500)*(.6+.4*rng.random(n//600+1).repeat(600)[:n]);z/=np.sqrt((z**2).mean())*6
    return (x+z)*np.interp(t/d,*zip(*env))
C={}
# Summon: sobe da carta agachado (4-41), assenta (47), ergue e grita (53-72)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.45,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.60,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.6),.28,.3);c.por(22,som('sfx100v2_stones_02.ogg',tom=.65),.24,.3);rosnado(c,16,S5,.3,.9,.95,.50);garra(c,41,.7);corpo(c,46,.45);grito(c,52,.72,1.15);rosnado(c,78,'beast_growl_3.wav',.3,.45,1.2,.25)
# Attack: rosna e arma (3), grita com o chifre carregando (18-40), cabecada (42) e raio (42-55), pe volta (66)
c=C['Attack']=Clip(84)
rosnado(c,2,SN,4.8,.55,.95,.50);grito(c,18,.62,.62,1.05);c.por(15,eletrico(.90,[(0,0),(.5,.45),(.95,1),(1,.2)],70),.70,.3);c.por(16,tom(.86,160,1050,[(0,0),(.6,.5),(.96,1),(1,0)],(1,.5,.35,.2),.015),.34,.4)
garra(c,42,.9);c.por(42,som('bang_06.ogg',tom=.95,fi=.002),.80,.5);c.por(42,som('sfx100v2_thunder_01.ogg',.55,1.35,1.15,fi=.002,fo=.6),.95,.4);c.por(42,eletrico(.50,[(0,1),(.7,.85),(1,0)],150,1200,11000),1.0,.4);c.por(42,tom(.34,1700,190,[(0,1),(.4,.5),(1,0)],(1,.6,.45,.3)),.42,.5);rosnado(c,43,SA,2.0,.5,1.1,.40)
c.por(56,eletrico(.30,[(0,.6),(1,0)],40),.28,.5);garra(c,66,.55);rosnado(c,70,SN,9.6,.38,1.05,.24)
# Defense: rosnado curto, bracos fecham, escudo padrao
c=C['Defense']=Clip(30);rosnado(c,2,SN,0,.42,1.1,.60);garra(c,9,.35);escudo(c,13)
# Damage: pancada e ganido
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.05,fi=.002),.85,.3);c.por(0,som('stomp_01.ogg',tom=1.2,fi=.002),.55,.2);c.por(1.5,som(SA,0,.62,1.32,fo=.25),.95,.5);rosnado(c,20,'beast_growl_3.wav',.3,.38,1.25,.22)
# Destroy: golpe, grito, cambaleia (18), ultimo grito (26), tomba (38-42), chifre apaga, afunda (60-90)
c=C['Destroy']=Clip(90);c.por(0,som('bang_03.ogg',tom=.85,fi=.002),1.,.5);grito(c,1.5,.55,.95,1.05);garra(c,17,.5);c.por(25,som(SA,10.3,.52,1.0,fo=.3),.75,.6);garra(c,38,.8);corpo(c,41,1.15);c.por(47,som('beast_growl_2.wav',0,1.2,1.05,fo=.8),.50,.6);c.por(40,eletrico(.35,[(0,.7),(1,0)],45),.25,.4)
c.por(60,ruido(1.0,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.62,.2);c.por(63,som('sfx100v2_stones_01.ogg',tom=.6),.28,.3);c.por(73,som('sfx100v2_stones_02.ogg',tom=.6),.24,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.6,Summon=1.6,Attack=1.,Defense=1.,Damage=1.)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
