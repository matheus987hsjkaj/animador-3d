# Quimera (normal)
1. Montar `/root/w` com `ferramentas/comum/*`, `escudo.glb` (cópia do Blade Knight), `tir/` (cópia de `ferramentas/tyrant_burst_dragon`) e os arquivos desta pasta.
2. `rig_quimera.py modelo.glb`: aproveita os pesos do modelo, refaz a cauda e separa as asas do corpo.
3. `anim_quimera.py qui/out` (inclui `clipes_quimera.py` e `fx_quimera.py`), `../sons/quimera.py fontes SAIDA`, `meta.py GLB META`, `completo/junta.py`, `completo/previa_app.py`.
4. Medir: `col.py` com `colq.sh`, `chao.py` (quatro patas), `esc.py`, `estica.py`, `tir/salto.py`.

- A cabeça da cobra vinha presa à perna de trás e esticava. As penas tinham peso do corpo.
- O modelo vem no meio de um passo, com uma pata no ar: `APO` e `CASA` põem as quatro no chão.
- Ataque: bote com batida de asas (acerta no q41) e rajada de vento. Coreografia e efeitos são criação nossa.
- Leve contato: juba do leão com a pata direita no pouso do ataque e na saída da carta.
