# roda.sh [glb] : anima e mostra so o que importa
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P w/anim_sagan.py -- out/1_Normal_Sagan $([ "$1" = glb ] || echo sem_glb) > w/anim.log 2>&1
grep -E "^pe|^braco|perna fora|Error|error|FIM|line " w/anim.log | cut -c1-700
