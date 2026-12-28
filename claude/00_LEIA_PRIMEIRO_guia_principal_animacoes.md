# Guia principal de animações

Leia este arquivo antes de animar qualquer monstro. Ele diz como um monstro pronto tem que ficar. O passo a passo de trabalho (ambiente, scripts, ordem) está no `CLAUDE.md`, na raiz do repositório `animador-3d` (hoje no ramo `claude/wonderful-carson-yglm4y`, ainda não no `main`). Notas de cada entrega ficam em `claude/conversas/`.

Escrito em 2026-12-28 a partir dos 4 exemplos enviados pelo usuário:

| Nível | Arquivo |
|---|---|
| Normal | `1_Normal_La_Jinn.glb`, `1_Normal_Kaiser_Sea_Horse.glb` |
| Dramático | `2_Dramatico_Blue_Eyes.glb`, `2_Dramatico_Blue_Eyes_Ultimate.glb` |

## De onde vem cada afirmação

- **[medido]**: tirado dos 4 `.glb`, quadro a quadro, a 30 quadros por segundo.
- **[script]**: lido no código de `ferramentas/`, não no `.glb`.
- **[regra]**: está no `CLAUDE.md`.
- **[suposição]**: conclusão minha, ainda sem teste. Trate como ponto de partida.

As tabelas são todas **[medido]**. Distâncias estão em unidades do arquivo; o monstro tem quase 1 de altura. "% da altura" e "alturas/s" usam a altura da pose base de cada um. A velocidade é a dos vértices mais rápidos do corpo (percentil 95). `q` é quadro.

**Limite da amostra:** são 2 exemplos por nível. Conferi durações, efeitos e escudo também nos outros 4 normais do repositório (Blade Knight, X-Head Cannon, Chaos Emperor Dragon, Des Feral Imp). O super dramático não tem exemplo, então este guia não o cobre.

## 1. O que separa normal de dramático

**A diferença está no `Summon` e no `Destroy`.** `Defense`, `Defense_Idle` e `Damage` são praticamente iguais nos dois níveis, e o `Attack` tem a mesma estrutura.

| | Normal | Dramático |
|---|---|---|
| `Summon` | 3,07 s, nenhum efeito | 4,73 e 5,50 s, com círculo, coluna de luz, ondas e faíscas |
| Subida no `Summon` | 40 e 41 quadros, sai de −1,06 e −1,12 | 69 e 82 quadros, sai de −1,45 |
| `Destroy` | 3,00 e 3,33 s; no máximo gotas do golpe, até o q12 | 3,73 e 4,27 s; círculo, coluna, ondas e faíscas enquanto afunda |
| `Attack` | 2,60 e 3,20 s | 3,53 e 4,07 s |
| `Damage` | 1,13 e 1,20 s | 1,07 e 1,13 s |
| Força dos golpes (pico no `Attack`) | 5,0 e 7,4 alturas/s | 5,6 e 7,0 alturas/s |

Dramático não quer dizer mexer mais rápido. Quer dizer mais tempo e mais efeito na entrada e na saída.

Nos outros 4 normais: `Summon` de 3,00 a 3,07 s e sempre sem efeito; `Destroy` de 3,00 a 3,33 s; `Attack` de 2,27 a 3,53 s; `Damage` de 1,13 a 1,20 s; `Defense` 1,00 s; `Defense_Idle` 2,00 s. O padrão normal se repete nos 6. Três desses 4 soltam faíscas no golpe do `Damage` e do `Destroy`, até o q12 ou q16; no `Destroy` do X-Head Cannon elas vão até o q51.

