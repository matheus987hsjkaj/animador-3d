# Sons do Mystic Tomato (Idle e Defense_Idle ficam mudos): polpa, suco, dentes e energia sintetizados; rosnado, baque e vento de gravacoes CC0. uso: python mystic_tomato.py PASTA_FONTES PASTA_SAIDA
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
SN,SA,S3,S5='monster-snarls.ogg','monster-snarl-attack.ogg','monsters-snarls-3.ogg','monster-snarl-5.ogg'
def bolha(f0,f1,d,g=1.):   # gota ou bolha: assobio curto que sobe
    t=np.arange(int(d*SR))/SR;f=f0*(f1/f0)**(t/d);return .3*g*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/d*3.2)*np.minimum(1,t/.002)
def polpa(d=.22,f0=900,f1=260,mol=1.):   # tomate apertado: ruido molhado que desce de tom, em graos
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros(n);p=0
    while p<n:
        u=p/n;L=min(int(rng.uniform(.008,.028)*SR),n-p)
        if L<200:break
        f=f0*(f1/f0)**u*rng.uniform(.7,1.4);g=bp(rng.normal(size=L),f*.6,min(f*1.7,16000));g/=np.sqrt((g**2).mean())*4+1e-9;o[p:p+L]+=g*np.hanning(L)*rng.uniform(.5,1.)*mol;p+=max(1,int(L*rng.uniform(.25,.6)))
    return o*np.exp(-t/d*2.0)*2.2
def espirro(c,q,g=1.,n=10,dur=11):   # suco: estalo molhado e pingos
    c.por(q,ruido(.10,500,5200,[(0,1),(1,0)]),1.1*g,.25);c.por(q,polpa(.30,1500,280),1.0*g,.25)
    for i in range(n):f=rng.uniform(420,1100);c.por(q+1.5+dur*(i/n)**1.2,bolha(f,f*rng.uniform(1.5,2.3),rng.uniform(.035,.07)),rng.uniform(.35,.8)*g,.3)
def quica(c,q,g=1.):   # corpo macio batendo no chao
    c.por(q,som('stomp_01.ogg',tom=1.1),.75*g,.2);c.por(q,tom(.16,190,85,[(0,1),(1,0)],(1,.4)),.9*g,.15);c.por(q,polpa(.17,700,230),.55*g,.15)
def dentes(c,q,g=1.):   # mordida: estalo seco de dentes
    for k,a in((0,1.),(.5,.6)):n=int(.05*SR);t=np.arange(n)/SR;x=(np.sin(2*np.pi*1350*t)*.5+np.sin(2*np.pi*2930*t)*.4+np.sin(2*np.pi*640*t)*.6)*np.exp(-t*130)+bp(rng.normal(size=n),1500,8000)*np.exp(-t*300)*.6;c.por(q+k,x*.7,g*a,.3)
