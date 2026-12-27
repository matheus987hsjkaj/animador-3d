# Animar monstros do Yu-Gi-Oh! AR

Responder em português, curto. Seguir a skill `animador-yu-7-clipes`.

## Passos
1. Confirmar o nível: normal, dramático ou super dramático. Se faltar, perguntar.
2. Buscar referências do monstro (carta, anime, mangá) e seguir o jeito dele.
3. Testar o rig com poses fortes e corrigir se deformar mal.
4. Fazer os 7 clipes: Idle, Summon, Attack, Defense, Defense_Idle, Damage, Destroy.
5. Em todos os clipes, medir se armadura, arma ou escudo atravessam o corpo e olhar closes de vários ângulos.
6. Fazer os sons de Summon, Attack, Defense, Damage e Destroy, sincronizados com os movimentos e efeitos.
7. Entregar vídeo de prévia com som, .glb, .blend e os 5 .mp3.

## Regras
- Summon: sempre sobe de dentro da carta.
- Escudo padrão: igual em todos, só em Defense e Defense_Idle. Copiar a malha `Shield_FX` e a animação do osso `fx_shield` de `blade_knight/1_Normal_Blade_Knight.glb`.
- Pés sem deslizar; trocas entre clipes sem pulo.
- Sons: Idle e Defense_Idle não têm som. Nos outros 5, um .mp3 por clipe em `<monstro>/sons/`, com o nome do clipe e a mesma duração (o .glb não leva áudio). Combinar com o monstro.
- Fonte dos sons: buscar primeiro online, só licença livre (CC0 de preferência), conferindo a página de cada um e anotando em `ferramentas/sons/LICENCAS.md`. Se houver som livre do monstro específico, usar. Os sons dos jogos e do anime de Yu-Gi-Oh! são da Konami: não extrair nem usar.
- Som do escudo: igual em todos (função `escudo` de `ferramentas/sons/blue_eyes_ultimate.py`).
- Leve para celular: ~30 mil triângulos, texturas 1024.
- Não gastar créditos de outros serviços (Tripo, vidIQ, Higgsfield, OpenArt) sem autorização.
- Nada no `main` sem teste. PR só se o usuário pedir.
- Aprovado: vai para `Downloads\Modelos 3D\kaiba\rigados\GLB\animados` no PC do usuário. Sem acesso ao PC, dar um comando PowerShell que baixe do GitHub.

## Níveis
| | Normal | Dramático | Super dramático |
|---|---|---|---|
| Summon | 3 s, sem efeitos | ~5 s: círculo, coluna de luz, pose, onda no chão | ~6 s: faíscas, raios, ondas de choque |
| Destroy | cai na carta | ajoelha e afunda | explode e afunda |

Attack: 2 a 4 s, com efeito em todos os níveis, combinando com o monstro. Damage: ~1 s. Monstro leve reage muito; gigante quase não se mexe.

## Ferramentas
- Blender sem janela: `pip install bpy scipy` em um venv.
- `ferramentas/blade_knight/`: exemplo completo, na ordem `a.py`, `rig.py`, `anim.py` + `clipes.py`, `col.py` (mede cruzamentos). Adaptar os caminhos.
- `ferramentas/sons/`: `python blue_eyes_ultimate.py fontes SAIDA` gera os 5 sons (numpy, scipy, ffmpeg). Copiar e adaptar por monstro.
- `ferramentas/visualizar/`: renderiza quadros e vídeo (three.js + Playwright).

## Estado
- Blade Knight (normal): aprovado (animação e sons). Falta testar no app. Sons em `ferramentas/sons/blade_knight.py`.
- Blue-Eyes Ultimate (dramático): entregue; sons aprovados. Falta testar no app. Scripts em `ferramentas/blue_eyes_ultimate/` (ordem: `ext`, `frame`, `maps`, `cen`, `teeth`, `rig`, `anim` + `clipes` + `fx`, `col`).
- Blue-Eyes White Dragon (dramático, mais simples que o Ultimate): aprovado (animação, asas e sons). Falta testar no app. Batida de asas reutilizável: `batida` em `clipes.py` e ponta atrasada (`fol`) em `anim.py`. Scripts em `ferramentas/blue_eyes/` (ordem: `ext`, `cen`, `head`, `cab` (dentes, língua, olhos), `rig`, `anim` + `clipes` + `fx`, `col`); sons em `ferramentas/sons/blue_eyes.py`; vídeo com `ferramentas/visualizar/previa.py`.
- X-Head Cannon (normal, flutua, sem pernas): aprovado (animação e sons). Falta testar no app. Robô: peças separadas nas juntas, com tampa e peso rígido (`rig.py`); UV refeito e pintura assada (`a.py`). Scripts em `ferramentas/x_head_cannon/` (rodar em uma pasta com o modelo original como `x.glb`; ordem: `a`, `rig`, `anim` + `clipes` + `fx`, `col`; `guard` busca uma guarda sem cruzamento); sons em `ferramentas/sons/x_head_cannon.py`.
- Kaiser Sea Horse (normal): aprovado (animação e sons). Falta testar no app. Esqueleto refeito (o original tinha pesos errados). Placas do ombro e da saia encostam de leve no corpo, mais na queda do Destroy. Scripts em `ferramentas/kaiser_sea_horse/`; sons em `ferramentas/sons/kaiser_sea_horse.py`.
- Des Feral Imp (normal): aprovado (animação e sons). Falta testar no app. Esqueleto refeito, boca aberta por corte entre os dentes. Scripts em `ferramentas/des_feral_imp/`; sons em `ferramentas/sons/des_feral_imp.py`.
- Os dois usam `ferramentas/comum/`: juntar tudo em `/root/w`, com `in/kaiser.glb`, `in/feral.glb` e `escudo.glb` (cópia do Blade Knight). Ordem: `prep`, `rig_*`, `anim_*` (inclui `clipes_*`, `fx_*` e `desvio_*.json`), `colk.sh`/`colf.sh` (cruzamentos), `chao` (pés, loops e trocas), `vid` + `visualizar/previa.py` (vídeo sem three.js). `aj`, `sk` e `desv` buscam poses sem cruzamento; `junta` grava o resultado no `desvio_*.json`.
