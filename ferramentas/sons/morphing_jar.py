# Sons do Morphing Jar (Idle e Defense_Idle ficam mudos): barro, cacos, bamboleio e energia sintetizados; rosnado, pedras, estouro e vento de gravacoes CC0. uso: python morphing_jar.py PASTA_FONTES PASTA_SAIDA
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
def bolha(f0,f1,d,g=1.):   # piscada, gota: assobio curto que sobe
    t=np.arange(int(d*SR))/SR;f=f0*(f1/f0)**(t/d);return .3*g*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/d*3.2)*np.minimum(1,t/.002)
def barro(d=.16,f=420,oco=.5,brilho=1.,s=0):   # pancada em pote de barro: modos curtos e desafinados, com o ar de dentro
    n=int(d*SR);t=np.arange(n)/SR;g=np.random.default_rng(100+s);x=np.zeros(n)
    for k,a,q in((1,1.,16),(1.83,.8,24),(2.71,.6,36),(3.9,.45*brilho,55),(5.6,.35*brilho,85),(7.4,.22*brilho,120)):x+=a*np.sin(2*np.pi*f*k*g.uniform(.97,1.03)*t+g.uniform(0,6))*np.exp(-t*q)
    x+=oco*1.4*np.sin(2*np.pi*f*.31*t)*np.exp(-t*14)+bp(g.normal(size=n),900,7000)*np.exp(-t*190)*1.1*brilho;return x*.22
def pote(c,q,g=1.,f=330,s=0):   # pote pesado batendo na carta
    c.por(q,som('stomp_01.ogg',tom=1.0),.8*g,.2);c.por(q,barro(.34,f,1.,.8,s),1.15*g,.3);c.por(q,tom(.20,150,62,[(0,1),(1,0)],(1,.5)),.9*g,.15)
def tique(c,q,g=1.,f=560,s=0):c.por(q,barro(.11,f,.5,1.,s),g,.22)   # o aro encosta de leve
def cacos(c,q0,q1,n,g=1.,s=5):   # lascas caindo
    r=np.random.default_rng(s)
    for i in range(n):c.por(q0+(q1-q0)*(i/n)**.9+r.uniform(-.4,.4),barro(.07,r.uniform(900,2300),.1,1.,s+i),g*r.uniform(.25,.8),.35)
def quebra(c,q,g=1.):c.por(q,som('sfx100v2_stones_01.ogg',tom=1.1,fi=.002),.9*g,.3);c.por(q,barro(.22,620,.5,1.5,3),1.1*g,.3);c.por(q+.4,barro(.16,980,.3,1.5,4),.7*g,.3)
def chia(d,f0,f1,g=1.):   # energia: chiado eletrico com estalos
    n=int(d*SR);t=np.arange(n)/SR;f=f0*(f1/f0)**(t/d);x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+bp(rng.normal(size=n),2000,9000)*.8;e=(np.sin(2*np.pi*31*t)+.6*np.sin(2*np.pi*47*t+1)>.35);return bp(x*(.25+.75*np.convolve(e,np.ones(60)/60,'same')),500,9000)*.22*g*np.interp(t/d,[0,.08,.9,1],[0,1,1,0])
def voz(c,q,n,a,d,t,g,lo=None,hi=None):c.por(q,som(n,a,d*t,t,lo=lo,hi=hi,fi=.02,fo=min(.25,d*.4)),g,.35)
def escudo(c,q,sai=False):  # padrao: igual em todos os monstros
    c.por(q,tom(.55,260,520,[(0,0),(.15,1),(.5,.45),(1,0)],(1,.6,.5,.3,.2)),.55,.6);c.por(q,ruido(.45,1200,6000,[(0,0),(.2,1),(1,0)]),.30,.5);c.por(q+6,tom(.7,780,775,[(0,0),(.02,1),(1,0)],(1,0,.4,0,.25)),.28,.8)
