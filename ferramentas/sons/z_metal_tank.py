# Sons dos 5 clipes de acao do Z-Metal Tank (Idle e Defense_Idle ficam mudos): motor de tanque, servos, metal pesado, paineis e canhoes de energia (gravacoes CC0; motor, eletricidade e escudo sintetizados). uso: python z_metal_tank.py PASTA_FONTES PASTA_SAIDA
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
def eletrico(d,env,dens=60,lo=1400,hi=9000):  # crepitar: estalos curtos ao acaso sobre um zumbido de 120 Hz
    n=int(d*SR);x=np.zeros(n);k=int(dens*d);pos=(np.sort(rng.random(k))*n).astype(int)
    for p in pos:
        m=int(SR*rng.uniform(.002,.018));b=rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(.3,1.)**2;x[p:p+m]+=b[:max(0,n-p)]
    x=bp(x,lo,hi);x/=np.sqrt((x**2).mean())*4+1e-9;t=np.arange(n)/SR;z=np.sign(np.sin(2*np.pi*118*t))*.5+np.sin(2*np.pi*237*t)*.4;z=bp(z,200,3500)*(.6+.4*rng.random(n//600+1).repeat(600)[:n]);z/=np.sqrt((z**2).mean())*6
    return (x+z)*np.interp(t/d,*zip(*env))
def motor(c,q,d,f0,f1,g,env=((0,0),(.15,1),(.8,.9),(1,0))):  # motor do tanque: ronco grave que pulsa
    c.por(q,tom(d,f0,f1,list(env),(1,.9,.8,.6,.5,.4,.3,.25),.012),.42*g,.15);c.por(q,ruido(d,90,900,list(env),f0*.35),.42*g,.15)
def garras(c,q,g,t=1.):  # garras de metal batendo no chao
    c.por(q,som('stomp_01.ogg',tom=.85*t,fi=.002),.8*g,.35);c.por(q,som('metal_slam_01.ogg',tom=.8*t,fi=.002),.6*g,.4);c.por(q+.5,som('metal_hit_03.ogg',tom=.75*t,fi=.002),.3*g,.4)
C={}
# Summon: motor liga e o tanque sobe (0-40), assenta (43), empina (46-56), bate as garras (62), hastes sobem e travam (73)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.35,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.50,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.6),.26,.3);motor(c,1,1.6,48,92,1.1);motor(c,44,1.45,84,62,.7,((0,0),(.1,1),(.6,.6),(1,0)))
for q,g in((14,.35),(27,.42)):c.por(q,som('metal_sheet_03.ogg',tom=.7),.33*g,.4)
trava(c,42,.7,.85);servo(c,47,.32,170,300,.8);garras(c,61.5,1.1);servo(c,63,.28,200,330,.7);trava(c,73,.45,1.15)
# Attack: paineis abrem (6-14), canhoes sobem e miram (15-24), cano estica (28), carga (29-42), duas salvas (42 e 56), recolhe (67-84), paineis fecham (91-93)
c=C['Attack']=Clip(104)
def salva(q,g,t=1.):
    c.por(q,som('cannon_02.ogg',tom=t,fi=.002),1.*g,.5);c.por(q+.6,som('bang_06.ogg',tom=.8*t,fi=.002),.75*g,.5);c.por(q,tom(.34,1500,170,[(0,1),(.5,.5),(1,0)],(1,.5,.35,.2)),.50*g,.5);c.por(q+2,som('metal_slam_01.ogg',tom=.75,fi=.002),.45*g,.4)
c.por(5.5,ruido(.22,1800,7000,[(0,0),(.08,1),(1,0)]),.40,.35);trava(c,6,.35,1.25);servo(c,7,.24,180,330,.8);trava(c,13,.60,.95);trava(c,15,.45,1.0)
servo(c,15,.30,150,290,.9);trava(c,23,.55,1.05);servo(c,24.5,.12,300,420,.6);trava(c,27.5,1.,.95);trava(c,29.5,.7,1.05);motor(c,3,1.3,60,92,.45)
c.por(29,som('overloading.wav',2.35,.95,tom=1.95,lo=120,fi=.10,fo=.03),.60,.3);c.por(29,tom(.44,240,1200,[(0,0),(.6,.6),(.97,1),(1,0)],(1,.4,.3,.15),.01),.42,.4)
c.por(42,som('doomsday_laser_cannon_short.wav',1.98,.55,tom=1.15,fi=.002,fo=.25),.95,.4);salva(42,1.);c.por(50,tom(.20,420,1100,[(0,0),(.95,1),(1,0)],(1,.4,.3),.01),.30,.3);c.por(56,som('doomsday_laser_cannon_short.wav',1.98,.75,tom=1.08,fi=.002,fo=.35),.95,.4);salva(56,1.05,.94)
trava(c,71,.40,1.15);servo(c,72,.36,300,160,.7);servo(c,83,.26,320,190,.6);trava(c,90.5,.75,.9);trava(c,92.5,.65,1.)
# Defense: garras sobem (0-6) e fincam (12), hastes deitam, escudo padrao
c=C['Defense']=Clip(30);servo(c,1,.34,300,180,.85);garras(c,11.5,.85);trava(c,13,.4,1.1);escudo(c,13)
# Damage: pancada na lataria, curto, garras voltam ao chao (14)
c=C['Damage']=Clip(34);pancada(c,0,1.1,.9);curto(c,2,.7);motor(c,3,.75,95,58,.5);garras(c,14,.65,.95);c.por(16,som('metal_sheet_03.ogg',tom=.8),.18,.4)
# Destroy: golpe, solavancos (10, 20), motor morre, corpo despenca (30), curto (40), afunda (53-92)
c=C['Destroy']=Clip(92);pancada(c,0,1.15,.85);curto(c,2,.9);garras(c,10,.6);motor(c,3,.95,100,30,.9);curto(c,15,.9);garras(c,20,.45,.9)
c.por(9,som('MachinePowerOff.ogg',.1,tom=.85),.70,.35);pancada(c,30,1.05,.7);c.por(30,som('stomp_01.ogg',tom=.7),.8,.4);servo(c,31,.28,200,80,.6);curto(c,40,.8)
c.por(53,ruido(1.25,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.6,.2);c.por(55,som('metal_falling_01.ogg',tom=1.3,fo=.4),.2,.5);c.por(58,som('sfx100v2_stones_01.ogg',tom=.6),.28,.3);c.por(70,som('sfx100v2_stones_02.ogg',tom=.6),.24,.3)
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
