# 2026-12-28: Tanque Metálico Z (Z-Metal Tank), nível normal

- **Pedido:** animar o `tank metalico z.glb` (Tripo) no nível normal, 7 clipes, sem clipe extra.
- **Entrega:** ramo `claude/tank-metalico-z`: `z_metal_tank/` (.glb, .blend, 5 .mp3, prévia), scripts em `ferramentas/z_metal_tank/` e `ferramentas/sons/z_metal_tank.py`.
- **Rig:** refeito (os pesos do Tripo estavam misturados): corpo, duas laterais (esteira + garras) e duas hastes com mola. A forma e as cores não mudaram; a malha foi reduzida de 52.814 para 30.000 triângulos e as texturas para 1024.
- **Ataque (escolha nossa):** empina, as hastes carregam eletricidade e o olho dispara um raio verde. A página de aparições da Yugipedia não descreve o ataque dele. Usar as hastes como canhões fazia elas entrarem no corpo.
- **Medido (`confere.py`, código 0):** nenhum cruzamento acima do limite, deslize máximo 0,0008 por quadro, loops e trocas em 0,0, folga do escudo 0,071 (`Defense`) e 0,089 (`Defense_Idle`).
- **Escudo:** na altura padrão (centro em 0,5). Como o tanque tem 0,58 de altura, o escudo passa bem acima dele.
- **Pendências:** aprovação do usuário; teste no app e no Three.js.
