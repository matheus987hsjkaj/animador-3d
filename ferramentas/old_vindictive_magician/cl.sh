# closes: bash cl.sh "Clipe:quadro:yaw[:alvoz:dist] ..." cols
cd /root/w;python3 - "$1" > /tmp/cl.json <<'P'
import sys,json
L=[]
for q in sys.argv[1].split():
    p=q.split(':');L.append(dict(a=p[0],f=int(p[1]),y=int(p[2]),t=[0,0,float(p[3]) if len(p)>3 else .6],d=float(p[4]) if len(p)>4 else 2.1,u=.2))
n=4
for k in range(n):json.dump(L[k::n],open(f'/tmp/cl{k}.json','w'))
print(len(L))
P
for k in 0 1 2 3;do SEQ=1 T=1 S=8 ~/venv/bin/python ren.py out/velho.blend /tmp/clp$k 380 460 "$(cat /tmp/cl$k.json)" 2>&1 | grep Error & done;wait
python3 - $(cat /tmp/cl.json) $2 "$1" <<'P'
import sys,subprocess
n,c=int(sys.argv[1]),int(sys.argv[2]);a=['ffmpeg','-v','error','-y']
for i in range(n):a+=['-i',f'/tmp/clp{i%4}.{i//4:03d}.png']
for i in range((-n)%c):a+=['-f','lavfi','-i','color=black:s=380x460:d=.04:r=25']
t=n+(-n)%c;lay='|'.join(f'{i%c*380}_{i//c*460}' for i in range(t))
subprocess.run(a+['-filter_complex',''.join(f'[{i}]' for i in range(t))+f'xstack=inputs={t}:layout={lay}','-frames:v','1','out/cl.jpg'],check=True)
P
