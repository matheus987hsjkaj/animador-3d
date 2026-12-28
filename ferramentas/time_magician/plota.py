# pontos da malha com grade: python plota.py saida.jpg 'json [{e:[i,j],s:[si,sj],c:"cond",r:[i0,i1,j0,j1]}]'
import sys,json,numpy as np
from PIL import Image,ImageDraw
d=np.load('/root/w/tempo/d.npz');co,col=d['co'],d['col'];x,y,z=co.T;r,g,b=col.T;S=760;im=[]
for q in json.loads(sys.argv[2]):
    i,j=q['e'];m=eval(q['c']);a0,a1,b0,b1=q['r'];k=S/max(a1-a0,b1-b0);I=Image.new('RGB',(S,S),'white');D=ImageDraw.Draw(I);st=q.get('g',.05);P=lambda u,v:((u-a0)*k,S-(v-b0)*k)
    for t in np.arange(np.ceil(a0/st)*st,a1,st):D.line([P(t,b0),P(t,b1)],fill=(215,215,215));D.text((P(t,0)[0]+2,S-12),f'{t:.2f}',fill='black')
    for t in np.arange(np.ceil(b0/st)*st,b1,st):D.line([P(a0,t),P(a1,t)],fill=(215,215,215));D.text((2,P(0,t)[1]-11),f'{t:.2f}',fill='black')
    p=co[m];c=(np.clip(col[m],0,1)**.6*235).astype(int);w=3-i-j
    o=np.argsort(p[:,w]*q.get('f',-1))
    for n in o:u,v=P(p[n,i],p[n,j]);D.ellipse([u-2,v-2,u+2,v+2],fill=tuple(int(t) for t in c[n]))
    D.text((60,4),'xyz'[i]+' x '+'xyz'[j]+'  '+q['c'],fill='black');im.append(I)
C=min(3,len(im));o=Image.new('RGB',(S*C,S*-(-len(im)//C)))
for n,I in enumerate(im):o.paste(I,(n%C*S,n//C*S))
o.save(sys.argv[1],quality=88)
