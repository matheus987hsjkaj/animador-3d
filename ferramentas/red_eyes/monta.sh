# anima, exporta, confere o alvo e junta sons + alvo no .glb completo: bash monta.sh PASTA_SAIDA
set -e;R=$(cd "$(dirname "$0")/../.." && pwd);PY=~/venv/bin/python;N=2_Dramatico_Red_Eyes;cp $R/ferramentas/red_eyes/*.py /root/w/;cd /root/w
$PY anim_red.py red/out 2>&1 | grep -E "Error|line [0-9]|olhos|fora do alcance|baixo"
mkdir -p $R/red_eyes $1;cp red/out.glb $R/red_eyes/$N.glb;cp red/out.blend $R/red_eyes/Red_Eyes.blend
$PY $R/ferramentas/red_eyes/meta.py $R/red_eyes/$N.glb $R/red_eyes/meta.json
$PY $R/ferramentas/completo/junta.py $R/red_eyes/$N.glb $R/red_eyes/sons $R/red_eyes/meta.json $1 "Red-Eyes"
$PY $R/ferramentas/completo/previa_app.py $1/$N.html;$PY tir/salto.py red/out.glb | grep -E "SALTO total|PONTA|escondido" || true
