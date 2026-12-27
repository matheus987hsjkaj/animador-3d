# Animador 3D: monstros do Yu-Gi-Oh! AR

Responder em português, curto. Usar a skill `animador-yu-7-clipes` (regras do app e nomes dos clipes).

## Regras combinadas com o usuário
- Sempre os 7 clipes: Idle, Summon, Attack, Defense, Defense_Idle, Damage, Destroy.
- Summon: o monstro SEMPRE sobe de dentro da carta.
- O usuário diz o nível (normal, dramático ou super dramático) antes de cada monstro. Se faltar, perguntar.
- Antes de animar: buscar referências do monstro (carta, anime, mangá) e ser coerente com elas. Se o rig for ruim, corrigir.
- Escudo padrão azul-claro igual em todos: aparece só em Defense e Defense_Idle.
- Antes de entregar: medir cruzamento de malhas (armadura/pernas, arma, escudo) em TODOS os clipes e ver closes de vários ângulos.
- Entregar: vídeo de prévia dos 7 clipes, .glb e .blend.
- Nada no `main` sem teste. PR só com pedido explícito. O repositório é público (visto em 2026-12-27).
- Não gastar créditos de serviços externos (vidIQ, Tripo, Higgsfield, OpenArt) sem autorização.
- Aprovados vão para `Downloads\Modelos 3D\kaiba\rigados\GLB\animados` no PC do usuário. Se a sessão não acessar o PC, dar um comando PowerShell que baixe o .glb do GitHub (link fixado no commit) e confira o SHA-256.

## Níveis (medidos nos exemplos do usuário)
| | Normal (Cabeça de Dragão) | Dramático (Soldado do Lustro Negro) | Super dramático (Obelisco) |
|---|---|---|---|
| Summon | 3,0 s, sem efeitos | 5,2 s: círculo, coluna de luz, olhos, golpe, onda, poeira | 6,2 s: faíscas, subida pesada, raios, ondas |
| Attack | 4,0 s: raio pela boca | 2,3 s: corte com rastro | 2,8 s: carrega, avança 1,4x a altura, soco |
| Damage | 1,2 s: jogado para trás | 1,2 s: recua | 1,0 s: quase não se abala |
| Destroy | 3,0 s: cai na carta | 3,2 s: ajoelha e afunda | 2,0 s: explode e afunda |
| Idle | 2 s | 2 s | 4 s |

O nível muda principalmente o Summon. O ataque tem efeito em todos e combina com o monstro. Leve reage muito; gigante quase não se mexe.

## Escudo padrão
Pegar a malha `Shield_FX` de `blade_knight/1_Normal_Blade_Knight.glb`. Para monstro de altura ~1: centro a 0,4 à frente e 0,5 de altura, ~0,45 x 0,59. Surge em ~0,2 s, passa a 1,08 em ~0,67 s e assenta em 1,0 em ~0,9 s (curva `shT/shS` em `anim.py`). No Defense_Idle pulsa 2%.

## Ferramentas
- Blender sem janela: `python3 -m venv DIR && DIR/bin/pip install bpy scipy` (testado com bpy 5.3.1). Se não houver acesso ao PC, trabalhar assim.
- `ferramentas/blade_knight/`: exemplo completo. Ordem: `a.py` (limpa e reduz a malha), `rig.py` (ossos e pesos), `anim.py` + `clipes.py` (poses, IK, efeitos, exportação), `col.py` (mede cruzamentos), `purge.py` (limpa o .blend).
- `ferramentas/visualizar/`: three.js + Playwright. `run.js` mede os clipes, `clip.js` faz folhas de quadros, `vid.js` grava quadros, `pose.js` testa o rig. Precisa de `npm i three`, dos .glb em `m/` e das pastas `out/` e `fr/`.
- Os scripts usam as pastas `w/` e `v/` do scratchpad antigo: adaptar os caminhos. O `anim.py` lia o escudo do .glb do Soldado (`v/m/d.glb`), que não está aqui: usar o escudo do Blade Knight.

## Estado
- [x] Blade Knight, normal: aprovado em 2026-12-27. Falta testar no app de AR e no celular.
- [ ] Armor Fortress: ver `ESTADO.md` (o .blend está só no PC do usuário).
- [ ] Limpar a pasta BlenderIA no PC: aguarda acesso ou a lista de arquivos; só apagar com aprovação.
