# Red-Eyes (dramático)
1. Montar `/root/w` com `ferramentas/comum/*`, `escudo.glb` (cópia do Blade Knight), `tir/` (cópia de `ferramentas/tyrant_burst_dragon`) e `red/`.
2. `rig_red.py modelo.fbx` (texturas na pasta `.fbm` ao lado): limpa, reduz e cria o esqueleto. `pesos_red.py` separa cada parte.
3. `ferramentas/sons/red_eyes.py ferramentas/sons/fontes red_eyes/sons`.
4. `monta.sh PASTA`: anima, exporta, confere o alvo e grava o .glb completo e o .html.
5. `colr.sh` mede cruzamentos; `dobra.py`, as juntas.

- A cabeça nasce virada 39 graus: `RAL` em `anim_red.py` alinha com a frente, e a mandíbula gira no eixo `LAT`.
- `liso` em `clipes_red.py` tira o para-e-anda entre as poses.
- Ataque: bola de fogo única (sai no q50, acerta no q58). Coreografia e efeitos são criação nossa.