def voz(c,q,n,a,d,t,g,lo=None,hi=None):c.por(q,som(n,a,d*t,t,lo=lo,hi=hi,fi=.02,fo=min(.25,d*.4)),g,.35)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe girando (2-40), assenta (40), achata (45), pula com a bocarra (52-62) e ri (59-82)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.35,60,480,[(0,0),(.3,.8),(.85,1),(1,0)],7),.55,.2);voz(c,14,S5,.3,.75,.95,.35,hi=2600);c.por(26,polpa(.40,420,760),.45,.2);quica(c,40,1.);c.por(44,polpa(.32,520,220),.75,.2)
c.por(52,tom(.22,150,430,[(0,.3),(.6,1),(1,0)],(1,.4,.2)),.8,.2);voz(c,55,SA,0,.55,1.30,1.05);quica(c,62,1.)
for i,q in enumerate((66,70.5,75,79.5)):voz(c,q,SN,(0,4.8,9.6,0.05)[i],.17,1.55-.07*i,.95-.10*i,lo=180)
# Attack: aperta (7), enche de energia (10-36), da o bote e cospe (37), a esfera voa (37-46), a bocarra abre (46) e morde junto com ele (53), suco espirra, volta (81)
c=C['Attack']=Clip(94)
c.por(4,polpa(.28,560,240),.6,.2);voz(c,9,S5,.3,.85,.85,.45,hi=3000);c.por(10,tom(.90,120,620,[(0,0),(.6,.55),(.97,1),(1,0)],(1,.6,.4,.25),.03),.55,.4);c.por(10,ruido(.90,1200,7000,[(0,0),(.7,.5),(.97,1),(1,0)],19),.30,.3)
for i in range(12):f=500+55*i;c.por(11+2.0*i,bolha(f,f*2.,.05),.45,.4)
voz(c,35,SA,0,.50,1.15,1.05);c.por(37,som('bang_03.ogg',tom=1.1,fi=.002),.8,.4);c.por(37,polpa(.25,1500,400),.8,.3);c.por(37,tom(.34,1300,360,[(0,1),(.7,.8),(1,0)],(1,.6,.35,.2),.06),.60,.4);quica(c,38,.7)
c.por(46,tom(.26,260,900,[(0,0),(.5,.8),(1,1)],(1,.5,.5,.3),.04),.45,.5);c.por(47,som('swing.wav',tom=.75),.55,.3)
dentes(c,53,1.5);c.por(53,som('cannon_02.ogg',tom=1.15,hi=6500,fi=.002),.9,.5);c.por(53,tom(.40,240,60,[(0,1),(1,0)],(1,.5,.3)),.8,.4);espirro(c,53.5,1.3,16,18)
voz(c,60,SN,9.6,.22,1.4,.55);voz(c,66,SN,9.6,.20,1.3,.45);quica(c,81,.75)
# Defense: pulinho para tras, assenta cerrando os dentes, escudo padrao
c=C['Defense']=Clip(30);c.por(2,polpa(.16,420,820),.5,.2);quica(c,13,.8);dentes(c,14.5,.6);voz(c,13,SN,4.8,.35,1.0,.40,hi=2600);escudo(c,13)
# Damage: pancada molhada, grito, quica (9), volta (30)
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.05,fi=.002),.85,.3);espirro(c,0,1.25,9,10);voz(c,1.5,SA,0,.42,1.45,.95);quica(c,9.5,.85);c.por(17,polpa(.20,520,260),.4,.2);quica(c,30.5,.65)
# Destroy: golpe, roda tonto (10-38), geme, tomba e murcha (48), afunda (56-92)
c=C['Destroy']=Clip(92);c.por(0,som('bang_03.ogg',tom=.95,fi=.002),.9,.4);espirro(c,0,1.3,10,11);voz(c,1.5,SA,0,.50,1.25,.95);quica(c,9.5,.8)
c.por(11,ruido(.95,140,900,[(0,0),(.25,1),(.8,.5),(1,0)],5),.5,.2);c.por(12,tom(.85,520,240,[(0,0),(.1,.7),(.8,.6),(1,0)],(1,.3,.15),.05),.35,.4)
for q in(17,24,31):c.por(q,polpa(.18,480,240),.45,.2)
voz(c,39,'beast_growl_2.wav',0,.75,1.05,.80);quica(c,49,1.15);c.por(49,polpa(.55,900,170),1.0,.3);c.por(52,tom(.85,420,95,[(0,0),(.1,.8),(1,0)],(1,.7,.5,.3),.03),.50,.3)
c.por(56,ruido(1.15,55,420,[(0,0),(.25,1),(.75,.8),(1,0)],8),.55,.2)
for i,q in enumerate((60,65,69,75,80)):c.por(q,bolha(210+25*(i%3),420,.09),.7-.08*i,.3)
# nivel relativo entre os clipes  e picos iguais em todo celular
EQ=dict(Destroy=1.4,Summon=1.4,Attack=1.,Defense=1.,Damage=.9)
ALVO=dict(Summon=.85,Attack=.95,Destroy=.90,Damage=.85,Defense=.60)
for k,c in C.items():
    x=c.x+.55*fftconvolve(c.r,IR)[:c.n];x=bp(x,70,14000);x=x+EQ.get(k,2.)*bp(x,350,6000,1);  # celular nao toca grave: realca os medios
    pre=np.percentile(abs(x),99.5);x=np.tanh(x/pre*1.1);x=borda(x,.005,.12 if k!='Attack' else .25);x*=ALVO[k]/abs(x).max()
    p=f'{OUT}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',p],input=x.astype('f4').tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
    e=[np.sqrt((v**2).mean()) for v in np.array_split(x,12)];P=abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR)
    print(f"{k:13s}{c.n/SR:5.2f}s pico {abs(x).max():.2f} rms {x.std():.3f} pontas {abs(x[:20]).max():.3f}/{abs(x[-20:]).max():.3f} >300Hz {P[f>300].sum()/P.sum():.2f} env",' '.join(f'{v*100:.0f}' for v in e))
