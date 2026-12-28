# junta os quadros e os sons na previa: python monta_jarro.py PASTA_QUADROS PASTA_SONS saida.mp4
import sys,os,subprocess as sp,numpy as np
from PIL import Image,ImageDraw,ImageFont
D,S,O=sys.argv[1:4];L=[('Summon',92),('Idle',120),('Attack',96),('Damage',36),('Defense',30),('Defense_Idle',60),('Destroy',96)];SR=44100;a=[];im=[]
for c,n in L:
    k=round((n+1)/30*SR);x=np.zeros(k,'f4')
    if os.path.exists(f'{S}/{c}.wav'):y=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{S}/{c}.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'f4')[:k];x[:len(y)]=y
    a.append(x);im+=[(c,f'{D}/{c}_{f:03d}.jpg') for f in range(n+1)]
np.concatenate(a).tofile(D+'/a.f32');f=ImageFont.load_default(20);w,h=Image.open(im[0][1]).size
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-f','f32le','-ar',str(SR),'-ac','1','-i',D+'/a.f32','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',O],stdin=sp.PIPE)
for c,q in im:i=Image.open(q).convert('RGB');ImageDraw.Draw(i).text((14,10),c,fill='white',font=f);p.stdin.write(i.tobytes())
p.stdin.close();sys.exit(p.wait())
