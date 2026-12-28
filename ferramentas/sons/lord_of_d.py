# Sons do Lord of D. / Senhor dos Dragoes (Idle e Defense_Idle ficam mudos): ossos, capa e voz (gravacoes CC0), energia negra e a flauta (sintetizadas, melodia propria). uso: python lord_of_d.py PASTA_FONTES PASTA_SAIDA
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
def capa(c,q,g,d=.6):c.por(q,ruido(d,120,1100,[(0,0),(.35,1),(.6,.45),(1,0)]),.70*g,.25);c.por(q,som('dragonflap.wav',0,.7,1.35),.30*g,.2)
def negra(d,f0,f1,env,tr=11):  # energia negra: zumbido grave desafinado + chiado que treme
    n=int(d*SR);t=np.arange(n)/SR;f=f0*(f1/f0)**(t/d);p=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(p*k*(1+dt))/k for k,dt in((1,0),(1,.012),(2,-.007),(3,.01),(5,.004)))*.16;x+=.55*ruido(d,700,5200,None,tr)
    return x*np.interp(t/d,*zip(*env))
def flauta(notas,vib=.007):  # notas: (quadro, duracao em quadros, midi). madeira: poucos harmonicos, sopro afinado e ataque com chiado
    q0=notas[0][0];n=int((notas[-1][0]+notas[-1][1]-q0+6)/30*SR);t=np.arange(n)/SR;f=np.zeros(n);e=np.zeros(n);ch=np.zeros(n)
    for q,d,m in notas:
        i,j=int((q-q0)/30*SR),int((q-q0+d)/30*SR);k=min(j,n);u=np.arange(k-i)/SR;D=(j-i)/SR;f[i:]=440*2**((m-69)/12);v=np.interp(u,[0,.035,.12,max(D-.06,.13),max(D,.14)],[.15,.9,1,.85,.12]);e[i:k]=np.maximum(e[i:k],v);ch[i:k]+=np.exp(-u*38)
    w=int(.022*SR);f=np.convolve(np.pad(f,w,'edge'),np.hanning(2*w+1)/np.hanning(2*w+1).sum(),'same')[w:-w];e=np.convolve(e,np.ones(400)/400,'same')
    f=f*(1+vib*np.sin(2*np.pi*5.4*t)*np.clip(e,0,1));p=2*np.pi*np.cumsum(f)/SR;x=.30*(np.sin(p)+.34*np.sin(2*p)+.13*np.sin(3*p+.4)+.05*np.sin(4*p))
    r=rng.normal(size=n);s=bp(r,350,7000);s/=s.std();c=np.sin(p)*bp(rng.normal(size=n),None,160)*9
    return x*e*(1+.10*np.sin(2*np.pi*5.4*t+1))+.020*s*e+.05*c*e+.055*s*ch
