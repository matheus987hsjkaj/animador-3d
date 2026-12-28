# Animar monstros do Yu-Gi-Oh! AR

Responder em português, curto. Seguir a skill `animador-yu-7-clipes`.

## Passos
Fazer tudo em uma passada só e perguntar só o que travar o trabalho.
1. Nível: normal, dramático ou super dramático. Se faltar, perguntar.
2. Ao mesmo tempo:
   - Referências do monstro (sempre): carta, anime, mangá e jogos. Na Yugipedia, ver "Card Appearances" do monstro e "Attack and effect names". Seguir o jeito e o ataque dele.
   - Preparar o ambiente e olhar o modelo: textura de frente, lado, costas e cabeça, e pesos do esqueleto.
3. Partir do monstro pronto mais parecido (tabela em Ferramentas). Não começar do zero.
4. Rig: se os pesos originais forem ruins, refazer o esqueleto direto, sem tentar remendar.
5. Escrever os 7 clipes, os efeitos e os sons de uma vez: Idle, Summon, Attack, Defense, Defense_Idle, Damage, Destroy. Os sons rodam em paralelo com a animação.
6. Rodar `confere.py`: mede tudo e gera `folha.jpg` e `closes.jpg`. Olhar as duas imagens, juntar todas as correções e rodar de novo. Entregar só sem "FALHOU" e sem cruzamento, deslize ou pulo novo.
7. Entregar o .glb para o usuário conferir no site dele. Guardar também o .blend e os 5 .mp3. Vídeo de prévia só se ele pedir.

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
- Ambiente: `python3 -m venv ~/venv && ~/venv/bin/pip install bpy scipy Pillow` (pedir o ok do usuário para instalar).
- Pasta de trabalho: `bash ferramentas/comum/prepara.sh APELIDO modelo.glb MONSTRO_PARECIDO` monta tudo em `/root/w`. Rodar de lá.
- Ordem: `rig_*.py`, `anim_*.py SAIDA` (inclui `clipes_*` e `fx_*`; grava .blend e .glb), `confere.py SAIDA MALHA colX.sh PASTA`.
- `confere.py` (~1 min, em paralelo): cruzamentos, pés, loops, trocas, folga do escudo, .glb e imagens. `YAW` e `DIST` mudam a câmera.
- `aj.py APELIDO POSE segundos` procura uma pose sem cruzamento. Rodar várias poses em paralelo; os limites de cada monstro ficam em `VAR`.
- `rot.py`: rotação em Python puro usada pelo `motor.py`. Mesmo resultado do scipy, 2 a 3 vezes mais rápido.
- Sons: `python MONSTRO.py fontes SAIDA` (em `ferramentas/sons/`). Copiar o do monstro parecido e adaptar.
- Vídeo, só se pedirem: `vid.py` + `visualizar/previa.py` (mais de 10 min para os 7 clipes).

| Monstro novo | Partir de |
|---|---|
| Dragão ou bicho com asas, cauda ou juba | `chaos_emperor_dragon` |
| Humanoide com arma ou armadura | `kaiser_sea_horse` |
| Fera ou demônio pequeno | `des_feral_imp` |
| Robô ou máquina de peças soltas | `x_head_cannon` |
| Três cabeças | `blue_eyes_ultimate` |

