import sys,json,glob,os
from PIL import Image,ImageDraw
pre,cols,out=sys.argv[1],int(sys.argv[2]),sys.argv[3];L=json.load(open(sys.argv[4]));fs=[f'{pre}_{i:03d}.jpg' for i in range(len(L))];a=[Image.open(f) for f in fs];w,h=a[0].size
S=Image.new('RGB',(w*cols,h*-(-len(a)//cols)))
for i,(im,q) in enumerate(zip(a,L)):ImageDraw.Draw(im).text((5,4),str(q.get('n') or f"{q.get('a','')} q{q.get('f','')} y{q.get('y',0)}"),fill='white');S.paste(im,(i%cols*w,i//cols*h))
S.save(out,quality=88);[os.remove(f) for f in fs]
