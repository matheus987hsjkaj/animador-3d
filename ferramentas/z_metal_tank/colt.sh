# Z-Metal Tank: cruzamentos por clipe. uso (em /root/w): bash colt.sh [arquivo.blend]
cd /root/w
G='{"corpo":["Body"],"podL":["Pod.L"],"podR":["Pod.R"],"gunL":["Gun.L"],"gunR":["Gun.R"]}'
P='[["gunL","corpo"],["gunR","corpo"],["gunL","podL"],["gunR","podR"],["gunL","gunR"],["corpo","podL"],["corpo","podR"],["gunL","podR"],["gunR","podL"]]'
for c in Idle,Defense Defense_Idle,Damage Summon,Destroy Attack; do ~/venv/bin/python col.py ${1:-tank/out/tank.blend} Z_Metal_Tank "$G" "$P" $c 2>&1 | grep -E "^COL|Error" & done; wait
