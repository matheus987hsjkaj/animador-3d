# 2026-12-28: Tyrant Burst Dragon, nível dramático

**Estado:** aprovado pelo usuário em 2026-12-28, 10:06 (horário de São Paulo). Não testado no app nem no Three.js.

- **Pedido:** `tyrant busrt dragon.glb` (Tripo) com a frase "dramatico normal". Lido como nível dramático, não super dramático; dito a ele no chat, sem resposta até a entrega.
- **Onde está:** ramo `claude/tyrant-burst-dragon` do `animador-3d`, pasta `tyrant_burst_dragon/` (.glb, .blend, 5 .mp3, prévia). Scripts em `ferramentas/tyrant_burst_dragon/` e `ferramentas/sons/tyrant_burst_dragon.py`.
- **Clipes (quadros):** Idle 120, Summon 150, Attack 110, Defense 30, Defense_Idle 60, Damage 33, Destroy 118.
- **Referência:** no anime (episódio 167) ele não ataca, vira equipamento do Blue-Eyes; nenhuma página achada traz nome de ataque. Da carta: asas de luz dourada, joia azul acesa na testa, raios de luz entre nuvens. Do efeito da carta: 3 ataques.
- **Ataque (escolha nossa):** asas acendem, joia carrega, três rajadas de luz pela boca no q46 (42%), q58 e q70; a terceira é maior.
- **Rig:** refeito, 51 ossos; os pesos do Tripo misturavam pescoço, chifres e asas. A malha veio fechada, sem rasgo nas asas, e com a boca já aberta. De 49.864 para 28.600 triângulos no corpo, texturas de 1024.
- **Medido no arquivo final:** `confere.py` com código 0 e nenhum FALHOU; 4,0 MB, 29.794 triângulos, 103 juntas; loops e trocas em 0,0; nenhum deslize de pé acima de 0,003; folga do escudo 0,201; `salto.py` com 0 efeitos piscando fora do lugar; cotovelo desvia no máximo 18° para o lado.
- **Encostos que sobraram:** braço direito na coxa (até 13 pares de faces, `Summon` q76 a q84 e `Defense` q16; 7 no `Destroy` q22) e ponta da cauda nas costas (11, `Attack` q48).
- **Pendência:** teste no app.
