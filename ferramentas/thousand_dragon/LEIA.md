# Thousand Dragon (normal)

Estado: entregue em 2026-12-28, esperando aprovação.

- Ataque: dois jatos de fogo pelas narinas que se juntam no alvo ("Thousand Nose Breath" / "Noxious Nostril Gust"; na estreia ele solta fogo pelas narinas). Fonte: Yugipedia, Card Appearances: Thousand Dragon. Só o texto foi consultado; poses e visual são criação nossa.
- Rodar em `/root/w`, com esta pasta como `T` e o apelido `mil`:
  1. `T/prep_mil.py modelo.fbx` (limpa, reduz, abre a boca)
  2. `T/rig_mil.py` (48 ossos)
  3. `T/anim_mil.py out/t` (usa `clipes_mil` e `fx_mil`)
  4. `confere.py out/t Thousand_Dragon T/colm.sh conf`
  5. `ferramentas/sons/thousand_dragon.py fontes mil/sons`
  6. `alvo.py ... 0,0.42,2.3`, `junta.py` e `previa_app.py` (html para o visualizador do app)
- `estica_mil.py` mede pele esticada. Asa na Defense: no máximo 1,5x. Uma dobra pequena sob o queixo ainda marca ~5x em uma aresta curta (Attack q42, Destroy q45), sem aparecer nas imagens.
- O único contato medido é mandíbula com cabeça, normal com a boca fechada.
