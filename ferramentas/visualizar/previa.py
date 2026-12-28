# junta quadros (fr/Clipe_000.jpg) e sons em um video. uso: python previa.py PASTA_QUADROS PASTA_SONS SAIDA.mp4
import sys,subprocess,os
FR,SN,OUT=sys.argv[1:4];L=['Summon','Idle','Attack','Damage','Defense','Defense_Idle','Destroy'];tmp=OUT+'.txt';sil=[];inp=[];k=0;fl=[]
L+=sorted({x.rsplit('_',1)[0] for x in os.listdir(FR)}-set(L))   # clipe extra no fim
with open(tmp,'w') as f:
    for c in L:
        q=sorted(x for x in os.listdir(FR) if x.rsplit('_',1)[0]==c)
        for x in q:f.write(f"file '{os.path.abspath(FR)}/{x}'\nduration {1/30:.6f}\n")
        p=f'{SN}/{c}.mp3'
        if os.path.exists(p):inp+=['-i',p];fl.append(f"[{len(fl)+1}:a]aresample=44100,adelay={round(k/30*1000)}:all=1[a{len(fl)}]")
        k+=len(q)
n=len(fl);g=';'.join(fl)+';'+''.join(f'[a{i}]' for i in range(n))+f'amix={n}:normalize=0,apad[a]'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',tmp,*inp,'-filter_complex',g,'-map','0:v','-map','[a]','-r','30','-t',f'{k/30:.3f}','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',OUT],check=True);os.remove(tmp);print(k/30,'s')
