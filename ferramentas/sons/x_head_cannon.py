# Sons dos 5 clipes de acao (Idle e Defense_Idle ficam mudos): maquina flutuante, servos, metal pesado e canhao de energia (gravacoes CC0; zumbido, motor e escudo sintetizados). uso: python x_head_cannon.py PASTA_FONTES PASTA_SAIDA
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
def servo(c,q,d,f0,f1,g):  # motor das juntas: zumbido que desliza + guincho gravado
    c.por(q,tom(d,f0,f1,[(0,0),(.08,1),(.88,.9),(1,0)],(1,.7,.55,.4,.3,.25),.004),.42*g,.25);c.por(q,ruido(d,900,4200,[(0,0),(.1,1),(.85,.8),(1,0)],38),.14*g,.2);c.por(q,som('roboticsqueeze.flac',tom=.5,hi=4500),.16*g,.3)
def trava(c,q,g,t=1.):c.por(q,som('metal_slam_01.ogg',tom=t,fi=.002),.6*g,.35);c.por(q,som('step_metal_2.ogg',tom=.8*t,fi=.002),.45*g,.3)
def pancada(c,q,g,t=1.):c.por(q,som('metal_slam_01.ogg',.04,tom=.8*t,fi=.002),.9*g,.5);c.por(q,som('metal_hit_03.ogg',tom=.7*t,fi=.002),.55*g,.5);c.por(q,som('bang_03.ogg',tom=t,hi=2200),.5*g,.3)
def zum(c,q,d,f0,f1,g,env=((0,0),(.15,1),(.8,.9),(1,0))):c.por(q,tom(d,f0,f1,list(env),(1,.8,.5,.4,.3),.006),.40*g,.2)  # sustentacao
def curto(c,q,g):  # curto-circuito
    x=ruido(.32,1500,8000,[(0,1),(.2,.5),(.5,.8),(1,0)]);n=len(x)//24+1;x=x*np.repeat(rng.random(24)>.45,n)[:len(x)];c.por(q,x,.5*g,.3)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta (0-43) com a sustentacao ligando, abre os bracos (51-59), baixa os canhoes e trava (59-71)
c=C['Summon']=Clip(90)
c.por(2,ruido(1.4,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.55,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.6),.26,.3);zum(c,2,1.75,70,165,1.1);zum(c,46,1.4,165,150,.55,((0,0),(.2,1),(.5,.6),(1,0)))
for q,g in((14,.35),(26,.45),(37,.4)):c.por(q,som('metal_sheet_03.ogg',tom=.7),.35*g,.4)
trava(c,43,.8,.85);servo(c,51,.30,190,330,.9);servo(c,60,.24,340,200,1.);trava(c,66,1.1,.95);trava(c,71,.8,1.1);c.por(72,som('metal-ringing.wav',tom=.9),.10,.6)
# Attack: canhoes sobem (0-10), descem e travam a mira (10-22), carga (24-40), disparo duplo (40), coice, volta (56-78)
c=C['Attack']=Clip(80)
servo(c,1,.30,180,320,.8);servo(c,11,.33,330,170,1.);trava(c,22,.95,.95)
c.por(23,som('overloading.wav',2.35,.95,tom=1.6,lo=120,fi=.15,fo=.03),.62,.3);c.por(24,tom(.55,220,1150,[(0,0),(.6,.6),(.97,1),(1,0)],(1,.4,.3,.15),.01),.42,.4)
c.por(40,som('doomsday_laser_cannon_short.wav',1.98,1.25,tom=1.05,fi=.002,fo=.5),1.15,.4);c.por(40,som('cannon_02.ogg',fi=.002),1.,.5);c.por(40.6,som('bang_06.ogg',tom=.8,fi=.002),.75,.5);c.por(40,tom(.38,1500,170,[(0,1),(.5,.5),(1,0)],(1,.5,.35,.2)),.55,.5);c.por(42,som('metal_slam_01.ogg',tom=.75),.5,.4)
servo(c,52,.36,170,290,.6);trava(c,68,.55,1.1)
# Defense: canhoes na vertical, bracos fecham (4-13), escudo padrao
c=C['Defense']=Clip(30);servo(c,1,.34,200,340,.85);trava(c,12,.85,.9);escudo(c,13)
# Damage: pancada na lataria, curto, bracos balancam
c=C['Damage']=Clip(34);pancada(c,0,1.1);curto(c,2,.8);servo(c,8,.35,300,150,.6);c.por(16,som('metal_sheet_03.ogg',tom=.8),.2,.4);trava(c,25,.35,1.1)
# Destroy: golpe, falhas (9-19), motores morrem, bola bate na carta (26), tomba (35), afunda (56-90)
c=C['Destroy']=Clip(90);pancada(c,0,1.15,.9);curto(c,2,.9);zum(c,3,.7,160,120,.8);curto(c,13,.9);curto(c,18,.5)
c.por(8,som('MachinePowerOff.ogg',.1,tom=.95),.75,.35);pancada(c,26,1.05,.75);c.por(26,som('stomp_01.ogg',tom=.8),.8,.4);servo(c,28,.25,220,90,.7);trava(c,35,1.,.75);curto(c,39,.8)
c.por(56,ruido(1.1,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.6,.2);c.por(57,som('metal_falling_01.ogg',tom=1.3,fo=.4),.2,.5);c.por(60,som('sfx100v2_stones_01.ogg',tom=.6),.28,.3);c.por(70,som('sfx100v2_stones_02.ogg',tom=.6),.24,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.2,Summon=1.2,Attack=.8,Defense=1.,Damage=.8)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
