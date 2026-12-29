# Copycat (nível normal): como refazer

`bash ferramentas/copycat/faz.sh copycat.fbx SAIDA` faz tudo e termina com a conferência (sai com 1 se algo falhar).

- `rig_cc.py` + `rig_cc2.py`: peças por cor e posição, cadeias da capa (5 de 3 ossos), aba da túnica, chapéu, pontas da faixa, argolas e dedos. `rig_cc.py ver` pinta os pesos em `cc/ver.blend`.
- `anim_cc.py`: o espelho nunca entra na cabeça (a mão empurra o espelho para a frente), a capa abre na hora para o cotovelo, e o pano respeita o chão (`piso`).
- `clipes_cc.py`: poses dos 7 clipes. `fx_cc.py`: efeitos do ataque.
- `colr.py SAIDA.blend 2 [Clipes]`: cruzamentos entre partes em poucos segundos.
- Site: `python ferramentas/visualizar/monta_site.py SITE.html modelo.glb "Copycat" index.html`.
