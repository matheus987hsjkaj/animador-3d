# Sons dos 5 clipes de acao (Idle e Defense_Idle ficam mudos): aco, armadura e voz de guerreiro (gravacoes CC0). So o escudo e sintetizado. uso: python blade_knight.py PASTA_FONTES PASTA_SAIDA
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
PICO={'sword.1.ogg':.31,'sword.8.ogg':.23,'sword_clash.1.ogg':.17,'swing.wav':.06}
def aco(c,q,n,t,g,rev=.4,**k):c.por(q-PICO.get(n,0)/t*30,som(n,tom=t,**k),g,rev)  # q = quadro do pico
def passo(c,q,g,i=1):c.por(q,som(f'step_metal_{i}.ogg',tom=.85),.8*g,.3);c.por(q,som('stomp_01.ogg',tom=1.15),.45*g,.3);c.por(q+1,som('chainmail2.wav',tom=.95),.30*g,.25)
def placas(c,q,g,t=1.):c.por(q,som('armor-light.wav',tom=t),.55*g,.25);c.por(q+1,som('chainmail1.wav',tom=t),.40*g,.25)
def voz(c,q,n,t,g):c.por(q,som(n,tom=t,lo=110,hi=3200),g,.35)  # voz abafada pelo elmo
def tombo(c,q,g):c.por(q,som('metal_slam_01.ogg',tom=.85),.85*g,.5);c.por(q,som('stomp_01.ogg',tom=.9),.75*g,.4);c.por(q+1,som('metal_sheet_03.ogg',tom=.8),.28*g,.4);placas(c,q+1,.8*g,.85)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta (pedra e armadura), saudacao com a espada (44-57), gira e abre a guarda (57-64)
c=C['Summon']=Clip(90)
c.por(2,ruido(1.45,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.60,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.6),.30,.3);c.por(20,som('sfx100v2_stones_02.ogg',tom=.65),.24,.3)
for q,g,t in((10,.45,.9),(20,.6,1.),(30,.65,.93)):placas(c,q,g,t)
passo(c,41,.85,1);c.por(45,som('sword-unsheathe3.wav',tom=.8),.55,.7);c.por(50,som('metal-ringing.wav',tom=1.25),.22,.8)
placas(c,56,.6);aco(c,61,'sword.1.ogg',1.,.85,.5);c.por(61,som('swing.wav',tom=.9),.4,.2);passo(c,64,1.,2);voz(c,61,'giant4.wav',1.15,.42);placas(c,80,.35,1.1)
# Attack: arma o golpe (9-21), corte (23-31), pe da frente cai em 28, volta a guarda (42-60)
c=C['Attack']=Clip(68)
placas(c,3,.6);c.por(9,som('sword-unsheathe.wav',tom=.9),.42,.5);passo(c,20,.4,3);voz(c,20,'giant2.wav',1.2,.62)
aco(c,28,'sword.8.ogg',.85,1.1,.5);aco(c,27,'sword.1.ogg',.8,.7,.5);aco(c,27,'swing.wav',.7,.6,.3);passo(c,28,1.,1);c.por(30,som('sword_clash.4.ogg',tom=.75),.62,.7);c.por(30,som('bang_03.ogg',tom=.9,hi=1500),.45,.4)
placas(c,43,.6);passo(c,53,.5,2);passo(c,59,.45,4)
# Defense: fecha a guarda e o escudo padrao cresce (metade do tamanho no quadro 13)
c=C['Defense']=Clip(30);placas(c,2,.8);passo(c,9,.6,2);c.por(12,som('metal_hit_03.ogg',tom=.9),.35,.4);escudo(c,13)
# Damage: pancada na armadura, gemido, passo para tras em 8
c=C['Damage']=Clip(36);c.por(0,som('sword_clash.1.ogg',.13,tom=.9,fi=.002),.80,.5);c.por(0,som('metal_slam_01.ogg',.04,fi=.002),.70,.3);c.por(0,som('bang_03.ogg',tom=1.05,hi=2000),.45,.2);voz(c,2,'giant1.wav',1.05,.75);passo(c,8,.7,3);placas(c,17,.4);passo(c,26,.3,4)
# Destroy: golpe final, cambaleia (14), crava a espada (24), joelho no chao (29), afunda na carta (52-88)
c=C['Destroy']=Clip(90);c.por(0,som('sword_clash.1.ogg',.13,tom=.75,fi=.002),.80,.6);c.por(0,som('metal_slam_01.ogg',.04,tom=.85,fi=.002),.80,.4);c.por(0,som('bang_03.ogg',tom=.9),.55,.4);voz(c,2,'giant5.wav',1.,.75)
passo(c,14,.7,1);c.por(24,som('sword_clash.4.ogg',tom=.7),.42,.6);tombo(c,28,1.05);voz(c,36,'giant2.wav',.9,.45);placas(c,46,.35,.85)
c.por(52,ruido(1.25,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.62,.2);c.por(54,som('metal_falling_01.ogg',tom=1.4,fo=.4),.20,.5);c.por(58,som('sfx100v2_stones_01.ogg',tom=.6),.28,.3);c.por(68,som('sfx100v2_stones_02.ogg',tom=.6),.24,.3)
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
