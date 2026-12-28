# 2026-12-28: Thunder Dragon, nível normal

- **Pedido:** animar o `thunder dragon.glb` (Tripo) no nível normal, 7 clipes, sem clipe extra.
- **Entrega:** ramo `claude/thunder-dragon-opus56`: `thunder_dragon/` (.glb, .blend, 5 .mp3, prévia), scripts em `ferramentas/thunder_dragon/` e `ferramentas/sons/thunder_dragon.py`.
- **Rig:** refeito, 37 ossos. O modelo vinha com as voltas do corpo e as pontas da asa direita coladas (cortadas e tampadas) e a boca fechada (aberta na linha do lábio, com interior escuro). Forma e cores mantidas; malha de 46.964 para 26.965 triângulos, texturas de 1024.
- **Ataque (escolha nossa):** arcos entre os chifres na carga e sopro de raio laranja pela boca (era azul; o usuário escolheu a cor da carta), disparo no q38 de 94. A Yugipedia não traz nome de ataque dele.
- **Medido (`confere.py`, código 0):** loops e trocas em 0,0; folga do escudo 0,224 (`Defense`) e 0,245 (`Defense_Idle`); efeitos escondidos nas pontas dos clipes.
- **Encostos que sobraram:** cauda na volta do corpo na queda do `Destroy` (até 76 pares de faces, q36 a q48), no `Summon` (48, q62 a q66) e no `Damage` (36, q10 a q12); a volta de trás no tronco (59, `Destroy` q46). Corpo afunda até 0,024 no chão no impacto do `Destroy`.
- **Correção pedida (28/12):** o usuário recusou os rasgos das asas, que vinham do modelo do Tripo, e mandou a carta como referência. A membrana foi fechada nas duas asas (`asas_trovao.py`), pintada com a cor em volta. **Para os próximos (inferido, ele não disse como regra):** furo que vem do Tripo e não está na carta deve ser defeito; perguntar ou corrigir. A asa direita subiu 3° para não encostar no corpo no `Idle`.
- **Pisca corrigido:** entre dois quadros (jogo a 60 por segundo) o efeito escondido vinha do meio do corpo até a boca e aparecia fora do lugar. Agora ele espera no lugar do quadro vizinho (`anim_trovao.py`, função `fx`). Os scripts de efeito do Chaos Emperor, Des Feral Imp e La Jinn usam a mesma posição de espera; falta conferir neles.
- **Aprovado pelo usuário em 27/12/2026, 23:31 (horário de São Paulo).**
- **Pendências:** teste no app e no Three.js. O salto dos efeitos nos outros monstros é assunto de outra tarefa, se o usuário quiser.
