# Sons do Mago Negro (Idle e Defense_Idle ficam mudos): magia sintetizada (coro grave, sinos, succao, implosao), tecido, cajado e voz (gravacoes CC0). uso: python mago_negro.py PASTA_FONTES PASTA_SAIDA
import os
_k=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kaiser_sea_horse.py')).read();exec(_k.split('\nC={}')[0])   # mesmas funcoes de base, com o escudo padrao
def coro(d,f,env,g=(1,1.5,2,3)):   # vozes graves e escuras, desafinadas de leve
    n=int(d*SR);t=np.arange(n)/SR;x=np.zeros(n)
    for i,h in enumerate(g):
        for k in range(3):v=f*h*(1+rng.normal(0,.004));ph=2*np.pi*np.cumsum(v*(1+.006*np.sin(2*np.pi*(4.2+k*.5)*t+rng.random()*6)))/SR;x+=sum(np.sin(ph*m)*np.exp(-((v*m-650)/420)**2) for m in range(1,9))/(1+i*.5)+.25*np.sin(ph)
    x/=np.sqrt((x**2).mean())*4;return x*np.interp(t/d,*zip(*env))
def sino(d,f,g=1.):   # cristal: parciais de sino
    t=np.arange(int(d*SR))/SR;return borda(g*.25*sum(a*np.sin(2*np.pi*f*h*t+i)*np.exp(-t*(3+2.2*i)) for i,(h,a) in enumerate(((1,1),(2.76,.6),(5.4,.35),(8.93,.18)))),.002,.05)
def arpejo(c,q,notas,passo_=2.,g=.3,rev=.9):
    for i,f in enumerate(notas):c.por(q+i*passo_,sino(.9,f),g,rev)
def giro(c,q,n,t0,g):   # cajado cortando o ar em voltas
    for i in range(n):c.por(q+i*t0,som('swing.wav',tom=.72+.05*i),g,.25);c.por(q+i*t0,ruido(t0/30*1.3,300,2200,[(0,0),(.45,1),(1,0)]),g*.45,.3)
