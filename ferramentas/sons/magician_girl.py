# Sons da Magician Girl (Idle e Defense_Idle ficam mudos): caixinha de musica, cristal e magia sintetizados; batidas, tecido e golpe de gravacoes CC0 ja no repositorio. uso: python magician_girl.py PASTA_FONTES PASTA_SAIDA
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(21);cache={}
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
def sino(f,d=1.4,b=2.4):  # sininho de mesa
    t=np.arange(int(d*SR))/SR;return .22*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b*(1+.7*i)) for i,(r,a) in enumerate(((1,1),(2.01,.55),(2.98,.42),(4.23,.25),(5.41,.16))))*np.minimum(1,t/.002)
def ponta(c,q,g=1.):  # ponta do cajado batendo no chao: madeira seca e um fio de metal
    n=int(.16*SR);u=np.arange(n)/SR;x=(np.sin(2*np.pi*310*u)+.6*np.sin(2*np.pi*742*u)+.3*np.sin(2*np.pi*1480*u))*np.exp(-u*48)*np.minimum(1,u/.001);c.por(q,x*.5+bp(rng.normal(size=n),900,5000)*np.exp(-u*190)*.35,.8*g,.35);c.por(q,sino(2093,.7,6),.18*g,.5)
def pe(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.7,hi=3000),.40*g,.12)
def lua(d,f0,f1,env,g=1.):  # canto da lua: vidro esfregado, duas notas que deslizam juntas
    return (tom(d,f0,f1,env,(1,.18,.08),.004)+tom(d,f0*1.5,f1*1.5,env,(.6,.1),.005)+tom(d,f0*2.005,f1*2.005,env,(.3,),.006))*g
def pano(c,q,g,t=1.3):c.por(q,som('dragonflap.wav',tom=t,lo=250),.5*g,.2)
def brilho(d,f0,f1,env,n=22):  # chuva de sininhos que sobe ou desce
    N=int(d*SR);o=np.zeros(N+SR);
    for i in range(n):
        u=i/n;p=int(u*N);x=sino(f0*(f1/f0)**u*(1,1.25,1.5,2)[i%4],.45,7);o[p:p+len(x)]+=x*.6
    o=o[:N];return o*np.interp(np.arange(N)/N,*zip(*env))
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def cristal(f,d=.9,b=5.):  # nota curta de caixinha de musica
    t=np.arange(int(d*SR))/SR;return .24*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b*(1+.9*i)) for i,(r,a) in enumerate(((1,1),(3.01,.35),(5.02,.16),(8.1,.07))))*np.minimum(1,t/.0015)
def notas(c,q,fs,passo,g=1.,rev=.6,**k):  # notas em sequencia, passo em quadros
    for i,f in enumerate(fs):c.por(q+i*passo,cristal(f,**k),g,rev)