## 2. O arquivo .glb

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| Tamanho | 2,80 MB | 2,65 MB | 3,96 MB | 8,58 MB |
| Triângulos, total | 27.990 | 30.684 | 28.006 | 34.920 |
| Triângulos, só o corpo | 27.224 | 30.000 | 26.090 | 29.872 |
| Vértices do corpo | 24.798 | 27.906 | 20.864 | 28.516 |
| Juntas: corpo + efeitos | 34 + 69 | 30 + 26 | 53 + 33 | 63 + 65 |
| Altura na pose base | 0,977 | 0,975 | 0,927 | 0,992 |
| Largura × profundidade na pose base | 0,67 × 0,79 | 0,66 × 0,35 | 0,96 × 1,06 | 1,76 × 1,03 |
| Texturas do corpo | 3 de 1024, JPEG, 0,27 MB | 3 de 1024, JPEG, 0,34 MB | 3 de 1024, JPEG, 0,87 MB | 3 de 1024, PNG, 4,36 MB |
| Materiais | 11 | 9 | 14 | 14 |

Igual nos 4 **[medido]**:

- **7 clipes com estes nomes exatos:** `Idle`, `Summon`, `Attack`, `Defense`, `Defense_Idle`, `Damage`, `Destroy`.
- **30 quadros por segundo.** Canal que se mexe tem uma chave por quadro, `LINEAR`. Canal parado tem 2 chaves, `STEP`. Nenhum canal `STEP` varia.
- **Todo clipe traz translação, rotação e escala de todas as juntas**, inclusive dos efeitos. É isso que apaga os efeitos quando o clipe troca.
- **Um só esqueleto** para corpo, efeitos e escudo. A raiz não tem deslocamento, giro nem escala.
- **Y para cima, frente em +Z, chão em Y = 0**, com o monstro sobre a origem.
- **No máximo 4 pesos por vértice**, somando 1. Efeitos e escudo usam peso rígido, 1 osso por peça.
- **Nada de morph target, câmera ou luz.** Boca abre por osso (`Jaw`).
- **Única extensão:** `KHR_materials_emissive_strength`, para o brilho dos efeitos.

### Hierarquia

```
<Monstro>_Rig
├─ malhas: corpo, FX_*, Shield_FX
└─ Root                  sobe no Summon, desce no Destroy; parado nos outros 5
   ├─ Hips               único osso do corpo que também translada
   │  ├─ Spine > Chest > pescoço > Head > Jaw
   │  │          └─ Shoulder > UpperArm > Forearm > Hand   (.L e .R)
   │  ├─ Thigh > Shin > Foot (> Toes)                      (.L e .R)
   │  └─ cauda, saia e outras partes soltas
   └─ fx_*               todos os efeitos e o fx_shield são filhos diretos de Root
```

As asas (`Wing1` a `Wing6`) saem do `Chest`. No Ultimate, cada cabeça tem a própria cadeia: `NeckC1..4 > HeadC > JawC`, e o mesmo com `L` e `R`. A arma do Kaiser (`Lance`) é filha da mão.

## 3. Duração dos clipes

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| `Idle` | 4,00 s (120 q) | 3,00 s (90 q) | 4,00 s (120 q) | 4,00 s (120 q) |
| `Summon` | 3,07 s (92 q) | 3,07 s (92 q) | 4,73 s (142 q) | 5,50 s (165 q) |
| `Attack` | 3,20 s (96 q) | 2,60 s (78 q) | 3,53 s (106 q) | 4,07 s (122 q) |
| `Defense` | 1,00 s (30 q) | 1,00 s (30 q) | 1,00 s (30 q) | 1,07 s (32 q) |
| `Defense_Idle` | 2,00 s (60 q) | 2,00 s (60 q) | 2,00 s (60 q) | 2,00 s (60 q) |
| `Damage` | 1,13 s (34 q) | 1,20 s (36 q) | 1,07 s (32 q) | 1,13 s (34 q) |
| `Destroy` | 3,33 s (100 q) | 3,00 s (90 q) | 3,73 s (112 q) | 4,27 s (128 q) |

## 4. Clipe por clipe

