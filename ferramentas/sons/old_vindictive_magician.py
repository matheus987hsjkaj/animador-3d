# Sons do Old Vindictive Magician (Idle e Defense_Idle ficam mudos): voz rouca grave, maldicao sintetizada (zumbido dissonante, sussurros e chama), cajado, tecido, vento e pancadas CC0. uso: python old_vindictive_magician.py PASTA_FONTES PASTA_SAIDA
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
def sino(c,q,f,g,d=1.6,rev=.7):  # sino da lua: parciais que somem em tempos diferentes
    n=int(d*SR);t=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k/d) for r,a,k,p in((1,1,5,0),(2.0,.55,7,1),(2.76,.38,9,2),(5.4,.20,15,3)));c.por(q,borda(x*.22,.003,.2),g,rev)
def brilho(c,q0,q1,n,g,f0=1100,f1=3200):  # cintilar que sobe
    for i in range(n):u=i/max(n-1,1);e=[1,1.122,1.26,1.498,1.682][i%5];sino(c,q0+(q1-q0)*u,f0*(f1/f0)**u*e,g*(.5+.5*u)*rng.uniform(.6,1),.55,.6)
def tecido(c,q,d,g,lo=500,hi=4200):c.por(q,ruido(d,lo,hi,[(0,0),(.3,1),(.55,.5),(.7,.8),(1,0)],7),g,.15)
def passo(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.7,hi=1800),.40*g,.2);c.por(q,ruido(.10,900,4000,[(0,1),(1,0)]),.12*g,.1)
def cajado(c,q,g,t=1.):  # ponta de madeira batendo na carta
    n=int(.22*SR);a=np.arange(n)/SR;x=sum(k*np.sin(2*np.pi*f*t*a)*np.exp(-a*e) for f,k,e in((310,1,30),(720,.6,45),(1340,.35,70)));c.por(q,borda(x*.35,.001,.05),g,.35);c.por(q,som('stomp_01.ogg',tom=1.3*t,fi=.002),.45*g,.3)
def vento(c,q,d,g,lo=300,hi=3000):c.por(q,ruido(d,lo,hi,[(0,0),(.55,1),(1,0)]),g,.25)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
def voz(c,q,d,g,f0=95,f1=70,vog=((620,1.),(1080,.6),(2500,.28)),rouco=.55,rev=.35):  # voz de velho: pulsos roucos por filtros de vogal
    n=int(d*SR);t=np.arange(n)/SR;jt=np.interp(t,np.linspace(0,d,int(d*38)+2),rng.normal(0,.055,int(d*38)+2));f=f0*(f1/f0)**(t/d)*(1+jt);ph=np.cumsum(f)/SR;p=(ph%1.);x=(np.exp(-p*7)-.14)*(1+.35*np.sin(np.pi*ph))+rouco*rng.normal(size=n)*np.exp(-p*4)*.5
    y=sum(a*bp(x,fr*.80,fr*1.22) for fr,a in vog);y=np.tanh(y/np.sqrt((y**2).mean())*.8)*.25;c.por(q,y*np.interp(t/d,[0,.10,.45,1],[0,1,.75,0]),g,rev)
def sussurro(c,q,d,g,tr=9):  # vozes sem tom, em volta
    for k,(a,b) in enumerate(((900,1700),(2100,3300),(4200,6500))):
        n=int(d*SR);x=bp(rng.normal(size=n),a,b);x/=np.sqrt((x**2).mean())*4;e=np.interp(np.arange(n)/SR,np.linspace(0,d,int(d*tr)+2),rng.uniform(.05,1,int(d*tr)+2)**2);c.por(q,x*e*np.interp(np.arange(n)/n,[0,.25,.8,1],[0,1,1,0]),g*(1,.7,.4)[k],.6)
def chama(c,q,d,g,env=((0,0),(.2,1),(.6,.7),(1,0))):c.por(q,ruido(d,140,1500,list(env),17),g,.3);c.por(q,ruido(d,1800,7000,list(env),23),g*.35,.3)
def maldicao(c,q,d,g,f0,f1,env):  # zumbido dissonante
    for r in(1,1.0595,1.4142):c.por(q,tom(d,f0*r,f1*r,env,(1,.6,.45,.3,.2),.02),g*.55,.5)
