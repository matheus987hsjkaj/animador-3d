# junta os quadros e os sons na previa: python monta_jack.py pasta_quadros pasta_sons saida.mp4
import sys,os,glob,subprocess,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont
D,S,O=sys.argv[1:4];SR=44100;a=[];T=os.path.join(os.path.dirname(O) or '.','_seq');os.makedirs(T,exist_ok=True);n=0;F=ImageFont.load_default(20)
for c in('Summon','Idle','Attack','Damage','Defense','Defense_Idle','Destroy'):
    q=sorted(glob.glob(f'{D}/{c}_???.jpg'));x=np.zeros(round(len(q)/30*SR),'f4')
    if os.path.exists(f'{S}/{c}.mp3'):
        y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}/{c}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4');m=min(len(x),len(y));x[:m]=y[:m]
    a.append(x)
    for f in q:im=Image.open(f);ImageDraw.Draw(im).text((14,10),c,fill=(235,235,245),font=F);im.save(f'{T}/{n:05d}.jpg',quality=94);n+=1
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{T}/%05d.jpg','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',O],input=np.concatenate(a).tobytes(),check=True);print(n,'quadros',round(n/30,2),'s')
