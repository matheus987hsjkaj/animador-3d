# 2026-12-28: Twin-Headed Thunder Dragon, nível normal

- **Pedido:** o usuário mandou o `twin thunder dragon.glb` (Tripo) e escreveu "normal". 7 clipes, sem clipe extra.
- **Entrega:** ramo `claude/twin-thunder-dragon` do `animador-3d`: `twin_headed_thunder_dragon/` (.glb, .blend, 5 .mp3, prévia), scripts em `ferramentas/twin_headed_thunder_dragon/` e `ferramentas/sons/twin_headed_thunder_dragon.py`.
- **Modelo:** duas pernas, chifre no focinho, uma boca normal e outra nas costas (como na carta). Malha fechada, sem rasgo nem furo. De 46.778 para 29.900 triângulos no corpo, texturas de 1024. Forma e cores mantidas.
- **Rig:** refeito, 30 ossos; as duas bocas abrem e fecham.
- **Ataque:** o chifre junta eletricidade, ela salta para a boca das costas e sai um raio (disparo no q37 de 90, 41%). Base: o texto oficial do Two-Mouth Darkruler, carta de mesmo desenho e outra cor, diz isso. Nenhuma fonte achada dá nome de ataque a este monstro. Raio amarelo, conferido na imagem da carta no banco de dados da Konami. Escolha nossa: ritmo, estouro no alvo e arcos no chão.
- **Clipes (quadros):** Idle 120, Summon 92, Attack 90, Defense 30, Defense_Idle 60, Damage 35, Destroy 94.
- **Medido (`confere.py`, código 0):** 2,76 MB, 31.668 triângulos, 74 juntas; loops e trocas em 0,0; folga do escudo 0,16 (`Defense`) e 0,22 (`Defense_Idle`); pés sem deslizar, menos na queda do `Destroy`; nenhum efeito visível na ponta dos clipes nem piscando fora do lugar.
- **Juntas (`juntas.py`):** a primeira queda do `Destroy` dobrava o tornozelo até 97° para o lado; foi refeita e agora nenhuma junta da perna gira mais de 50° em relação ao modelo parado.
- **Sobras:** cabeça encosta na perna direita no `Destroy` q20 (13 pares de faces); a boca de cima roça a cabeça ao fechar (8 pares, `Summon` q50 e `Defense` q14); na queda, os pés escorregam e a ponta da cauda entra 0,012 no chão.
- **Three.js:** o arquivo carregou no r188 e os 7 clipes tocaram, sem desenhar na tela.
- **Aprovação:** o usuário respondeu "aprovado" em 2026-12-28, 10:07 (horário de São Paulo).
- **Pendências:** teste no app; o usuário não comentou os sons.
