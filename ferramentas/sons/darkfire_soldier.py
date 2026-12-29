# Sons do Darkfire Soldier (Idle e Defense_Idle ficam mudos): voz, cimitarra e passos (gravacoes livres de fontes/, ver LICENCAS.md); fogo, explosao e escudo sintetizados. uso: python darkfire_soldier.py PASTA_FONTES PASTA_SAIDA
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
def placas(c,q,g,t=1.):c.por(q,som('armor-light.wav',tom=t),.45*g,.25)
def tombo(c,q,g):c.por(q,som('stomp_01.ogg',tom=.75),1.*g,.4);c.por(q,som('bang_06.ogg',tom=.7,hi=1200,fi=.002),.5*g,.4);placas(c,q+1,.9*g,.8)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def sino(f,d=1.4,b=2.4):  # brilho do metal: sino
    t=np.arange(int(d*SR))/SR;return .22*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b*(1+.7*i)) for i,(r,a) in enumerate(((1,1),(2.01,.55),(2.98,.42),(4.23,.25),(5.41,.16))))*np.minimum(1,t/.002)
def fogo(d,env,estalo=45,lo=90,hi=5200):  # labareda: sopro grave que ondula + estalos soltos
    n=int(d*SR);on=bp(rng.normal(size=n),None,9,1);on/=abs(on).max();x=bp(rng.normal(size=n),lo,700)*1.5;x/=np.sqrt((x**2).mean());y=bp(rng.normal(size=n),500,hi);y/=np.sqrt((y**2).mean());x=(x+.62*y)*(.72+.45*on);k=int(estalo*d)
    for p in (rng.random(k)*n).astype(int):m=int(SR*rng.uniform(.001,.008));b=rng.normal(size=m)*np.exp(-np.arange(m)/m*5)*rng.uniform(1.,5.);x[p:p+m]+=b[:max(0,n-p)]
    return x/(np.sqrt((x**2).mean())*4)*np.interp(np.arange(n)/SR/d,*zip(*env))
def passo(c,q,g,t=1.):c.por(q,som('stomp_01.ogg',tom=1.3*t),.62*g,.3)   # pe descalco em chamas: baque com um sopro de fogo
def pisa(c,q,g,t=1.):passo(c,q,g,t);c.por(q,fogo(.28,[(0,0),(.1,1),(1,0)],40),.20*g,.2)
def voz(c,q,n,a,d,t,g,rev=.35,**k):c.por(q,som(f'giant{n}.wav',a,d,t,fi=.01,fo=min(.25,(d or 1)*.35),**k),g,rev)   # homem: um pouco mais aguda que a do gigante
def explosao(c,q,g):   # estalo, corpo grave que cai, bola de fogo que abre e apaga
    c.por(q,ruido(.07,700,8000,[(0,0),(.03,1),(.3,.4),(1,0)]),.9*g,.6);c.por(q,som('cannon_02.ogg',tom=.80,fi=.001),.95*g,.5);c.por(q,som('bang_03.ogg',tom=.62,fi=.001),.75*g,.6);c.por(q,tom(.7,95,34,[(0,0),(.02,1),(.4,.5),(1,0)],(1,.5,.25)),.9*g,.3);c.por(q,fogo(1.15,[(0,.4),(.05,1),(.35,.6),(1,0)],80),.75*g,.4)
