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
| Corpo redondo sem pernas, que quica e rola | `mystic_tomato` |
| Pote ou objeto com o rosto dentro, que apoia num aro | `morphing_jar` |
| Cabeça flutuante com arma e mãos soltas no ar | `hane_hane` |

## Estado
- Blade Knight (normal): aprovado (animação e sons). Falta testar no app. Sons em `ferramentas/sons/blade_knight.py`.
- Blue-Eyes Ultimate (dramático): entregue; sons aprovados. Falta testar no app. Scripts em `ferramentas/blue_eyes_ultimate/` (ordem: `ext`, `frame`, `maps`, `cen`, `teeth`, `rig`, `anim` + `clipes` + `fx`, `col`).
- Blue-Eyes White Dragon (dramático, mais simples que o Ultimate): aprovado (animação, asas e sons). Falta testar no app. Batida de asas reutilizável: `batida` em `clipes.py` e ponta atrasada (`fol`) em `anim.py`. Scripts em `ferramentas/blue_eyes/` (ordem: `ext`, `cen`, `head`, `cab` (dentes, língua, olhos), `rig`, `anim` + `clipes` + `fx`, `col`); sons em `ferramentas/sons/blue_eyes.py`; vídeo com `ferramentas/visualizar/previa.py`.
- X-Head Cannon (normal, flutua, sem pernas): aprovado (animação e sons). Falta testar no app. Robô: peças separadas nas juntas, com tampa e peso rígido (`rig.py`); UV refeito e pintura assada (`a.py`). Scripts em `ferramentas/x_head_cannon/` (rodar em uma pasta com o modelo original como `x.glb`; ordem: `a`, `rig`, `anim` + `clipes` + `fx`, `col`; `guard` busca uma guarda sem cruzamento); sons em `ferramentas/sons/x_head_cannon.py`.
- Kaiser Sea Horse (normal): aprovado (animação e sons). Falta testar no app. Esqueleto refeito (o original tinha pesos errados). Placas do ombro e da saia encostam de leve no corpo, mais na queda do Destroy. Scripts em `ferramentas/kaiser_sea_horse/`; sons em `ferramentas/sons/kaiser_sea_horse.py`.
- Des Feral Imp (normal): aprovado (animação e sons). Falta testar no app. Esqueleto refeito, boca aberta por corte entre os dentes. Scripts em `ferramentas/des_feral_imp/`; sons em `ferramentas/sons/des_feral_imp.py`.
- Os dois usam `ferramentas/comum/`: juntar tudo em `/root/w`, com `in/kaiser.glb`, `in/feral.glb` e `escudo.glb` (cópia do Blade Knight). Ordem: `prep`, `rig_*`, `anim_*` (inclui `clipes_*`, `fx_*` e `desvio_*.json`), `colk.sh`/`colf.sh` (cruzamentos), `chao` (pés, loops e trocas). `aj`, `sk` e `desv` buscam poses sem cruzamento; `junta` grava o resultado no `desvio_*.json`.
- Chaos Emperor Dragon (normal): aprovado. Ataque: sopro de fogo que deixa chamas no chão ("Cemetery of Fire", o efeito dele no anime). Asas fecham na frente na defesa. Esqueleto refeito em `pesos_caos.py`. Scripts em `ferramentas/chaos_emperor_dragon/`; sons em `ferramentas/sons/chaos_emperor_dragon.py`.
- La Jinn the Mystical Genie of the Lamp (normal, flutua, cauda de fumaça): aprovado. Ataque: sopro de chamas pela boca (como no anime contra o Joey e no mangá), com fumaça verde. Boca aberta por corte na linha dos lábios e punho solto da cauda em `rig_genio.py`; pesos em `pesos_genio.py`. Braço esquerdo nasce para trás: na guarda fica recolhido, porque estica se vier para a frente. `estica.py` mede pele esticada; `aj.py` e `desv.py` desta pasta também evitam isso (apagar o clipe do `desvio_genio.json` antes de rodar `desv`). Scripts em `ferramentas/la_jinn/` (apelido `genio`); sons em `ferramentas/sons/la_jinn.py`.
- Time Magician (normal, corpo redondo de relógio, cajado na mão direita): entregue, aguardando aprovação. Falta testar no app. Veio em `.fbx` sem ossos: `fbx_in.py` importa e `prep_tempo.py` limpa, junta rugosidade e metal num mapa só e reduz para 30 mil triângulos. Pernas quase não existem (o sapato encosta na engrenagem), então ele se move em saltos: `pulo` tira corpo e pés do chão juntos, e o quadril não pode se afastar mais de ~0,05 dos pés. `gy` gira o monstro inteiro; `lf` prende os pés ao corpo na queda; os braços têm um osso `Elbow` para dobrar como mangueira. Ataque e efeitos são criação nossa. `estica_tudo.py` mede pele esticada em todos os clipes. Scripts em `ferramentas/time_magician/` (pasta de trabalho `tempo`, malha `Time_Magician`; ordem: `fbx_in`, `prep_tempo`, `rig_tempo`, `anim_tempo`, `confere` com `coltempo.sh`); sons em `ferramentas/sons/time_magician.py`.
- Mystic Tomato (normal, corpo redondo sem pernas): entregue, aguardando aprovação. Falta testar no app. Veio em `.fbx` sem ossos, com a frente em +X (`classes_tomate.py` gira) e só a textura de cor. A pedido do usuário o corpo foi arredondado antes do rig: `forma_tomate.py` dá a cada direção a partir do centro uma escala própria, então a malha não se cruza e o relevo do rosto fica. `prep_tomate.py` corta os dentes que vieram colados na língua, troca a mancha dourada do fundo da boca pelo vermelho vizinho e reduz para 30 mil triângulos. Achatar e esticar é só translação de ossos (`Base`, `Head`, `Jaw`, `Side.L/R`, `Back`), sem escala. `solve` apoia o ponto mais baixo no chão sozinho e `trava` (em `clipes_tomate.py`) tira o deslize do apoio. Ataque e efeitos são criação nossa: nas fontes ele nunca ataca. Scripts em `ferramentas/mystic_tomato/` (pasta de trabalho `tomate`, com o arquivo em `tomate/fbx/`; ordem: `fbx_in` gravando em `tomate/bruto.blend`, `classes`, `partes`, `forma`, `prep`, `rig`, `anim`, `confere_tomate` com `coltomate.sh`); sons em `ferramentas/sons/mystic_tomato.py`.
- Morphing Jar (normal, pote de barro com olho e dentes dentro): entregue, aguardando aprovação. Falta testar no app. Veio em `.fbx` sem ossos, com a frente em +X e a base inclinada 23 graus; `classes_jarro.py` gira, assenta o aro da base na carta e fecha 9 bordas abertas. `prep_jarro.py` corta a fileira de dentes de cima da de baixo (vieram coladas) e reduz para 30 mil triângulos. O barro incha, achata e inclina o pescoço só com translação e giro de ossos, sem escala; o rosto (`Face`) sobe e afunda, e o fundo preto do pote estica junto. `Lid.T`/`Lid.B` fecham o olho e `Iris`/`Globo` recolhem para nada atravessar. Bamboleio: canais `wa`/`wp` em `clipes_jarro.py`; `trava` soma o deslize em passos curtos porque o ponto de apoio corre pelo aro. Em voo, `cz` manda na altura do centro. Ataque do anime (episódio 37): sai da carta e explode no meio dos inimigos; aqui o corpo inteiro voa até Z = 1,8 e volta. Scripts em `ferramentas/morphing_jar/` (pasta de trabalho `jarro`; `faz.sh` refaz tudo; conferência: `confere_jarro` com `coljarro.sh`, `DIST=2.6`); sons em `ferramentas/sons/morphing_jar.py`.
- Hane-Hane (normal, cabeça flutuante com gola de penas, machado e dois punhos soltos): entregue, aguardando aprovação. Falta testar no app. Veio em `.fbx` sem ossos, com a frente em +X; `classes_hane.py` gira e solda. `prep_hane.py` tira 44 migalhas soltas, corta os dois punhos do cabo (vieram fundidos), completa o cabo por dentro deles com um cilindro e reduz para 30 mil triângulos, então os punhos correm no cabo (`hs`) e giram nele (`hg`). A gola são 10 gomos com dobradiça (`go` fecha, `gw` faz a onda). O machado tem orientação própria (`ao`: inclina, rola, gira, torce). O nariz só dobra para fora, com limite em `quadro`, para não entrar nos dentes. Não achei ataque dele no anime: o corte com três lâminas de luz e o redemoinho de penas são criação nossa. Scripts em `ferramentas/hane_hane/` (apelido `hane`; `faz.sh` refaz tudo); sons em `ferramentas/sons/hane_hane.py`.