### Idle e Defense_Idle

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| `Idle`: duração | 4,00 s | 3,00 s | 4,00 s | 4,00 s |
| `Idle`: velocidade típica (alturas/s) | 0,11 | 0,03 | 0,41 | 0,08 |
| `Defense_Idle`: duração | 2,00 s | 2,00 s | 2,00 s | 2,00 s |
| `Defense_Idle`: velocidade típica (alturas/s) | 0,06 | 0,02 | 0,06 | 0,07 |
| Emenda do loop (`Idle` e `Defense_Idle`) | 0,00% e 0,00% | 0,00% e 0,00% | 0,00% e 0,00% | 0,00% e 0,00% |
| Salto de `Defense_Idle` para `Idle` | 20,0% da altura | 38,4% da altura | 28,0% da altura | 76,4% da altura |

- O loop fecha sem diferença nenhuma entre o último e o primeiro quadro.
- **Respiração discreta** em três dos quatro. O Blue-Eyes é a exceção: bate as asas 2 vezes em 4 s, com cerca de 40° na raiz da asa.
- No `Idle`, o quadril mexe no máximo 2,2% da altura para cima ou para baixo, e os pés ficam no lugar.
- `Defense_Idle` é a pose final do `Defense` respirando, e continua com o escudo.
- **Partes soltas atrasam em relação ao corpo:** a ponta da cauda do La Jinn chega ao extremo depois da base. **[medido]** no tempo de cada osso, **[script]** na técnica (fases em `osc` e `mola` em `motor.py`).

### Summon

O monstro sempre sobe de dentro da carta **[regra]**.

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| Profundidade de saída (`Root` em Y) | −1,06 | −1,12 | −1,45 | −1,45 |
| Topo passa do chão | q9 (0,30 s) | q10 (0,33 s) | q33 (1,10 s) | q40 (1,33 s) |
| `Root` chega em 0 | q40 (1,33 s) | q41 (1,37 s) | q69 (2,30 s) | q82 (2,73 s) |
| Golpe da pose (pico de velocidade depois de subir) | q51 (1,70 s), 2,6 alturas/s | q58 (1,93 s), 3,7 alturas/s | q83 (2,77 s), 3,9 alturas/s | q97 (3,23 s), 4,9 alturas/s |
| Círculo no chão | não tem | não tem | q1 a q117 | q1 a q135 |
| Coluna de luz | não tem | não tem | q9 a q86 | q9 a q103 |
| Ondas no chão | não tem | não tem | q63 a q76 e q85 a q104 | q75 a q88 e q98 a q125 |
| Faíscas | não tem | não tem | q19 a q77 e q83 a q117 | q21 a q91 e q96 a q134 |
| Raios | não tem | não tem | não tem | 12 lampejos, q42 a q126 |
| Fim, igual ao `Idle` | q92 (3,07 s) | q92 (3,07 s) | q142 (4,73 s) | q165 (5,50 s) |

Ordem das batidas:

1. **Sobe encolhido**, de cabeça baixa. O La Jinn sobe girando 150°.
2. **Chega ao chão e assenta.** O quadril afunda antes da pose: 2,9% da altura no La Jinn, 6,7% no Blue-Eyes, 6,4% no Ultimate.
3. **Abre a pose de uma vez.** É o momento mais rápido depois da subida: riso do gênio, lança apontada, asas abertas com rugido.
4. **Segura a pose** e volta ao `Idle`.

No dramático, a onda maior começa 1 ou 2 quadros depois do pico de velocidade da pose, e as faíscas estouram junto com ele. A coluna apaga antes de a onda acabar.

