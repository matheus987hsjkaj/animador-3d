# refaz o Morphing Jar do zero: bash ferramentas/morphing_jar/faz.sh modelo.fbx   (depois de comum/prepara.sh jarro modelo.fbx morphing_jar)
set -e
cd /root/w;P=${PY:-$HOME/venv/bin/python};mkdir -p jarro/fbx jarro/out jarro/sons;[ -n "$1" ] && cp "$1" jarro/fbx/jarro.fbx
$P fbx_in.py jarro/fbx;$P classes_jarro.py;$P prep_jarro.py;$P rig_jarro.py;$P anim_jarro.py jarro/out/Morphing_Jar;$P morphing_jar.py fontes jarro/sons