C={}
# Summon: sobe da carta em chamas (4-40), assenta (40, 45), ergue a cimitarra (51), desce no talho (59), pose da carta (62), volta (80)
c=C['Summon']=Clip(92)
c.por(2,fogo(1.45,[(0,0),(.35,.7),(.85,1),(1,0)],35),.50,.3);c.por(2,ruido(1.4,55,330,[(0,0),(.3,.8),(.85,1),(1,0)],9),.45,.2);c.por(8,som('sfx100v2_stones_01.ogg',tom=.75),.18,.3)
pisa(c,40,1.);passo(c,45,.45,1.1);c.por(46,som('sword-unsheathe.wav',tom=1.05),.45,.5);aco(c,50.5,'swing.wav',.95,.55,.3);voz(c,53,4,0,.40,1.15,.40)
aco(c,59,'swing.wav',.85,1.10,.35);aco(c,59,'sword.8.ogg',1.05,.50,.6);voz(c,58,2,0,.60,1.18,.85);c.por(59,fogo(.55,[(0,0),(.08,1),(.4,.5),(1,0)],60),.45,.3);c.por(62,sino(1320,1.2,2.8),.18,.8);passo(c,62,.4);placas(c,80,.25,1.05)
# Attack: agacha e arma (7-23) com a lamina pegando fogo, passo (35) e corte (34-35), arco de fogo voa (36-43), explode no alvo (43), volta (60-76)
c=C['Attack']=Clip(88)
passo(c,15,.35,1.1);aco(c,16,'swing.wav',.75,.35,.3);c.por(8,fogo(.90,[(0,0),(.5,.45),(1,1)],55),.55,.25);c.por(10,ruido(.80,300,2600,[(0,0),(.7,.6),(1,1)]),.28,.3);voz(c,18,4,0,.40,1.10,.35)
voz(c,32,2,0,.80,1.15,1.0);aco(c,34,'swing.wav',1.05,1.15,.25);aco(c,34.5,'swing.wav',.70,1.05,.3);aco(c,35,'sword.8.ogg',1.10,.50,.4);pisa(c,35,.9)
c.por(35.5,fogo(.40,[(0,.3),(.15,.9),(.8,1),(1,0)],60),.85,.3);c.por(36,ruido(.30,250,3200,[(0,.2),(.6,1),(1,.1)],14),.55,.3);explosao(c,43,1.05)
c.por(56,fogo(.75,[(0,.4),(.4,.6),(1,0)],45),.22,.3);passo(c,68,.45);passo(c,76,.32,1.1);placas(c,62,.25,1.05)
# Defense: dois passos (10 e 16), cimitarra atravessada (14), escudo padrao
c=C['Defense']=Clip(30);voz(c,1,4,0,.40,1.20,.35);passo(c,10,.5);passo(c,16,.6,.95);aco(c,14,'sword.8.ogg',1.10,.40,.4);escudo(c,12)
# Damage: pancada no peito, gemido, passo para tras (8) e volta (27)
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.05,fi=.002),.85,.25);c.por(0,som('metal_hit_03.ogg',tom=1.05,fi=.002),.22,.25);voz(c,1,5,0,.70,1.18,1.0,.3);c.por(1,fogo(.35,[(0,0),(.1,1),(1,0)],60),.25,.2);passo(c,8,.65);placas(c,16,.25);passo(c,27,.40,1.1)
# Destroy: golpe, passo para tras (9), grito (13), cai de joelho (31), tomba (48), a cimitarra bate (49), o fogo apaga e ele afunda (62-90)
c=C['Destroy']=Clip(92);c.por(0,som('bang_03.ogg',tom=.90,fi=.002),.95,.4);c.por(0,som('metal_hit_03.ogg',tom=.9,fi=.002),.25,.3);voz(c,1,5,0,.50,1.12,.80);passo(c,9,.6)
voz(c,14,2,0,.90,1.02,.95,.5);passo(c,30,.95,.9);placas(c,31,.45,.95);voz(c,33,4,0,.50,1.0,.45,.4);tombo(c,48,1.);c.por(49,som('metal_falling_01.ogg',tom=1.05,fo=.5),.45,.5);c.por(49,som('metal-ringing.wav',tom=.9),.20,.7)
c.por(50,fogo(1.25,[(0,.7),(.4,.55),(1,0)],30),.42,.4);c.por(62,ruido(.98,55,380,[(0,0),(.25,1),(.75,.8),(1,0)],8),.50,.2);c.por(67,som('sfx100v2_stones_01.ogg',tom=.7),.20,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.6,Summon=1.4,Attack=1.2,Defense=1.,Damage=1.)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