### Attack

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| Duração | 3,20 s | 2,60 s | 3,53 s | 4,07 s |
| Primeiro efeito (carga) | q9 (0,30 s) | q10 (0,33 s) | q15 (0,50 s) | q19 (0,63 s) |
| Recuo máximo do quadril | q35 (1,17 s), 5,6% da altura | q25 (0,83 s), 10,3% da altura | q42 (1,40 s), 10,8% da altura | q48 (1,60 s), 11,6% da altura |
| Pico de velocidade | q36 (1,20 s), 5,0 alturas/s | q30 (1,00 s), 7,4 alturas/s | q45 (1,50 s), 5,6 alturas/s | q50 (1,67 s), 7,0 alturas/s |
| **Disparo** | **q40 (1,33 s)**, 42% do clipe | **q31 (1,03 s)**, 40% do clipe | **q46 (1,53 s)**, 43% do clipe | **q52 (1,73 s)**, 43% do clipe |
| Avanço máximo do quadril | q49 (1,63 s), 5,9% da altura | q35 (1,17 s), 18,5% da altura | q48 (1,60 s), 6,5% da altura | q54 (1,80 s), 7,6% da altura |
| Jato ou feixe apaga | q77 (2,57 s) | q47 (1,57 s) | q80 (2,67 s) | q92 (3,07 s) |
| Último efeito visível | q93 (3,10 s) | q47 (1,57 s) | q84 (2,80 s) | q94 (3,13 s) |
| Quadros limpos até o fim | 3 | 31 | 22 | 28 |
| Alcance do efeito em Z | 2,53 | 4,99 | 3,49 | 3,46 |

**O disparo cai perto de 40% do clipe, nos 4** (de 40% a 43%). A receita:

1. **Carga.** O primeiro efeito aparece entre 0,30 e 0,63 s, na boca ou na arma.
2. **Recuo.** O quadril vai para trás de 6% a 12% da altura.
3. **Chicotada.** O corpo inverte e vem para a frente. O pico de velocidade fica de 1 a 4 quadros **antes** do disparo.
4. **Efeito.** O sopro ou feixe dura de 34 a 40 quadros. A estocada do Kaiser dura 16.
5. **Volta.** O último efeito some pelo menos 3 quadros antes do fim, e o último quadro é o `Idle`.

- **Alvo:** o feixe dos dois Blue-Eyes termina em Z = 2,30, com impacto, onda no ar e onda no chão. O fogo do La Jinn deixa chamas no chão entre Z = 1,89 e 2,23. A rajada do Kaiser atravessa e some perto de Z = 5.
- **Boca:** abre 24° no La Jinn, 38° no Blue-Eyes e de 48° a 53° nas três cabeças do Ultimate.
- **Três cabeças:** as cargas começam com 4 quadros de diferença entre elas e os feixes com 1.
- O ataque segue o que o monstro faz no anime, no mangá ou na carta **[regra]**.

### Defense

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| `Defense` | 1,00 s | 1,00 s | 1,00 s | 1,07 s |
| Quadril desce | 0,8% da altura | 7,9% da altura | 6,7% da altura | 7,1% da altura |
| Escudo | surge q7, pico 1,081 no q20, assenta em 1 no q27 | surge q7, pico 1,081 no q20, assenta em 1 no q27 | surge q6, pico 1,081 no q16, assenta em 1 no q21 | surge q6, pico 1,081 no q16, assenta em 1 no q21 |
| Escudo em Z | 0,60 | 0,43 | 0,74 | 0,74 |
| Menor folga corpo-escudo: `Defense` / `Defense_Idle` | 0,201 / 0,194 | 0,073 / 0,064 | 0,120 / 0,120 | 0,079 / 0,109 |

- Começa no `Idle` e termina exatamente no primeiro quadro do `Defense_Idle`.
- **Antecipa ao contrário** (abre ou recua) até o q5 ou q6, fecha na guarda entre o q15 e o q17 e assenta **[script]**.
- O corpo se recolhe: braços na frente do peito, asas fechadas, quadril mais baixo. O La Jinn flutua, então quase não desce.
- **O escudo cresce enquanto a guarda fecha**, passa de 1 para 1,081 e volta.

