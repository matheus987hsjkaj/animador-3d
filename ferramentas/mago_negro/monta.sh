# anima, exporta, confere o alvo e junta sons + alvo no .glb completo: bash monta.sh PASTA_SAIDA
set -e;R=$(cd "$(dirname "$0")/../.." && pwd);PY=~/venv/bin/python;cd /root/w
$PY $R/ferramentas/mago_negro/anim_mago.py /root/w/mago/out 2>&1 | grep -E "Error|line|FIM"
mkdir -p $R/mago_negro $1;cp mago/out.glb $R/mago_negro/2_Dramatico_Mago_Negro.glb;cp mago/out.blend $R/mago_negro/Mago_Negro.blend
$PY $R/ferramentas/mago_negro/meta.py $R/mago_negro/2_Dramatico_Mago_Negro.glb $R/mago_negro/meta.json
$PY $R/ferramentas/completo/junta.py $R/mago_negro/2_Dramatico_Mago_Negro.glb $R/mago_negro/sons $R/mago_negro/meta.json $1 "Mago Negro"
$PY $R/ferramentas/completo/previa_app.py $1/2_Dramatico_Mago_Negro.html
