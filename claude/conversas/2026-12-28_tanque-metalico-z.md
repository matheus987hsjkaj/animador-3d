# 2026-12-28: Tanque Metálico Z (Z-Metal Tank), nível normal

- **Pedido:** animar o `tank metalico z.glb` (Tripo) no nível normal, 7 clipes, sem clipe extra.
- **Entrega:** ramo `claude/tank-metalico-z`: `z_metal_tank/` (.glb, .blend, 5 .mp3, prévia), scripts em `ferramentas/z_metal_tank/` e `ferramentas/sons/z_metal_tank.py`.
- **Rig:** refeito (os pesos do Tripo estavam misturados): corpo, duas laterais (esteira + garras) e duas hastes com mola. A forma e as cores não mudaram; a malha foi reduzida de 52.814 para 30.000 triângulos e as texturas para 1024.
- **Ataque (escolha nossa):** empina, as hastes carregam eletricidade e o olho dispara um raio verde. A página de aparições da Yugipedia não descreve o ataque dele. Usar as hastes como canhões fazia elas entrarem no corpo.
- **Medido (`confere.py`, código 0):** nenhum cruzamento acima do limite, deslize máximo 0,0008 por quadro, loops e trocas em 0,0, folga do escudo 0,071 (`Defense`) e 0,089 (`Defense_Idle`).
- **Escudo:** na altura padrão (centro em 0,5). Como o tanque tem 0,58 de altura, o escudo passa bem acima dele.
- **Pendências:** aprovação do usuário; teste no app e no Three.js.

## Segunda versão: ataque com canhões

- **Resposta do usuário:** "ficou otimo", mas o ataque original abre as partes azuis dos braços e dali saem canhões como os do X-Head Cannon.
- **Referência:** a Pixiv Encyclopedia descreve dois canhões, um de cada lado. Nenhuma página achada descreve os painéis abrindo; isso veio do usuário. As imagens do anime na Yugipedia não abriram neste ambiente.
- **Attack novo (104 quadros):** painéis abrem (q6 a q14), canhões sobem e miram (q15 a q24), cano estica (q28), salvas no q42 e no q56, tudo recolhe e fecha (q67 a q95). O raio verde do olho saiu.
- **Modelo:** painel recortado no vinco da textura, com dobradiça atrás; canhão tirado do `X_Head_Cannon.blend`, com 1.003 triângulos. Fechado, o painel fica no lugar original. Corpo com 30.258 triângulos; arquivo com 30.996.
- **Medido:** `confere.py` com código 0 e nenhum cruzamento acima do limite; painel aberto sem tocar a lateral (`painel.py`).
- **Aprovação:** o usuário respondeu "aprovado" em 2026-12-27, 23:16 (horário de São Paulo).
- **Pendências:** teste no app e no Three.js.