## Estado
- Blade Knight (normal): aprovado (animação e sons). Falta testar no app. Sons em `ferramentas/sons/blade_knight.py`.
- Blue-Eyes Ultimate (dramático): entregue; sons aprovados. Falta testar no app. Scripts em `ferramentas/blue_eyes_ultimate/` (ordem: `ext`, `frame`, `maps`, `cen`, `teeth`, `rig`, `anim` + `clipes` + `fx`, `col`).
- Blue-Eyes White Dragon (dramático, mais simples que o Ultimate): aprovado (animação, asas e sons). Falta testar no app. Batida de asas reutilizável: `batida` em `clipes.py` e ponta atrasada (`fol`) em `anim.py`. Scripts em `ferramentas/blue_eyes/` (ordem: `ext`, `cen`, `head`, `cab` (dentes, língua, olhos), `rig`, `anim` + `clipes` + `fx`, `col`); sons em `ferramentas/sons/blue_eyes.py`; vídeo com `ferramentas/visualizar/previa.py`.
- X-Head Cannon (normal, flutua, sem pernas): aprovado (animação e sons). Falta testar no app. Robô: peças separadas nas juntas, com tampa e peso rígido (`rig.py`); UV refeito e pintura assada (`a.py`). Scripts em `ferramentas/x_head_cannon/` (rodar em uma pasta com o modelo original como `x.glb`; ordem: `a`, `rig`, `anim` + `clipes` + `fx`, `col`; `guard` busca uma guarda sem cruzamento); sons em `ferramentas/sons/x_head_cannon.py`.
- Kaiser Sea Horse (normal): aprovado (animação e sons). Falta testar no app. Esqueleto refeito (o original tinha pesos errados). Placas do ombro e da saia encostam de leve no corpo, mais na queda do Destroy. Scripts em `ferramentas/kaiser_sea_horse/`; sons em `ferramentas/sons/kaiser_sea_horse.py`.
- Des Feral Imp (normal): aprovado (animação e sons). Falta testar no app. Esqueleto refeito, boca aberta por corte entre os dentes. Scripts em `ferramentas/des_feral_imp/`; sons em `ferramentas/sons/des_feral_imp.py`.
- Breaker the Magical Warrior (arquivo `magician warrior.glb`; normal; espada, escudo, capa em duas metades e tabardo): entregue, falta aprovação e teste no app. Ataque: a pedra da espada brilha e ele dá três cortes seguidos, cada um solta uma lâmina de energia (no episódio 162 ele ataca várias vezes com Berserker Soul, e a espada solta uma lâmina de energia no efeito Mana Break); a cor roxa é escolha nossa. Esqueleto refeito em `rig_mago.py`; a faixa dourada do peitoral é rígida, para não esticar na axila. A espada e o escudo são guiados por vetores no mundo (`sd`, `se`, `sn`, `su`), e o escudo gira em volta do punho (o modelo não tem mão esquerda, só o punho liso). Capa e tabardo não entram no chão (`BAR` em `anim_mago.py`). `pose_mago.py` desenha poses soltas ou quadros de um clipe sem gravar; `giro.py` acha ossos que pulam de um quadro para o outro. Scripts em `ferramentas/breaker_the_magical_warrior/` (apelido `mago`, malha `Breaker`; ordem: `prep_mago`, `rig_mago`, `anim_mago`, `confere` com `colm.sh`); sons em `ferramentas/sons/breaker_the_magical_warrior.py`.
- Os dois usam `ferramentas/comum/`: juntar tudo em `/root/w`, com `in/kaiser.glb`, `in/feral.glb` e `escudo.glb` (cópia do Blade Knight). Ordem: `prep`, `rig_*`, `anim_*` (inclui `clipes_*`, `fx_*` e `desvio_*.json`), `colk.sh`/`colf.sh` (cruzamentos), `chao` (pés, loops e trocas). `aj`, `sk` e `desv` buscam poses sem cruzamento; `junta` grava o resultado no `desvio_*.json`.
- Chaos Emperor Dragon (normal): aprovado. Ataque: sopro de fogo que deixa chamas no chão ("Cemetery of Fire", o efeito dele no anime). Asas fecham na frente na defesa. Esqueleto refeito em `pesos_caos.py`. Scripts em `ferramentas/chaos_emperor_dragon/`; sons em `ferramentas/sons/chaos_emperor_dragon.py`.
- La Jinn the Mystical Genie of the Lamp (normal, flutua, cauda de fumaça): aprovado. Ataque: sopro de chamas pela boca (como no anime contra o Joey e no mangá), com fumaça verde. Boca aberta por corte na linha dos lábios e punho solto da cauda em `rig_genio.py`; pesos em `pesos_genio.py`. Braço esquerdo nasce para trás: na guarda fica recolhido, porque estica se vier para a frente. `estica.py` mede pele esticada; `aj.py` e `desv.py` desta pasta também evitam isso (apagar o clipe do `desvio_genio.json` antes de rodar `desv`). Scripts em `ferramentas/la_jinn/` (apelido `genio`); sons em `ferramentas/sons/la_jinn.py`.
- Battle Ox / Touro Guerreiro (normal, humanoide com machado na mão esquerda): aprovado (animação e sons entregues juntos, sem ajuste pedido). Falta testar no app. Esqueleto refeito (os pesos do Tripo misturavam peito, ombreiras e quadril); casco é um osso só (`Foot`), sem `Toes`. Ataque: machadada no chão ("Axe Slam Attack", o nome na Yugipedia), com rachadura até o alvo. O machado é dado no mundo por `aw` (inclina, rola, gira); `punho.py` mede o punho e a altura da lâmina e `braco.py` acusa cotovelo dobrado para fora. `salto.py` acusa efeito que anda enquanto aparece ou some; `estica.py` mede pele esticada; `tres.mjs` toca os clipes no Three.js sem desenhar (precisa de `npm install three`). Scripts em `ferramentas/battle_ox/` (apelido `touro`, malha `Battle_Ox`; ordem: `prep`, `rig_touro`, `anim_touro`, `confere` com `colt.sh`); sons em `ferramentas/sons/battle_ox.py`.