C={}
# Summon: sobe da carta (1-44), ergue a cabeca, abre a garra e rosna (52-66), assenta
c=C['Summon']=Clip(94);c.por(1,ruido(1.45,60,360,[(0,0),(.3,.8),(.85,1),(1,0)],11),.50,.2);c.por(6,som('sfx100v2_stones_01.ogg',tom=.75),.22,.3);tecido(c,12,1.0,.26,300,3200);tecido(c,44,.5,.36,300,3600)
cajado(c,43,.55,.8);voz(c,52,.62,.80,78,96);sussurro(c,46,1.0,.16);tecido(c,70,.45,.26,300,3200)
# Attack: ergue e finca o cajado (13), a maldicao sobe e se junta na mao (14-38), a garra lanca (39), voo, chega (49), garras espectrais se fecham (57-62), estouro (62)
c=C['Attack']=Clip(104);tecido(c,3,.35,.30);cajado(c,13,1.,.72);c.por(13,som('bang_03.ogg',tom=.75,hi=900,fi=.002),.55,.5);c.por(13,tom(.5,140,60,[(0,1),(1,0)]),.5,.6)
maldicao(c,14,.88,.34,70,185,[(0,0),(.5,.5),(.95,1),(1,0)]);chama(c,14,.92,.40,((0,0),(.4,.6),(.9,1),(1,0)));sussurro(c,15,.9,.26,11);voz(c,20,.55,.42,72,84,((420,1.),(900,.5),(2300,.25)))
voz(c,38,.50,.95,118,84);tecido(c,36,.28,.40);c.por(37.2,som('swing.wav',tom=.72),.65,.3);c.por(39,tom(.40,900,210,[(0,1),(.5,.7),(1,0)],(1,.6,.4,.3),.03),.55,.5);chama(c,39,.42,.62)
c.por(49,som('bang_06.ogg',tom=.8,fi=.002),.55,.5);chama(c,49,.62,.55,((0,.4),(.6,.8),(1,1)));maldicao(c,49,.44,.36,95,300,[(0,.3),(.9,1),(1,.2)]);c.por(50,som('sfx100v2_stones_02.ogg',tom=.8),.22,.3);sussurro(c,49,.6,.22,13)
c.por(62,som('bang_06.ogg',tom=.72,fi=.002),1.05,.6);c.por(62,som('bang_03.ogg',tom=.7,hi=1500,fi=.002),.95,.5);c.por(62,tom(.8,150,42,[(0,1),(.4,.5),(1,0)],(1,.6,.3)),.65,.6);chama(c,62,.75,.55,((0,1),(.3,.5),(1,0)));sussurro(c,64,.8,.18);voz(c,63,.55,.50,82,66,((450,1.),(950,.5),(2300,.25)));tecido(c,76,.5,.26)
# Defense: ergue o cajado e finca (15), escudo padrao
c=C['Defense']=Clip(30);tecido(c,2,.45,.40,300,3600);cajado(c,15,.55,.8);voz(c,5,.28,.34,92,80,((420,1.),(900,.5),(2300,.25)));escudo(c,13)
# Damage: pancada, gemido, tecido
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.05,fi=.002),.90,.3);c.por(0,som('stomp_01.ogg',tom=1.1,fi=.002),.6,.2);c.por(0,ruido(.16,900,6500,[(0,1),(1,0)]),.45,.3);voz(c,1,.55,.95,150,88);tecido(c,1.5,.40,.45);tecido(c,14,.5,.28)
# Destroy: golpe, se agarra ao cajado (20), as pernas cedem (37), ultimo gesto (42), tomba (58), afunda (61-98)
c=C['Destroy']=Clip(98);c.por(0,som('bang_03.ogg',tom=.9,fi=.002),1.,.5);c.por(0,som('stomp_01.ogg',tom=.95,fi=.002),.7,.3);c.por(0,ruido(.22,800,6000,[(0,1),(1,0)]),.45,.4);voz(c,1,.60,.90,150,80);tecido(c,2,.4,.45);cajado(c,20,.55,.8);tecido(c,26,.5,.42,300,3200)
c.por(36.5,som('stomp_01.ogg',tom=.9),.85,.35);tecido(c,36,.45,.5);voz(c,41,.80,.62,98,58);tecido(c,51,.4,.4);c.por(58.5,som('stomp_01.ogg',tom=.8),.85,.4);sussurro(c,56,1.2,.16)
c.por(61,ruido(1.22,50,340,[(0,0),(.25,1),(.75,.8),(1,0)],9),.55,.2);c.por(66,som('sfx100v2_stones_01.ogg',tom=.72),.24,.3);c.por(78,som('sfx100v2_stones_02.ogg',tom=.72),.20,.3)
# nivel relativo entre os clipes e picos iguais em todo celular
EQ=dict(Destroy=1.2,Summon=1.3,Attack=.9,Defense=1.,Damage=.8)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
