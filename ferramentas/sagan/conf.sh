B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe";i=0
for c in Idle Defense_Idle,Damage,Defense Attack Destroy Summon;do "$B" -b --factory-startup -P w/confere.py -- out/1_Normal_Sagan.blend $c > w/c$i.log 2>&1 & i=$((i+1));done;wait
grep -hE "topo|CHAO|CRUZ|Error" w/c[0-4].log
