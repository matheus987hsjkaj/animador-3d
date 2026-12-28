# Magician Girl (nível normal): como refazer

Pasta de trabalho: `bash ferramentas/comum/prepara.sh mg "magician girl.glb" magician_girl`, depois `cd /root/w && mkdir -p mg`.

1. `python prep_mg.py in/mg.glb mg`: limpa e reduz para cerca de 30 mil triângulos, mantendo os 2 materiais.
2. `python cores_mg.py mg/prep.blend mg/base.npz`, `python rig_mg.py corta`, `python cores_mg.py mg/b.blend mg/base_b.npz`, `python rig_mg.py`: solta o cabelo do pescoço e faz os pesos novos.
3. `python anim_mg.py SAIDA`: 7 clipes e efeitos (`clipes_mg.py`, `fx_mg.py`, `desvio_mg.json`).
4. `python confere.py SAIDA Magician_Girl colmg.sh PASTA`: conferência.
5. `python magician_girl.py fontes PASTA` (em `ferramentas/sons/`): os 5 sons.

`desvmg.py CLIPE R|L quadros` procura desvios que tiram cruzamentos do braço ou do cajado e grava em `/tmp`; as camadas ficam em `desvio_mg.json`.

`perna.py` procura a posição do pé direito erguido sem encostar na outra perna (poses do giro).

`bracos.py` mostra a dobra do cotovelo, o giro do antebraço e o punho de cada clipe; `pes.py CLIPE` mostra a altura e o escorregão das botas.

Site para ver: `python ferramentas/visualizar/monta_site.py SITE.html modelo.glb "Nome" index.html` põe o modelo dentro de uma cópia do Monster Motion Lab, aberto no Idle. `node pagina.mjs index.html` (com `jsdom`) confere sem navegador que a página carrega e toca os clipes; não mostra imagem.