C={}
# Summon: sobe girando da carta (2-40), assenta (40), o olho abre (45) e espia (50), achata, salta para fora (55-62) numa gargalhada (62-82)
c=C['Summon']=Clip(92)
c.por(2,ruido(1.35,60,480,[(0,0),(.3,.8),(.85,1),(1,0)],9),.55,.2);c.por(4,som('sfx100v2_stones_02.ogg',tom=.6),.35,.3)
for i,q in enumerate((14,19,23.5,27.5,31,34,36.5,38.5)):tique(c,q,.35+.05*i,430+18*i,i)
c.por(12,tom(.95,70,130,[(0,0),(.5,.7),(1,0)],(1,.6,.35)),.45,.3);pote(c,40,1.);c.por(45,bolha(500,1150,.10),.9,.4);c.por(50,bolha(800,560,.07),.7,.4);c.por(51.5,bolha(560,840,.07),.7,.4);voz(c,46,S5,.3,.45,.95,.35,hi=2600)
c.por(54.5,tom(.24,150,470,[(0,.3),(.6,1),(1,0)],(1,.4,.2)),.8,.2);voz(c,55.5,SA,0,.55,1.35,1.05);pote(c,62.5,.9,360,2)
for i,q in enumerate((65,69.8,74.6,79)):voz(c,q,SN,(0,4.8,9.6,0.05)[i],.17,1.65-.07*i,.95-.10*i,lo=180);tique(c,q+1.5,.30,520,20+i)
# Attack: encolhe (8), treme enchendo de energia (12-30), salta (31), voa e EXPLODE no alvo (39), cacos caem, cambalhota de volta (42-63), pousa, bamboleia e ri
c=C['Attack']=Clip(96)
c.por(5,barro(.2,300,.9,.3,9),.5,.2);voz(c,10,S5,.3,.70,.80,.40,hi=3000);c.por(10,tom(.72,95,560,[(0,0),(.6,.6),(.97,1),(1,0)],(1,.6,.4,.25),.03),.55,.4);c.por(13,chia(.60,70,150),.8,.3)
for i in range(11):tique(c,12+1.65*i,.28+.03*i,520+14*(i%4)*3,30+i)
c.por(31,som('swing.wav',tom=.70),.8,.3);c.por(31,tom(.28,240,760,[(0,.4),(.8,1),(1,0)],(1,.5,.4,.2),.05),.55,.3);voz(c,31,SA,0,.30,1.35,.8)
c.por(39,som('cannon_02.ogg',tom=.85,fi=.001),1.5,.6);c.por(39,som('bang_06.ogg',tom=.9,fi=.001),1.1,.5);c.por(39,som('sfx100v2_thunder_01.ogg',tom=1.05,fi=.002),.9,.5);c.por(39,tom(.75,150,34,[(0,1),(.4,.7),(1,0)],(1,.6,.3)),1.3,.4);c.por(39,ruido(1.0,90,2600,[(0,1),(.15,.7),(1,0)],0),.95,.5);c.por(40,chia(.42,190,80),1.0,.4);quebra(c,39,1.0);cacos(c,43,63,17,.85)
c.por(45,ruido(.55,250,1800,[(0,0),(.5,1),(1,0)],6),.30,.2);pote(c,63,1.2,315,7);pote(c,74,.6,360,8)
for i,q in enumerate((76.5,79.5,82.3,84.8,87,89,90.7)):tique(c,q,.55-.06*i,480+22*i,50+i)
voz(c,80,SN,9.6,.18,1.55,.60);voz(c,84.5,SN,4.8,.17,1.5,.50);voz(c,89,SN,9.6,.15,1.45,.38)
# Defense: susto, pulinho, encolhe o rosto para dentro com eco de pote, escudo padrao
c=C['Defense']=Clip(30);c.por(1.5,bolha(500,1000,.10),.7,.3);pote(c,13.5,.7,380,4);c.por(12,barro(.30,210,1.3,.2,12),.7,.4);voz(c,13,SN,4.8,.30,.85,.35,hi=1800);escudo(c,13)
# Damage: pancada no barro, lascas, grito, cai (8.5), balanca (15, 20) e pousa (27.5)
c=C['Damage']=Clip(36);c.por(0,som('bang_03.ogg',tom=1.0,fi=.002),.8,.3);quebra(c,0,1.2);cacos(c,3,12,7,.7,60);voz(c,1.5,SA,0,.42,1.5,.95);pote(c,8.7,.9,345,5);tique(c,15,.5,470,61);tique(c,20,.45,500,62);pote(c,27.5,.55,380,6)
# Destroy: golpe, cai (10), bamboleia como moeda cada vez mais rapido (13-45), tomba (55), geme, afunda (62-96)
c=C['Destroy']=Clip(96);c.por(0,som('bang_03.ogg',tom=.92,fi=.002),.9,.4);quebra(c,0,1.3);cacos(c,3,13,8,.7,70);voz(c,1.5,SA,0,.50,1.25,.95);pote(c,10,.9,335,9)
u=np.arange(0,32,.05);w=26*u+.36*u*u
for i in range(1,13):   # um toque a cada meia volta do aro
    q=np.interp(180*i,w,u)+13
    if q<44:tique(c,q,.45+.035*i,440+(i%2)*60,80+i)
c.por(13,ruido(1.0,120,700,[(0,0),(.4,.8),(.9,1),(1,0)],5),.35,.2);voz(c,24,SN,4.8,.35,.95,.40,hi=2600);c.por(45,ruido(.32,180,900,[(0,0),(.8,1),(1,0)]),.45,.2)
pote(c,54.5,1.5,270,10);c.por(54.5,som('sfx100v2_stones_01.ogg',tom=.8),.7,.3);pote(c,58.5,.6,300,11);voz(c,57,'beast_growl_2.wav',0,.75,.95,.75);c.por(60,tom(.95,300,72,[(0,0),(.1,.8),(1,0)],(1,.7,.5,.3),.03),.45,.3)
c.por(63,ruido(1.05,55,420,[(0,0),(.25,1),(.75,.8),(1,0)],8),.55,.2);c.por(66,som('sfx100v2_stones_02.ogg',tom=.55),.4,.3)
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
