# Red-Eyes (dramático)
1. Montar `/root/w` com `ferramentas/comum/*`, `escudo.glb` (cópia do Blade Knight), `tir/` (cópia de `ferramentas/tyrant_burst_dragon`) e `red/`.
2. `rig_red.py modelo.fbx` (texturas na pasta `.fbm` ao lado): limpa, reduz e cria o esqueleto. `pesos_red.py` separa cada parte.
3. `ferramentas/sons/red_eyes.py ferramentas/sons/fontes red_eyes/sons`.
4. `monta.sh PASTA`: anima, exporta, confere o alvo e grava o .glb completo e o .html.
5. `colr.sh` mede cruzamentos; `dobra.py`, as juntas; `estica.py BLEND`, a pele esticada (rodar sempre depois de mexer nos pesos ou nas asas).

- A cabeça nasce virada 39 graus: `RAL` em `anim_red.py` alinha com a frente, e a mandíbula gira no eixo `LAT`.
- `liso` em `clipes_red.py` tira o para-e-anda entre as poses.
- As pontas das asas descem até a altura do tronco: não podem cair na regra que prende ao peito (`X<.17` em `pesos_red.py`).
- Ataque: uma batida de asas (q12 a q23), fecha as asas em volta do corpo e no mesmo instante gira duas voltas subindo (`CASULO`, `gi` q21 a q57), com vento (`fx_vento`) e fumaça (`fx_nevoa`), para no ar, abre as asas e cospe a bola no mesmo golpe (q64, acerta no q73) e pousa (q106). O voo (`vo`) move o corpo com o Root parado. Rastro e fitas seguem o peso da bola em `meta.py`. Coreografia e efeitos são criação nossa.