def pano(c,q,g,t=1.):c.por(q,ruido(.32/t,250,3200,[(0,0),(.2,1),(.5,.35),(1,0)],17),.30*g,.2)
def pisa(c,q,g):c.por(q,som('stomp_01.ogg',tom=1.35),.40*g,.3);c.por(q,som('step_metal_2.ogg',tom=.8,hi=2600),.28*g,.3)
def toca(c,q,g):c.por(q,som('metal_hit_03.ogg',tom=.75,hi=3500),.34*g,.5);c.por(q,som('stomp_01.ogg',tom=1.6),.30*g,.3)   # base do cajado no chao
def vozm(c,q,n,t,g):c.por(q,som(n,tom=t,lo=120,hi=4200),g,.45)
MENOR=(440,523.3,622.3,740,880)
C={}
# Summon: circulo acende (0), sobe da carta (4-76), pousa (80), gira o cajado (84-99), aponta a palma (101)
c=C['Summon']=Clip(150)
arpejo(c,1,MENOR[:4],3,.28);c.por(2,coro(3.0,82.4,[(0,0),(.25,.6),(.8,1),(1,0)]),.62,.6);c.por(6,ruido(2.5,60,480,[(0,0),(.35,.6),(.88,1),(1,0)],9),.50,.3);c.por(10,ruido(2.3,900,5200,[(0,0),(.5,.4),(.9,1),(1,0)],5),.20,.6);c.por(8,som('sfx100v2_stones_01.ogg',tom=.6),.22,.3)
arpejo(c,40,(880,1046.5,1244.5,1480),5,.14);c.por(75,ruido(.6,60,700,[(0,1),(1,0)]),.45,.5);pisa(c,76,.7);toca(c,80,.7);pano(c,80,.7)
giro(c,83,2,7.5,.62);c.por(101,som('bang_03.ogg',tom=.8,hi=1800,fi=.002),.50,.6);c.por(101,ruido(1.1,90,1500,[(0,1),(.25,.6),(1,0)]),.55,.7);c.por(100,coro(1.5,110,[(0,0),(.08,1),(.4,.6),(1,0)],(1,1.189,1.5,2)),.62,.8);c.por(101,sino(1.6,880),.50,1.);c.por(102,sino(1.4,1318),.28,1.);pisa(c,102,.7);pano(c,131,.6);pisa(c,142,.35)
# Attack: leque (10-26), flutua e carrega (28-47), dispara (48), esfera voa (48-59), implosao (59-78), onda final (78)
c=C['Attack']=Clip(108)
pano(c,3,.7);giro(c,9,3,5.6,.60);arpejo(c,26,MENOR,3,.22)
c.por(28,coro(.70,98,[(0,0),(.6,.7),(.97,1),(1,0)],(1,1.189,1.5,2)),.62,.5);c.por(28,tom(.68,140,1150,[(0,0),(.6,.5),(.97,1),(1,0)],(1,.5,.35,.2),.02),.34,.5);c.por(28,ruido(.68,500,6500,[(0,0),(.7,.45),(.98,1),(1,0)],14),.42,.3);c.por(36,som('overloading.wav',d=.42,tom=1.0,lo=200),.26,.4)
vozm(c,43,'giant2.wav',1.22,.60);c.por(48,som('cannon_02.ogg',tom=.95,fi=.002),.60,.5);c.por(48,tom(.42,1700,190,[(0,1),(.5,.55),(1,0)],(1,.6,.35,.2)),.46,.6);c.por(48,ruido(.42,350,4500,[(0,.8),(.5,.7),(.95,1),(1,0)],20),.50,.4)
c.por(59,som('bang_06.ogg',tom=.62,fi=.002),1.0,.6);c.por(59,som('sfx100v2_thunder_01.ogg',tom=.9,d=1.3),.62,.5);c.por(59,ruido(.75,40,380,[(0,1),(.5,.7),(1,0)],13),.90,.3);c.por(60,coro(.66,73.4,[(0,.4),(.3,1),(.9,.8),(1,0)],(1,1.414,2,2.83)),.62,.7);c.por(66,ruido(.42,600,7000,[(0,0),(.8,.6),(1,1)],24),.38,.3)
c.por(78,som('bang_03.ogg',tom=.75,fi=.002),.75,.7);c.por(78,ruido(.95,80,1800,[(0,1),(.2,.55),(1,0)]),.62,.8);c.por(78,sino(1.,622),.34,1.);pano(c,84,.6);pisa(c,89,.6);toca(c,98,.35)
# Defense: dois passos (9 e 15), escudo padrao
c=C['Defense']=Clip(30);pano(c,2,.9);pisa(c,9,.55);pisa(c,15,.6);toca(c,14,.4);escudo(c,13)
# Damage: pancada, gemido, passo para tras (8) e volta (26)
c=C['Damage']=Clip(34);c.por(0,som('bang_03.ogg',tom=1.05,hi=2600,fi=.002),.80,.4);c.por(0,som('metal_slam_01.ogg',.04,tom=1.2,fi=.002),.42,.3);c.por(0,tom(.3,900,180,[(0,1),(1,0)],(1,.5,.3)),.30,.6);vozm(c,2,'giant1.wav',1.18,.80);pano(c,3,.9);pisa(c,8,.7);pano(c,17,.5);pisa(c,26,.35)
# Destroy: golpe, cambaleia (9, 19), grito (30), joelho (49), circulo abre (55) e afunda (67-115)
c=C['Destroy']=Clip(118);c.por(0,som('bang_03.ogg',tom=.9,hi=2600,fi=.002),.90,.5);c.por(0,som('metal_slam_01.ogg',.04,tom=1.,fi=.002),.50,.3);c.por(0,tom(.35,900,150,[(0,1),(1,0)],(1,.5,.3)),.32,.6);vozm(c,2,'giant5.wav',1.15,.80);pano(c,3,.9)
pisa(c,9,.7);pisa(c,19,.6);toca(c,20,.6);vozm(c,28,'giant4.wav',1.1,.55);pano(c,40,.7);pisa(c,49,1.1);toca(c,49,1.);c.por(50,ruido(.6,60,600,[(0,1),(1,0)]),.40,.5)
c.por(54,coro(2.0,73.4,[(0,0),(.25,1),(.7,.8),(1,0)],(1,1.189,1.5,2)),.62,.8);arpejo(c,56,MENOR[::-1],6,.24);c.por(64,ruido(1.65,50,420,[(0,0),(.3,1),(.75,.8),(1,0)],9),.55,.3);c.por(66,ruido(1.5,900,5000,[(0,0),(.3,1),(1,0)],5),.18,.7);c.por(70,som('sfx100v2_stones_02.ogg',tom=.6),.22,.3);c.por(98,sino(.66,440),.22,1.)
exec('# nivel'+_k.split('# nivel')[1])
