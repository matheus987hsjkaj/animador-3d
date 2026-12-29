# Baby Dragon (nível normal): como refazer

1. Copiar para `/root/w`: `ferramentas/comum/*`, `ferramentas/baby_dragon/*` e `blade_knight/1_Normal_Blade_Knight.glb` como `escudo.glb`.
2. `cd /root/w && PY=~/venv/bin/python bash faz.sh "baby dragon.fbx"`: limpa e reduz (`prep_baby.py`), faz o esqueleto e os pesos (`rig_baby.py`), os 7 clipes e os efeitos (`anim_baby.py`, `clipes_baby.py`, `fx_baby.py`).
3. `python confere.py baby/1_Normal_Baby_Dragon Baby_Dragon colbaby.sh saida`, `python salto.py ARQUIVO.glb` e `python pes_baby.py ARQUIVO.blend`: conferência.
4. `python ferramentas/sons/baby_dragon.py ferramentas/sons/fontes PASTA`: os 5 sons.

- `TESTE='[dict(aL=(0,16,-80)), ...]' python anim_baby.py baby/pose sem_fx sem_glb` grava poses soltas para experimentar.
- `busca_baby.py GUARD` procura um braço sem cruzamento perto da pose atual.
- O cotovelo é dobradiça: `eL`/`eR` só dobram para a frente e para cima.
- `Belly` é filho de `Root` e segue a coluna; ele muda de escala para o dragão respirar e encher a barriga.
- O modelo vem na ponta dos pés; a sola é girada cerca de 21° para ficar reta no chão.
- Ele voa em todos os clipes (`vo=1`: pernas penduradas no quadril) e só cai no `Destroy` (`vo=0`, sentado na carta).
- `voa()` em `clipes_baby.py` soma a batida das asas; `fa` é a força e `wu`/`ws` dizem onde a asa está no alto da batida. No começo de cada ciclo tudo vale zero, e por isso os clipes emendam.