### Damage

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| Duração | 1,13 s | 1,20 s | 1,07 s | 1,13 s |
| Maior velocidade | do q0 ao q1, 5,7 alturas/s | do q0 ao q1, 3,7 alturas/s | do q0 ao q1, 5,5 alturas/s | do q0 ao q1, 6,1 alturas/s |
| Recuo máximo do quadril | q9 (0,30 s), 8,7% da altura | q8 (0,27 s), 10,8% da altura | q9 (0,30 s), 8,1% da altura | q9 (0,30 s), 7,6% da altura |
| Efeito | não tem | 14 gotas, q1 a q12 | 9 faíscas, q1 a q25 | 12 faíscas, q1 a q25 |

- **A pancada começa no primeiro quadro, sem antecipação.** A pose de impacto já está pronta no q3 (0,10 s) **[medido]** e **[script]**.
- O recuo máximo vem no q8 ou q9; depois o corpo balança para a frente e volta ao `Idle`.
- Cabeça, mandíbula, barba e asas exageram o golpe. As três cabeças do Ultimate reagem em quadros diferentes.

### Destroy

|  | La Jinn (normal) | Kaiser Sea Horse (normal) | Blue-Eyes (dramático) | Blue-Eyes Ultimate (dramático) |
|---|---|---|---|---|
| Duração | 3,33 s | 3,00 s | 3,73 s | 4,27 s |
| `Root` desce | q57 a q100, até −0,98 | q53 a q90, até −0,50 | q64 a q112, até −1,45 | q74 a q128, até −1,50 |
| Topo abaixo do chão a partir de | q95 (3,17 s) | q85 (2,83 s) | q94 (3,13 s) | q102 (3,40 s) |
| Topo no último quadro | −0,19 | −0,15 | −0,67 | −0,78 |
| Efeitos | nenhum | gotas q1 a q12 | círculo q57 a q110; coluna q57 a q110; faíscas q1 a q27 e q65 a q110; ondas q51 a q68 | círculo q67 a q125; coluna q67 a q125; faíscas q1 a q27 e q75 a q125; ondas q59 a q76 e q113 a q127; raios q30 a q54 em lampejos |

1. **Golpe**, igual ao `Damage`, até o q3 ou q4.
2. **Cambaleia.** Os dois dragões e o gênio dão um último grito.
3. **Cai.** Normal: o Kaiser ajoelha e tomba de frente; o La Jinn desaba. Dramático: ajoelha e fica.
4. **Afunda.** O `Root` só começa a descer entre 57% e 59% do clipe e desce até o último quadro.

- O topo do monstro termina abaixo do chão nos 4. Quem cai deitado precisa descer menos.
- No dramático, os efeitos continuam depois que o corpo some: 16 quadros no Blue-Eyes e 25 no Ultimate.

## 5. Efeitos

**Técnica única: cada pedaço de efeito é um osso, e a escala do osso liga e desliga** **[medido]**.

| Estado | Escala |
|---|---|
| Efeito escondido | 0,0001 |
| Escudo escondido | 0,001 |
| Escudo na guarda | 1, pulsando entre 0,98 e 1,02 no `Defense_Idle` |

- **Todos os efeitos começam e terminam escondidos em todos os clipes.** A exceção é o escudo, que fica ligado do `Defense` para o `Defense_Idle`.
- **A pose de repouso do arquivo tem escala 1 nos efeitos.** Sem clipe tocando, eles aparecem todos de uma vez, em tamanho cheio.
- **Material:** textura PNG pequena com transparência (`BLEND`), dos dois lados, com emissão. A força do brilho vai de 1,1 a 2,6; a fumaça do La Jinn é a única mais fraca, com 0,8. Faíscas, brasas e gotas são sólidas, sem textura.
- **Texturas de efeito:** de 8×128 a 128×256. Só o círculo do chão usa 512×512.
- **Geometria leve:** os efeitos, sem o escudo, somam de 394 a 4.758 triângulos.
- **Economia:** nos dois Blue-Eyes, cor e emissão são imagens separadas. No La Jinn e no Kaiser as duas usam a mesma imagem. Faça como nestes.

