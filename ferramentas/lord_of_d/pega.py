# acha o cilindro livre dentro de cada garra (eixo, centro e palma usados em MAO de anim_lord.py). rodar depois do rig_lord.py
import numpy as np
A=np.array;d=np.load('v2.npz');co,F,l=d['co'],d['F'],d['lab'];nm=[str(k) for k in d['names']];dn=A(nm)[l]
nz=lambda v:v/np.linalg.norm(v)
for s,WR in(('L',A([.19,.025,.48])),('R',A([-.16,-.168,.703]))):
    m=A([k.endswith('.'+s) and (k.startswith('Dedo') or k.startswith('Hand')) for k in dn]);P=co[m]
    base=lambda k:co[dn==f'Dedo{k}.{s}'].mean(0)
    ax0=nz({'R':A([-.183,-.219,.69])-A([-.132,-.22,.748]),'L':A([.214,.064,.443])-A([.202,.001,.425])}[s]);tips=[co[dn==f'Dedo{k}.{s}'] for k in range(5)]
    best=[]
    f=A([base(k) for k in(1,2,3,4)]).mean(0);th=base(0)
    for da in np.linspace(-9,9,3):
     for db in np.linspace(-9,9,3):
      u=nz(np.cross(ax0,f-WR));w=np.cross(ax0,u);ax=nz(ax0+np.tan(np.radians(da))*u+np.tan(np.radians(db))*w)
      e1=nz(np.cross(ax,[.3,.2,1]));e2=np.cross(ax,e1);c0=(f+th)/2
      p2=np.c_[(P-c0)@e1,(P-c0)@e2]
      for a in np.linspace(-.03,.03,13):
       for b in np.linspace(-.03,.03,13):
        q=p2-[a,b];r=np.hypot(*q.T);an=np.sort(np.arctan2(q[:,1],q[:,0]));gap=np.diff(np.r_[an,an[0]+2*np.pi]).max()
        # envolvido: abertura angular < 150 graus
        if gap<np.radians(150):best.append((r.min(),gap,ax,c0+e1*a+e2*b))
    best.sort(key=lambda t:-t[0])
    for r,g,ax,c in best[:3]:
        c=c+ax*((f-c)@ax);print(s,'raio livre',r.round(4),'abertura',np.degrees(g).round(),'eixo',ax.round(3),'centro',c.round(3),'mao dir',nz(f-WR).round(2),'palma',nz(c-f-ax*((c-f)@ax)).round(2))
