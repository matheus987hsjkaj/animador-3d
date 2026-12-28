cd /root/w;G=$(grep -oP "(?<=^G=').*(?=')" coltomate.sh); P=$(grep -oP "(?<=^P=').*(?=')" coltomate.sh)
for c in Attack Destroy Summon Damage,Defense,Defense_Idle,Idle; do v/bin/python col.py $1 Mystic_Tomato "$G" "$P" $c 2>&1 | grep -E "^COL|Error" & done; wait