C={}
# Summon: sobe girando na ponta do pe (0-40), mais uma volta freando (40-58), para com o pe cruzado (60) e acena (60-78)
c=C['Summon']=Clip(92)
c.por(1,ruido(1.75,300,2200,[(0,0),(.35,.7),(.70,1),(1,0)],4.5),.30,.3);notas(c,3,(523,587,659,784,880,1047,1175,1319,1568,1760),3.6,.42,.7);c.por(4,brilho(1.7,600,2400,[(0,0),(.5,.5),(.9,1),(1,0)],26),.34,.6)
for q,g in((10,.35),(20,.45),(30,.5),(40,.5),(48,.4)):pano(c,q,g,1.65)
pe(c,40,.45);pe(c,59.5,.6);c.por(56,som('swing.wav',tom=1.45),.28,.2);c.por(60,sino(1568,1.0,3.4),.55,.8);notas(c,60,(1319,1568,2093),1.6,.70,.8);notas(c,66,(1760,2093),4.5,.38,.7,b=7.);c.por(61,brilho(.7,1800,3600,[(0,0),(.1,1),(1,0)],12),.36,.6);pano(c,80,.4,1.6)
# Attack: abaixa (8), salta (12), junta a bola na ponta do cajado (17-34), lanca no ar (36), a bola voa (36-46), estouro leve no alvo (46), pousa (50)
c=C['Attack']=Clip(90)
pano(c,2,.4,1.5);pe(c,11,.7);c.por(11,som('swing.wav',tom=1.35),.40,.2);pano(c,12,.9,1.45);notas(c,12,(659,880,1175),1.6,.34,.6)
c.por(17,tom(.63,110,330,[(0,0),(.5,.6),(.95,1),(1,0)],(1,.5,.35,.2),.02),.60,.4);c.por(17,ruido(.63,500,5200,[(0,0),(.6,.6),(.97,1),(1,0)],16),.40,.3);c.por(20,brilho(.50,900,3000,[(0,0),(.7,.7),(1,0)],14),.34,.6)
for q,g in((21,.30),(25,.38),(28,.42),(31,.48),(38,.40),(41,.40),(44,.36)):c.por(q,ruido(.07,1800,9000,[(0,1),(.3,.4),(1,0)],60),g,.35)   # estalos dos raios pretos
c.por(33,som('swing.wav',tom=1.0),.80,.2);c.por(36,som('bang_03.ogg',tom=1.3,fi=.002),.55,.4);notas(c,36,(988,1319),1.,.45,.7)
x=tom(.36,420,180,[(0,1),(.8,.8),(1,0)],(1,.5,.3,.15),.03);c.por(36,x*(.65+.35*np.sin(2*np.pi*19*np.arange(len(x))/SR)),.85,.4);c.por(36,ruido(.36,700,6000,[(0,.8),(.7,.8),(1,0)],19),.42,.3)
c.por(46,som('cannon_02.ogg',tom=1.35,hi=5000,fi=.002),.80,.5);c.por(46,ruido(.55,250,4200,[(0,1),(.25,.5),(1,0)]),.50,.4);notas(c,47,(1319,988,784),1.7,.34,.8);c.por(48,brilho(.8,3000,1200,[(0,.9),(.4,.6),(1,0)],16),.34,.6)
pe(c,49.5,.8);pe(c,51.5,.6);pano(c,50,.5,1.5)
# Defense: recolhe, palma na frente, escudo padrao
c=C['Defense']=Clip(30);pano(c,4,.6,1.5);pano(c,10,.5,1.5);escudo(c,13)
# Damage: pancada abafada, faiscas, tecido, passo atras e volta
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.05,hi=3800,fi=.002),.85,.3);c.por(0,som('stomp_01.ogg',tom=1.35),.55,.2);c.por(0,ruido(.18,900,6000,[(0,1),(1,0)]),.5,.3);notas(c,1,(988,740,622),1.5,.35,b=8.);pano(c,1,.9,1.4);pe(c,8,.8);pano(c,14,.4,1.5);pe(c,29,.6)
# Destroy: golpe, cambaleia (19, 27), as pernas cedem (35), cai de frente (50), afunda (57-96)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.9,.4);c.por(0,som('stomp_01.ogg',tom=1.2),.6,.3);c.por(0,ruido(.2,900,6000,[(0,1),(1,0)]),.5,.3);notas(c,1,(988,740,622),1.5,.35,b=8.);pano(c,1,.9,1.4);pe(c,8,.9);pe(c,19,.8);pe(c,27,.7)
notas(c,21,(784,740,622,523,494,392),4.2,.40,.8);pano(c,31,.8,1.4);c.por(35,som('stomp_01.ogg',tom=1.4),.55,.3);pano(c,43,1.,1.3);c.por(49.5,som('stomp_01.ogg',tom=1.05),1.0,.4);c.por(50,som('metal_falling_01.ogg',tom=1.6,lo=300,fo=.4),.28,.5)
c.por(57,ruido(1.25,80,600,[(0,0),(.3,1),(.75,.8),(1,0)],5),.48,.3);c.por(57,brilho(1.2,1600,400,[(0,0),(.15,1),(1,0)],18),.42,.7)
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