### Kit do dramático **[medido]**

| Peça | Blue-Eyes | Ultimate |
|---|---|---|
| Círculo no chão (`fx_circulo`) | raio 0,92, a 0,008 do chão | raio 0,98 |
| Coluna (`fx_coluna`) | 1, com 1,7 de altura | 2, até 2,1 de altura |
| Onda maior do `Summon` | raio 1,60 | raio 1,75 |
| Faíscas (`fx_faisca`) | 16 | 18 |
| Raios (`fx_raio`) | não tem | 8 ossos, até 4 ao mesmo tempo |

No `Destroy`, o círculo e a coluna voltam mais baixos: a coluna chega a 0,7 no Blue-Eyes e 0,8 no Ultimate.

## 6. Escudo padrão

- **A malha é idêntica** nos 8 monstros do repositório: 290 triângulos, 0,45 de largura por 0,586 de altura, centro em X = 0 e Y = 0,5 **[medido]**.
- Copiar de `blade_knight/1_Normal_Blade_Knight.glb` **[regra]**.
- **Só a distância em Z muda**, conforme o focinho ou a arma: de 0,40 (Blade Knight) a 0,81 (Chaos Emperor Dragon).
- A menor folga até o corpo nos 4 exemplos foi 0,064. Use isso como piso **[suposição]**.
- **Há dois ritmos.** Os 6 normais têm pico no q20; os dois Blue-Eyes, no q16. Para monstro novo, use o do `motor.py` (pico no q20), que é o da maioria **[suposição]**.

## 7. Sons

- Um `.mp3` para cada um destes: `Summon`, `Attack`, `Defense`, `Damage`, `Destroy`. `Idle` e `Defense_Idle` não têm **[regra]**.
- Nos 4 monstros, os 20 arquivos são mono, 44,1 kHz, e passam de 0,03 a 0,05 s da duração do clipe. Medi os `.mp3` do repositório, porque o `.glb` não leva áudio.
- O som forte do ataque deve cair no quadro do disparo da tabela do `Attack` **[suposição]**: não medi o conteúdo dos sons.

## 8. Metas para um monstro novo

| | Normal | Dramático |
|---|---|---|
| `Idle` | 3 ou 4 s | 4 s |
| `Summon` | 92 quadros; chão no q40; pose perto do q56 a q62 | 142 a 165 quadros; chão entre q69 e q82; pose entre q87 e q101 |
| `Attack` | 78 a 96 quadros; disparo perto de 40% | 106 a 122 quadros; disparo perto de 43% |
| `Defense` | 30 quadros | 30 a 32 quadros |
| `Defense_Idle` | 60 quadros | 60 quadros |
| `Damage` | 34 a 36 quadros | 32 a 34 quadros |
| `Destroy` | 90 a 100 quadros; afunda a partir de q53 a q57 | 112 a 128 quadros; afunda a partir de q64 a q74 |
| Efeitos | `Attack`; no máximo faíscas curtas no golpe de `Damage` e `Destroy` | também `Summon` e `Destroy` |
| Corpo | cerca de 30 mil triângulos, 3 texturas de 1024 em JPEG | igual |

As faixas vêm dos exemplos; não são limites do jogo. Os quadros da pose vêm dos **[script]** `clipes*.py`.

## 9. Conferência antes de entregar

