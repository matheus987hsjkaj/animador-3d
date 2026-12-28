# Sons do Inseto Devorador de Homens (Idle e Defense_Idle ficam mudos): estalos de mandibula e chiado sintetizados, voz de fera e lamina de gravacoes livres (LICENCAS.md). uso: python inseto_devorador.py PASTA_FONTES PASTA_SAIDA
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;FF=os.environ.get('FFMPEG','ffmpeg');SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(31);cache={}
def bp(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def som(n,a=0,d=None,tom=1.,lo=None,hi=None,fi=.01,fo=.08):  # trecho, tom<1 = mais grave e lento
    if n not in cache:
        x=np.frombuffer(subprocess.run([FF,'-v','error','-i',f'{SRC}/{n}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float);assert len(x),n;cache[n]=x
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
def grito(c,q,d,g,t=1.):  # bicho pequeno: agudo e rasgado
    c.por(q,som(SA,0,d*1.25*t,1.12*t,lo=200,fo=d*.35),.95*g,.45);c.por(q,som(SN,0,d*1.2,1.02*t,fo=.25),.65*g,.4);c.por(q,som('monster_roar.wav',.1,d*1.7,1.65*t,fo=d*.4),.35*g,.4)
def rosnado(c,q,n,a,d,t,g):c.por(q,som(n,a,d*t,t,hi=3800,fi=.06,fo=.2),g,.3)
def estalo(c,q,n,g,t=1.,passo=1.1):  # estalidos secos de mandibula de inseto, um atras do outro
    for i in range(n):
        x=ruido(.030,1300*t,7500,[(0,1),(.25,.45),(1,0)])+.8*tom(.030,2300*t*(1-.05*(i%3)),1100*t,[(0,1),(.3,.4),(1,0)],(1,.6,.4));c.por(q+i*passo*(1+.18*np.sin(i*2.1)),x,g*(.75+.25*np.sin(i*1.7+1)),.25)
def chiado(c,q,d,g,t=1.,hz=38):  # canto rouco: zumbido de asas com tremor rapido
    n=int(d*SR);u=np.arange(n)/SR;x=ruido(d,1700*t,6500,[(0,0),(.15,1),(.7,.8),(1,0)]);x*=.35+.65*np.clip(np.sin(2*np.pi*hz*u),0,1)**.6
    c.por(q,x+.35*tom(d,520*t,410*t,[(0,0),(.12,1),(.7,.7),(1,0)],(1,.8,.6,.5,.3),.03)*(.5+.5*np.sin(2*np.pi*hz*u)),g,.35)
def lamina(c,q,g,t=1.):c.por(q,som('swing.wav',tom=t),.85*g,.3);c.por(q+.6,som('sword-unsheathe3.wav',.02,.45,1.25*t,lo=900,fo=.25),.30*g,.4)
def pata(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.35),.7*g,.25);c.por(q,som('sfx100v2_stones_02.ogg',tom=1.45),.22*g,.2)
def corpo(c,q,g):c.por(q,som('stomp_01.ogg',tom=.92),.95*g,.35);c.por(q,som('bang_03.ogg',tom=.9,hi=900),.45*g,.35);c.por(q+1,som('sfx100v2_stones_01.ogg',tom=.95),.22*g,.3)
def sopro(c,q,d,g,lo=300,hi=3200):c.por(q,ruido(d,lo,hi,[(0,0),(.55,1),(1,0)]),g,.25)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe da carta (2-40), agacha (46), pula (49), cai (58), ergue a lamina e guincha (62-78)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.35,55,380,[(0,0),(.3,.8),(.85,1),(1,0)],12),.55,.2);c.por(8,som('sfx100v2_stones_01.ogg',tom=.75),.28,.3);c.por(24,som('sfx100v2_stones_02.ogg',tom=.8),.24,.3);estalo(c,17,7,.50);estalo(c,31,6,.55,1.1);pata(c,40,.6);sopro(c,49,.26,.40);corpo(c,57.5,.65);lamina(c,59.5,.45);grito(c,61.5,.66,1.05);chiado(c,62,.60,.60);estalo(c,83,4,.40,.95)
# Attack: agacha estalando (9-22), salta (23), guincho no ar, pinca fecha (37), morde de novo (46), rasga (52-54), salta de volta (58-73)
c=C['Attack']=Clip(96)
estalo(c,7,11,.60,1.,1.25);c.por(9,tom(.50,150,420,[(0,0),(.7,.7),(1,0)],(1,.7,.5,.4),.04),.26,.3);pata(c,23,.7);sopro(c,23,.36,.45);grito(c,24,.44,.90,1.04);chiado(c,25,.36,.50,1.1)
lamina(c,33.2,1.);c.por(37,som('bang_06.ogg',tom=1.,fi=.002),.95,.5);c.por(37,som('bang_03.ogg',tom=.85,fi=.002),.70,.4);c.por(37,som('sword.8.ogg',tom=.95,fi=.002),.36,.4);c.por(37,ruido(.35,800,7000,[(0,1),(.4,.35),(1,0)]),.40,.4)
c.por(45.6,som('bang_03.ogg',tom=1.25,fi=.002),.75,.35);estalo(c,45.7,2,1.3,.7,.5);c.por(46,ruido(.22,300,3800,[(0,1),(.3,.5),(1,0)],27),.60,.3);rosnado(c,46.5,'beast_growl_3.wav',.3,.30,1.25,.55);estalo(c,49,3,.5,1.)
lamina(c,51.2,.85,1.15);c.por(53,ruido(.20,500,6500,[(0,0),(.3,1),(1,0)]),.45,.3);pata(c,58,.55);sopro(c,59,.34,.42);corpo(c,73,.55);estalo(c,79,6,.40,.95)
# Defense: chiado curto, lamina cruza na frente, escudo padrao
c=C['Defense']=Clip(30);chiado(c,1,.30,.50);estalo(c,3,4,.45);lamina(c,8,.45,1.1);escudo(c,13)
# Damage: pancada na carapaca e guincho
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.1,fi=.002),.85,.3);c.por(0,som('stomp_01.ogg',tom=1.3,fi=.002),.5,.2);estalo(c,.2,2,.9,.7,.6);c.por(1.5,som(SA,0,.70,1.35,lo=220,fo=.25),.90,.45);chiado(c,2,.45,.60,1.2);pata(c,17,.3);estalo(c,23,5,.42)
# Destroy: golpe e guincho, cambaleia (18, 27), ultimo grito (27), cai de costas (40), pernas se encolhem com estalos (54-80), afunda (57-102)
c=C['Destroy']=Clip(102);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),1.,.5);grito(c,1.5,.46,.90,1.08);chiado(c,2,.40,.45,1.2);pata(c,18,.55);pata(c,27,.55);c.por(26,som(SA,10.3,.66,1.10,fo=.3),.80,.6);chiado(c,26,.55,.55,.9,30);sopro(c,33,.25,.30);corpo(c,39.5,1.15);lamina(c,40,.35,.9)
estalo(c,54,7,.50,.95,1.3);estalo(c,66,5,.34,.85,2.2);chiado(c,56,.8,.30,.75,17);c.por(58,ruido(1.35,50,360,[(0,0),(.25,1),(.75,.8),(1,0)],10),.60,.2);c.por(63,som('sfx100v2_stones_01.ogg',tom=.72),.26,.3);c.por(78,som('sfx100v2_stones_02.ogg',tom=.72),.22,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.6,Summon=1.6,Attack=1.,Defense=1.,Damage=1.)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run([FF,'-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run([FF,'-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
