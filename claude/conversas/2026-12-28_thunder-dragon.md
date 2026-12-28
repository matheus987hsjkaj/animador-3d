# 2026-12-28: Thunder Dragon, nível normal

- **Pedido:** animar o `thunder dragon.glb` (Tripo) no nível normal, 7 clipes, sem clipe extra.
- **Entrega:** ramo `claude/thunder-dragon-opus56`: `thunder_dragon/` (.glb, .blend, 5 .mp3, prévia), scripts em `ferramentas/thunder_dragon/` e `ferramentas/sons/thunder_dragon.py`.
- **Rig:** refeito, 37 ossos. O modelo vinha com as voltas do corpo e as pontas da asa direita coladas (cortadas e tampadas) e a boca fechada (aberta na linha do lábio, com interior escuro). Forma e cores mantidas; malha de 46.964 para 27.026 triângulos, texturas de 1024.
- **Ataque (escolha nossa):** arcos entre os chifres na carga e sopro de raio azul pela boca, disparo no q38 de 94. A Yugipedia não traz nome de ataque dele.
- **Medido (`confere.py`, código 0):** loops e trocas em 0,0; folga do escudo 0,224 (`Defense`) e 0,245 (`Defense_Idle`); efeitos escondidos nas pontas dos clipes.
- **Encostos que sobraram:** cauda na volta do corpo na queda do `Destroy` (até 76 pares de faces, q36 a q48), no `Summon` (48, q62 a q66) e no `Damage` (36, q10 a q12); a volta de trás no tronco (59, `Destroy` q46). Corpo afunda até 0,024 no chão no impacto do `Destroy`.
- **Pendências:** aprovação do usuário; ouvir os sons; teste no app e no Three.js.
