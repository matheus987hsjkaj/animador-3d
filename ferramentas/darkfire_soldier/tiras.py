# tiras em paralelo: python tiras.py blend saida.jpg W H cols 'lista ren.py'
import sys,json,subprocess,os
from PIL import Image
F,O,W,H,C,L=sys.argv[1:7];L=json.loads(L);C=int(C);N=4;R=[L[i::N] for i in range(N)];env={**os.environ,'T':'1','S':os.environ.get('S','8')}
p=[subprocess.Popen([sys.executable,'/root/w/ren.py',F,f'{O}.{i}.jpg',W,H,json.dumps(r),'1'],env=env,stdout=-3,stderr=-3) for i,r in enumerate(R) if r];[q.wait() for q in p]
W,H=int(W),int(H);S=Image.new('RGB',(W*C,H*-(-len(L)//C)));im=[Image.open(f'{O}.{i}.jpg') if r else None for i,r in enumerate(R)]
for j in range(len(L)):S.paste(im[j%N].crop((0,j//N*H,W,j//N*H+H)),(j%C*W,j//C*H))
S.save(O,quality=90);[os.remove(f'{O}.{i}.jpg') for i,r in enumerate(R) if r]
