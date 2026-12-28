# r.sh arquivo json saida cols W H : divide em 3 processos
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
python - "$2" <<'P'
import json,sys
L=json.load(open(sys.argv[1]));n=3
for k in range(n):json.dump(L[k::n],open(f'{sys.argv[1]}.{k}','w'))
P
for k in 0 1 2;do "$B" -b --factory-startup -P w/ren.py -- $1 $2_$k $5 $6 $2.$k > $2.$k.log 2>&1 & done;wait
python - "$2" <<'P'
import json,sys,os
L=json.load(open(sys.argv[1]))
for i in range(len(L)):os.replace(f'{sys.argv[1]}_{i%3}_{i//3:03d}.jpg',f'{sys.argv[1]}_{i:03d}.jpg')
P
python w/junta.py $2 $4 $3 $2; grep -h -i "error" $2.*.log|head -5; rm -f $2.[012] $2.[012].log
