# Sagan (Sangan / Critter), nivel normal
- Pedido: animar `sagan.fbx` no nivel normal, 7 clipes, com arquivo de alvo. Entregue, falta aprovar.
- Ataque: "Critter Chop" (クリッター・チョップ), nome visto so em resumo de busca sobre o Duel Links; as paginas recusaram a leitura. Os gestos (salto, golpe com a garra, mortal de volta) e a energia roxa sao escolha nossa.
- Rodar no Windows, na pasta acima desta, com o Blender 5.3 (sem scipy) e Python 3.12 com numpy/scipy/Pillow: `prep2.py`, `plot.py`/`ana.py` (separa membros por cor), `pesos.py`, `rig.py`, `anim_sagan.py` (inclui `clipes_sagan.py` e `fx_sagan.py`), `confere.py`, `sagan.py` (sons), `meta.py`, `pagina.py`. `shim/` traz o PCHIP que falta no Blender. Precisa de `motor.py`, `rot.py` e `escudo.glb` do repositorio.
- Medido: loops e trocas 0; pes sem deslizar acima de 0,003; sem cruzamento de bracos, maos e pes com o corpo; folga do escudo 0,112; alvo testado em 6 posicoes no Three.js, mao a 0,036 do ponto.
- `meta.py` tira o brilho da mao e o rastro da lista de pesos: como filhos do Root, seguem o corpo no salto. Com o peso do `alvo.py` eles se soltam da mao.
- Textura do corpo: 1 de 2048 (0,3 MB) no lugar de 3 de 1024, porque o modelo so tem cor e as ilhas de UV sao muito pequenas.
