# folha de cada clipe em paralelo: bash folhas.sh blend yaw "Clipe:n:quadros ..." 
cd /root/w;i=0;rm -f out/fl_*.jpg
for q in $3;do IFS=: read c n k y <<< "$q"
J=$(python3 -c "
import json,sys
c,n,k,y=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
print(json.dumps([dict(a=c,f=round(n*i/(k-1)),y=y,d=${DD:-2.9},t=[0,-${TY:-.05},.5],u=.25) for i in range(k)]))" $c $n $k ${y:-$2})
CHAO=1 T=1 S=5 ~/venv/bin/python ren.py $1 out/fl_$i.jpg 250 330 "$J" 8 2>&1 | grep -E "Error|error" &
i=$((i+1));[ $((i%4)) = 0 ] && wait;done;wait
ffmpeg -v error -y $(for f in $(ls out/fl_*.jpg);do echo -i $f;done) -filter_complex "$(for ((j=0;j<i;j++));do echo -n "[$j]";done)vstack=$i" out/fl.jpg