C={}
# Summon: sobe da carta (4-40), assenta (47), abre os bracos e a capa (58)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.45,45,320,[(0,0),(.3,.8),(.85,1),(1,0)],11),.55,.2);c.por(4,negra(1.35,58,96,[(0,0),(.4,.6),(.85,1),(1,0)],7),.42,.4);c.por(6,som('sfx100v2_stones_01.ogg',tom=.6),.26,.3)
passo(c,40,.8,1);passo(c,46,.5,3);capa(c,51,1.25,.75);c.por(56,som('bang_03.ogg',tom=.7,hi=1400),.42,.6);voz(c,56,'giant4.wav',.80,.75);c.por(58,negra(.9,120,60,[(0,1),(.3,.6),(1,0)],9),.28,.6);capa(c,72,.55)
# Attack: energia negra junta na garra (9-32), arremessa (33), estoura no alvo (44), pe volta (63)
c=C['Attack']=Clip(84)
capa(c,2,.55);c.por(9,negra(.82,70,330,[(0,0),(.6,.55),(.96,1),(1,0)],16),.55,.4);c.por(9,tom(.82,210,980,[(0,0),(.7,.5),(.97,1),(1,0)],(1,.4,.3,.15),.02),.20,.5)
voz(c,27,'giant2.wav',.92,.72);aco(c,32,'swing.wav',.55,.8,.3);passo(c,33,.9,1);capa(c,32,.9)
c.por(33,som('bang_03.ogg',tom=.8,hi=2600,fi=.002),.75,.5);c.por(33,negra(.50,420,90,[(0,1),(.5,.6),(1,0)],24),.62,.5);c.por(33,tom(.4,1300,220,[(0,1),(.4,.5),(1,0)],(1,.5,.3,.2)),.30,.6)
c.por(44,som('bang_06.ogg',tom=.62,fi=.002),.80,.7);c.por(44,som('sfx100v2_thunder_01.ogg',.55,1.2,.95),.42,.5);c.por(44,negra(.8,140,45,[(0,1),(.3,.6),(1,0)],13),.45,.6);passo(c,63,.45,2)
# Defense: abre a guarda, dois passos (9 e 15), garras cruzam, escudo padrao
c=C['Defense']=Clip(30);capa(c,2,.6,.45);passo(c,9,.45,2);passo(c,15,.55,3);c.por(13,som('chainmail2.wav',tom=.8),.30,.3);escudo(c,13)
# Damage: pancada (0), gemido, passo para tras (8) e volta (27)
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=.95,hi=2600,fi=.002),.80,.4);c.por(0,som('metal_hit_03.ogg',tom=.75,fi=.002),.42,.4);c.por(0,som('sfx100v2_stones_02.ogg',tom=1.1),.22,.2);voz(c,1,'giant1.wav',1.05,.95);capa(c,1,.6,.5);passo(c,8,.6,3);passo(c,27,.3,4)
# Destroy: golpe, passo (10), joelho (28), tomba de frente (46) com a capa por cima, afunda (57-92)
c=C['Destroy']=Clip(92);c.por(0,som('bang_03.ogg',tom=.8,fi=.002),.85,.5);c.por(0,som('metal_hit_03.ogg',tom=.65,fi=.002),.45,.5);voz(c,1,'giant5.wav',.95,.95)
passo(c,10,.6,1);passo(c,28,.65,2);voz(c,33,'giant2.wav',.75,.55);c.por(45,som('stomp_01.ogg',tom=.85),.95,.45);c.por(45,som('bang_03.ogg',tom=.65,hi=1000),.55,.4);c.por(46,som('chainmail1.wav',tom=.75),.35,.3);capa(c,43,1.1,.7)
c.por(58,ruido(1.05,45,320,[(0,0),(.25,1),(.75,.8),(1,0)],9),.60,.2);c.por(60,negra(1.0,95,42,[(0,0),(.25,1),(1,0)],7),.36,.4);c.por(62,som('sfx100v2_stones_01.ogg',tom=.6),.26,.3);c.por(76,som('sfx100v2_stones_02.ogg',tom=.6),.20,.3)
# Flute: a flauta surge (12), duas frases (40-86), folego (88), chamado longo (97-122) e os dragoes respondem ao longe, a flauta some (136)
c=C['Flute']=Clip(156)
for q in(8,131):c.por(q,ruido(.45,2200,8000,[(0,0),(.4,1),(1,0)],19),.22,.6);c.por(q+3,tom(.7,1170,1175,[(0,0),(.03,1),(1,0)],(1,0,.35,0,.2)),.15,.8)
capa(c,18,.3);c.por(33,ruido(.22,500,3500,[(0,0),(.7,1),(1,0)]),.12,.1)
c.por(40,flauta([(40,9,69),(49,4,72),(53,4,71),(57,9,67)]),1.05,.85);c.por(66,flauta([(66,5,69),(71,4,72),(75,4,74),(79,8,71)]),1.05,.85)
c.por(88,ruido(.28,500,3500,[(0,0),(.8,1),(1,0)]),.15,.1);capa(c,95,.5);c.por(97,flauta([(97,4,69),(101,4,76),(105,18,81)],.011),1.15,1.)
c.por(46,tom(1.4,110,110,[(0,0),(.4,1),(1,0)],(1,.7,.35,.2),.004),.13,.4);c.por(74,tom(1.0,98,98,[(0,0),(.4,1),(1,0)],(1,.7,.35,.2),.004),.13,.4)
c.por(52,som('dragonflap.wav',0,.9,1.),.16,.5);c.por(80,som('dragonflap.wav',0,.9,.9),.16,.5)
c.por(104,som('monster_roar.wav',.1,1.7,.95,lo=140,hi=2600,fi=.15,fo=.9),.34,1.2);c.por(108,som('monster-snarls.ogg',4.8,1.0,.62,hi=2200,fi=.15,fo=.5),.22,1.2);c.por(101,ruido(1.1,60,420,[(0,0),(.15,1),(1,0)]),.30,.4)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.4,Summon=1.5,Attack=1.1,Defense=1.,Damage=.8,Flute=.3)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60,Flute=.80)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
