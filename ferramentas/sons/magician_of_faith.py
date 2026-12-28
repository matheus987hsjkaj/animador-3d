# Sons do Magician of Faith (Idle e Defense_Idle ficam mudos): sinos, canto da lua e magia sintetizados; batidas, tecido e golpe de gravacoes CC0 ja no repositorio. uso: python magician_of_faith.py PASTA_FONTES PASTA_SAIDA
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
C={}
# Summon: sobe com vento e canto baixo (2-38), assenta (40), cajado ao alto com sinos (57), cajado volta ao chao (86)
c=C['Summon']=Clip(92)
c.por(1,ruido(1.35,80,700,[(0,0),(.35,.8),(.85,1),(1,0)],5),.42,.3);c.por(4,lua(1.25,196,294,[(0,0),(.5,.7),(.9,1),(1,0)]),.50,.6);pano(c,18,.5);pano(c,30,.6);pe(c,40,1.);pano(c,42,.4)
c.por(53,som('swing.wav',tom=.95),.35,.2);pano(c,54,.9);c.por(57,sino(880,1.4),.95,.8);c.por(59,sino(1319,1.3),.75,.8);c.por(57,lua(.95,440,440,[(0,0),(.08,1),(1,0)]),.55,.7);c.por(58,brilho(.8,1100,2800,[(0,0),(.1,1),(1,0)],14),.5,.6);ponta(c,86,.9)
# Attack: ergue (6-16), luz junta na lua (10-33), golpe (31-34), voa (34-44), abre no alvo (44), recolhe e finca o cajado (78)
c=C['Attack']=Clip(84)
pano(c,6,.5);c.por(10,lua(.82,220,660,[(0,0),(.6,.6),(.95,1),(1,0)]),.75,.5);c.por(10,brilho(.78,700,3000,[(0,0),(.6,.5),(.95,1),(1,0)],24),.60,.5);c.por(12,ruido(.72,500,3500,[(0,0),(.9,1),(1,0)],11),.22,.3);pe(c,33.5,1.1)
c.por(30.5,som('swing.wav',tom=.72),.95,.2);pano(c,31,.8);c.por(34,som('bang_03.ogg',tom=1.15,fi=.002),.45,.4);c.por(34,sino(988,1.2),1.0,.7);c.por(34,ruido(.36,1200,7000,[(0,1),(.7,.7),(1,0)],30),.50,.3);c.por(34,tom(.36,1320,740,[(0,1),(.8,.7),(1,0)],(1,.4,.2),.02),.55,.4)
c.por(44,som('cannon_02.ogg',tom=1.25,hi=5000,fi=.002),.65,.6);c.por(44,sino(659,1.3,2.),1.1,.8);c.por(44,sino(988,1.2),.8,.8);c.por(45,sino(1319,1.1),.7,.8);c.por(45,brilho(.85,3000,1000,[(0,1),(1,0)],24),.75,.7);c.por(44,ruido(.55,300,5000,[(0,1),(1,0)]),.35,.4);pano(c,64,.5);pe(c,72,.7);ponta(c,78,.8)
# Defense: recolhe, cajado na frente, escudo padrao
c=C['Defense']=Clip(30);pano(c,4,.6);pano(c,10,.5);ponta(c,14,.7);escudo(c,13)
# Damage: pancada abafada, faiscas, tecido, passo atras e volta
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=.95,hi=3500,fi=.002),.85,.3);c.por(0,som('stomp_01.ogg',tom=1.2),.55,.2);c.por(0,ruido(.18,900,6000,[(0,1),(1,0)]),.5,.3);c.por(1,sino(740,.6,7),.45,.4);pano(c,1,.9);pe(c,8,.9);pano(c,14,.4);pe(c,29,.7);ponta(c,31,.7)
# Destroy: golpe, cambaleia (19, 27), apoia-se no cajado (24), joelhos (35), cai de frente (49) com o cajado, afunda (57-94)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.85,fi=.002),.9,.4);c.por(0,som('stomp_01.ogg',tom=1.1),.6,.3);c.por(0,ruido(.2,900,6000,[(0,1),(1,0)]),.5,.3);c.por(1,sino(587,.9,5),.45,.5);pano(c,1,.9);pe(c,8,.9);pe(c,19,.8);ponta(c,23,1.);pe(c,27,.7)
pano(c,30,.8);c.por(35,som('stomp_01.ogg',tom=1.25),.75,.3);c.por(26,lua(.95,440,247,[(0,0),(.15,.8),(1,0)]),.40,.7);pano(c,43,1.);c.por(49,som('stomp_01.ogg',tom=.95),1.0,.4);c.por(49.5,som('metal_falling_01.ogg',tom=1.5,lo=300,fo=.4),.32,.5);ponta(c,50,1.1);ponta(c,53,.5)
c.por(57,ruido(1.25,60,480,[(0,0),(.3,1),(.75,.8),(1,0)],5),.48,.3);c.por(57,lua(1.2,294,147,[(0,0),(.2,1),(1,0)]),.45,.7)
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
