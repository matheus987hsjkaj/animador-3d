# refaz o Hane-Hane do zero: bash faz.sh modelo.fbx   (dentro de /root/w, depois de comum/prepara.sh hane modelo.fbx hane_hane)
set -e
cd /root/w;P=${PY:-$HOME/venv/bin/python};mkdir -p hane/fbx hane/out hane/sons;[ -n "$1" ] && cp "$1" hane/fbx/hane.fbx
$P fbx_in.py hane/fbx;$P classes_hane.py;$P prep_hane.py;$P rig_hane.py
$P hane_hane.py fontes hane/sons & s=$!
$P anim_hane.py hane/out/Hane_Hane;wait $s
