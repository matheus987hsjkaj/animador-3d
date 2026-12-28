# cruzamentos dos 7 clipes em paralelo: bash colhane4.sh arquivo.blend
cd /root/w;. ./colhane.sh
for c in Attack Destroy Summon Damage,Defense,Defense_Idle,Idle; do v/bin/python col.py $1 Hane_Hane "$G" "$P" $c 2>&1 | grep -E "^COL|Error" & done; wait
