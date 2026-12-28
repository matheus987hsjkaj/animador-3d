# Sons do Kaiser Sea Horse (Idle e Defense_Idle ficam mudos): armadura, lanca, voz de guerreiro (gravacoes CC0) e jato de agua e luz (sintetizado). uso: python kaiser_sea_horse.py PASTA_FONTES PASTA_SAIDA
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
def agua(d,f0,f1,env,q=.5):  # jato de agua: ruido em faixa que desliza + borbulhas
    n=int(d*SR);t=np.arange(n)/SR;out=np.zeros(n);w=int(.05*SR);jan=np.hanning(2*w)
    for i in range(0,n,w):
        f=f0*(f1/f0)**(i/n);b=bp(rng.normal(size=2*w),f*(1-q),min(f*(1+q),18000))*jan;e=min(2*w,n-i);out[i:i+e]+=b[:e]
    out/=np.sqrt((out**2).mean())*4
    for _ in range(int(26*d)):
        p=int(rng.random()*n);m=int(SR*rng.uniform(.02,.06));f=rng.uniform(350,1500);a=np.arange(m)/SR;b=np.sin(2*np.pi*(f*a+f*6*a*a))*np.exp(-a*70)*.22*rng.random();out[p:p+m]+=b[:n-p]
    return out*np.interp(t/d,*zip(*env))
C={}
# Summon: sobe da carta (4-41), assenta (47), vira a guarda (55) e aponta a lanca (62)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.45,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.55,.2);c.por(4,agua(1.4,300,900,[(0,0),(.4,.6),(.85,1),(1,0)]),.30,.4);c.por(6,som('sfx100v2_stones_01.ogg',tom=.6),.24,.3)
for q,g,t in((12,.45,.9),(22,.6,1.),(32,.65,.93)):placas(c,q,g,t)
passo(c,41,.9,1);passo(c,46,.6,3);placas(c,53,.6);aco(c,60,'swing.wav',.75,.6,.3);aco(c,61,'sword.1.ogg',.9,.75,.5);c.por(62,som('metal-ringing.wav',tom=1.1),.24,.8);voz(c,60,'giant4.wav',1.0,.5);placas(c,79,.35,1.1)
# Attack: puxa a lanca (3-18), energia corre na haste (12-31), avanca e estoca (32), jato de agua e luz (32-47), pe volta (58)
c=C['Attack']=Clip(78)
placas(c,3,.6);c.por(8,som('sword-unsheathe.wav',tom=.8),.35,.5);c.por(12,tom(.66,180,900,[(0,0),(.6,.55),(.96,1),(1,0)],(1,.4,.3,.15),.01),.34,.4);c.por(12,agua(.66,500,2600,[(0,0),(.7,.6),(.97,1),(1,0)]),.42,.3)
voz(c,25,'giant2.wav',1.1,.62);aco(c,31,'sword.8.ogg',.8,.9,.5);aco(c,31,'swing.wav',.6,.7,.3);passo(c,32,1.,1)
c.por(32,som('bang_03.ogg',tom=.85,hi=2400,fi=.002),.70,.5);c.por(32,tom(.45,1500,260,[(0,1),(.4,.5),(1,0)],(1,.5,.3,.2)),.36,.6);c.por(32,agua(.85,3800,700,[(0,1),(.25,.9),(.6,.45),(1,0)],.6),1.05,.5);c.por(32,ruido(.5,70,420,[(0,1),(.4,.6),(1,0)]),.55,.3);c.por(42,agua(.8,900,450,[(0,0),(.15,.5),(1,0)]),.30,.6)
placas(c,50,.55);passo(c,58,.6,2);placas(c,68,.3,1.1)
# Defense: dois passos (9 e 15), escudo padrao
c=C['Defense']=Clip(30);placas(c,2,.7);passo(c,9,.55,2);passo(c,15,.6,3);c.por(12,som('metal_hit_03.ogg',tom=.85),.32,.4);escudo(c,13)
# Damage: pancada na armadura, gemido, passo para tras (8) e volta (27)
c=C['Damage']=Clip(36);c.por(0,som('sword_clash.1.ogg',.13,tom=.85,fi=.002),.78,.5);c.por(0,som('metal_slam_01.ogg',.04,fi=.002),.72,.3);c.por(0,som('bang_03.ogg',tom=1.,hi=2000),.45,.2);voz(c,2,'giant1.wav',.95,.8);passo(c,8,.7,3);placas(c,17,.4);passo(c,27,.35,4)
# Destroy: golpe, passo (10), joelho (28), tomba de frente (45), lanca bate na carta (46), afunda (60-90)
c=C['Destroy']=Clip(90);c.por(0,som('sword_clash.1.ogg',.13,tom=.72,fi=.002),.80,.6);c.por(0,som('metal_slam_01.ogg',.04,tom=.85,fi=.002),.80,.4);c.por(0,som('bang_03.ogg',tom=.9),.55,.4);voz(c,2,'giant5.wav',.92,.8)
passo(c,10,.7,1);passo(c,28,.75,2);placas(c,29,.6,.9);voz(c,34,'giant2.wav',.82,.5);tombo(c,45,1.15);c.por(46.5,som('metal_falling_01.ogg',tom=1.15,fo=.5),.42,.5);c.por(47,som('sword_clash.4.ogg',tom=.65),.40,.6)
c.por(60,ruido(1.0,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.60,.2);c.por(61,agua(.95,800,280,[(0,0),(.3,1),(1,0)]),.34,.4);c.por(64,som('sfx100v2_stones_01.ogg',tom=.6),.26,.3);c.por(74,som('sfx100v2_stones_02.ogg',tom=.6),.22,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.2,Summon=1.3,Attack=.9,Defense=1.,Damage=.8)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
