# junta sons e alvo no .glb completo e gera a previa: bash monta.sh (depois de anim_velho.py out/velho)
R=/home/user/animador-3d;M=$R/old_vindictive_magician;N=1_Normal_Old_Vindictive_Magician;cd /root/w;mkdir -p tmp pronto;set -e
cp out/velho.glb tmp/$N.glb;~/venv/bin/python $R/ferramentas/alvo/alvo.py tmp/$N.glb 0,0.42,2.3 $M/meta.json
python3 $R/ferramentas/completo/junta.py tmp/$N.glb $M/sons $M/meta.json pronto "Old Vindictive Magician";python3 $R/ferramentas/magician_of_faith/previa_app.py pronto/$N.html
