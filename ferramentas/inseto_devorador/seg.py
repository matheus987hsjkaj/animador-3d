# separa o Inseto em partes por distancia na malha, com as linhas escuras do desenho como fronteira: d.npz -> seg.npz
import sys;sys.path.insert(0,'/root/w')
import numpy as np
from riglib import rotula,limpa,A
d=np.load('d.npz');co,E,col,F=d['co'],d['E'],d['col'],d['F'];x,y,z=co.T;a=abs(x);L=x>0
s={}
s['Head']=((z>.86)&(a<.2))|((y<-.10)&(z>.68))
s['Collar']=((a>.15)&(z>.785)&(z<.86))|((y<-.058)&(z>.56)&(z<.67)&(a<.11))|((y>.132)&(z>.60)&(z<.70)&(a<.06))
s['Chest']=(a>.062)&(a<.12)&(z>.53)&(z<.62)&(y>-.05)&(y<.12)
s['Spine']=(a<.036)&(z>.50)&(z<.555)
s['Hips']=((a<.05)&(z>.33)&(z<.46))|((a>.07)&(z>.445)&(z<.51)&(a<.13)&(y<.16))
s['Collar']|=(a>.10)&(z>.69)&(z<.84)&(a<.24)&(y<-.004-(.85-z)*.265)|(a>.10)&(z>.74)&(z<.84)&(a<.24)&(y>.9*(.85-z)+.005)
for S,m in(('L',L),('R',~L)):
    s['Thigh.'+S]=m&(a>.10)&(a<.18)&(z>.33)&(z<.43)&(y>.0)
    s['Shin.'+S]=m&(a>.19)&(a<.30)&(z>.14)&(z<.31)&(y<.10)&(y>-.05)&(col.min(1)<.35)
    s['Shin.'+S]|=m&(a>.215)&(a<.285)&(z>.31)&(z<.385)&(y>-.03)&(y<.055)&(col.max(1)<.35)&(x>-.285)
    s['Foot.'+S]=m&(z<.088)&(y>.035);s['Toes.'+S]=m&(z<.05)&(y<-.02)
    s['UpperArm.'+S]=m&(a>.175)&(a<.23)&(z>.69)&(z<.735)
s['UpperArm.L']|=(x>.215)&(x<.25)&(z>.60)&(z<.66)
s['UpperArm.R']|=(x<-.215)&(x>-.24)&(z>.645)&(z<.67)
s['Forearm.L']=(x>.285)&(x<.35)&(z>.485)&(z<.56);s['Hand.L']=(x>.297)&(z<.43)&(z>.33)
s['Forearm.R']=(x<-.24)&(z>.52)&(z<.60);s['Hand.R']=(x<-.26)&(z>.40)&(z<.47)
lum=col.mean(1);pen=1+9*(np.minimum(lum[E[:,0]],lum[E[:,1]])<.012)
K,l,D=rotula(co,E,s,pen);W=np.eye(len(K))[l];W=limpa(E,W,mn=40);l=W.argmax(1)
for i,k in enumerate(K):print(k,s[k].sum(),(l==i).sum(),co[l==i].min(0).round(3),co[l==i].max(0).round(3))
np.savez('seg.npz',l=l,K=K)
import colorsys
C=A([colorsys.hsv_to_rgb((i*.381)%1,.75,.35+.65*((i*7)%5)/4) for i in range(len(K))])**2.2
src=open('plot.py').read().split("c=co[F].mean(1)")[0]
G={};exec(src,G);G['F']=F;ll=l[F];G['fc']=C[np.where(ll[:,1]==ll[:,2],ll[:,1],ll[:,0])]
v=G['view'];from PIL import Image
I=[v((0,2,1),-1,((-.42,.42),(0,1)),S=800),v((0,2,1),1,((-.42,.42),(0,1)),S=800),v((1,2,0),1,((-.35,.35),(0,1)),co[F].mean(1)[:,0]>0,S=670),v((1,2,0),-1,((-.35,.35),(0,1)),co[F].mean(1)[:,0]<0,S=670)]
S=Image.new('RGB',(sum(i.width for i in I),960));X=0
for i in I:S.paste(i,(X,0));X+=i.width
S.save('seg.png')
