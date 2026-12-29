#!/bin/bash
# refaz o Darkfire Soldier do zero: bash ferramentas/darkfire_soldier/faz.sh "Darkfire Soldier.fbx"   (saida em /root/w/out e /root/w/sons; precisa de ~/venv com bpy scipy Pillow)
set -o pipefail;export PYTHONHASHSEED=0;AQ=$(cd "$(dirname "$0")/../.." && pwd);PY=~/venv/bin/python;mkdir -p /root/w/{in,s,dfs,out,sons}
cp "$AQ"/ferramentas/comum/* /root/w/;cp "$AQ"/ferramentas/darkfire_soldier/* /root/w/s/;cp /root/w/s/{cold.sh,salto.py,glbcheck.py,vel.py} /root/w/;[ "$1" -ef /root/w/in/dfs.fbx ] || cp "$1" /root/w/in/dfs.fbx;cp "$AQ"/blade_knight/1_Normal_Blade_Knight.glb /root/w/escudo.glb;cd /root/w
F() { grep -v -E "WARN|Deprec|use_nodes|INFO|^$|ERROR|Failed|Info:|Read blend|EGL Error"; }
R() { echo "== $*";"$PY" "$@" 2>&1 | F;r=${PIPESTATUS[0]};[ $r = 0 ] || { echo "PAROU: $1 saida $r";exit $r; }; }
R -I s/prep_dfs.py in/dfs.fbx;R s/corte_dfs.py;R s/rig_dfs.py;R s/sim_fogo.py dfs/fogo.npz;R s/fogo_dfs.py;R s/anim_dfs.py out/dfs
R "$AQ"/ferramentas/sons/darkfire_soldier.py "$AQ"/ferramentas/sons/fontes sons & S=$!
R confere.py out/dfs Darkfire_Soldier cold.sh out;R salto.py out/dfs.glb;R glbcheck.py out/dfs.glb;R s/emenda.py out/dfs.glb;R vel.py out/dfs.blend Darkfire_Soldier
wait $S || { echo "PAROU: sons";exit 1; };echo "tudo pronto, saida 0"