- [ ] Os 7 nomes exatos, a 30 quadros por segundo.
- [ ] Todo clipe com canais de todas as juntas, incluindo `fx_*` e `fx_shield`.
- [ ] `Idle` e `Defense_Idle` fecham sem salto.
- [ ] `Attack`, `Damage`, `Defense` e `Destroy` começam no q0 do `Idle`; `Summon`, `Attack` e `Damage` terminam nele.
- [ ] `Defense` termina no q0 do `Defense_Idle`.
- [ ] Efeitos em 0,0001 no primeiro e no último quadro de cada clipe.
- [ ] Escudo só em `Defense` e `Defense_Idle`, sem encostar no corpo.
- [ ] Pé apoiado anda no máximo 0,003 por quadro, o limite de `chao.py` **[script]**.
- [ ] Topo do corpo abaixo de Y = 0 no primeiro quadro do `Summon` e no último do `Destroy`.
- [ ] Olhar a folha de quadros dos 7 clipes, de mais de um ângulo.
- [ ] `confere.py` sem `FALHOU`.
- [ ] Arquivo de alvo gerado por `alvo.py` sem `FALHOU` (seção "Alvo do ataque" do `CLAUDE.md`).

Resumo rápido de qualquer arquivo: `python3 ferramentas/info.py monstro.glb`.

## 10. Onde os exemplos fogem da regra

Não copie estes pontos sem pensar:

- **Blue-Eyes Ultimate passa do peso:** 34.920 triângulos e 8,58 MB. O corpo tem 29.872; o resto é efeito. As 3 texturas do corpo em PNG somam 4,36 MB; as do Blue-Eyes, em JPEG, somam 0,87 MB.
- **O Ultimate tem raios**, que a tabela do `CLAUDE.md` reserva para o super dramático.
- **O Kaiser solta gotas no `Damage` e no `Destroy`.** Outros três normais do repositório também soltam faíscas no golpe. "Sem efeitos" vale para o `Summon`.
- **"Gigante quase não se mexe" não aparece nestes 4.** No `Damage`, o Ultimate recua 7,6% da altura e o Kaiser, 10,8%, mas o Ultimate tem o maior pico de velocidade.
- **Kaiser, pé direito:** passa de 0,003 em 3 quadros do `Attack` e 1 do `Damage` (máximo 0,006), sempre saindo ou chegando de um passo. Na queda do `Destroy` os pés escorregam mais.
- **Blue-Eyes, pé direito:** fica 0,013 acima do chão em todos os clipes.
- **O Ultimate** consta no `CLAUDE.md` como entregue com os sons aprovados. Os outros três constam como aprovados.

## 11. No app: ainda não testado

Nada deste guia foi visto rodando no jogo. Tudo aqui é **[suposição]**, tirada do que medi nos arquivos:

- **Dar play no `Idle` ou no `Summon` antes de mostrar o monstro**, porque a pose de repouso exibe todos os efeitos.
- **Repetir só `Idle` e `Defense_Idle`.** Os outros tocam uma vez e param no último quadro (`LoopOnce` com `clampWhenFinished` no Three.js).
- **Depois do `Destroy`, esconder o modelo antes de parar o clipe.** Se voltar para a pose de repouso, o monstro e os efeitos reaparecem.
- **Sair da defesa precisa de transição.** Não existe clipe de volta, e o salto direto de `Defense_Idle` para `Idle` vai de 20% a 76% da altura. Misture os dois por alguns quadros.
- **Desligar `frustumCulled`** nas malhas, porque o corpo e os efeitos saem da caixa da pose base. A prévia do repositório (`ferramentas/visualizar/index.html`) já faz isso.
- **A carta precisa tapar o que está abaixo de Y = 0** no `Summon` e no `Destroy`.
- **O ataque alcança mais de 2 alturas à frente.** Confira se bate com a distância entre as cartas.

## 12. Clipe extra

Nenhum dos 4 exemplos tem um oitavo clipe, então isto é **[suposição]**:

- Começar e terminar no q0 do `Idle`, como o `Attack`.
- Trazer canais de todas as juntas, como os outros 7.
- Objeto que só existe nele (uma flauta, por exemplo) entra como osso `fx_*`, escondido em 0,0001 nos outros 7 clipes.
- Combinar o nome do clipe com o código do app antes de exportar.
