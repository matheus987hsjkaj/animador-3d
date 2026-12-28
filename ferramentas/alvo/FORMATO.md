# Arquivo de alvo do ataque

Mesmo padrão do `mago/entrega` do BlenderIA: cada monstro leva um `meta.json`, e o `alvo.js` é igual para todos.

## Uso no app (Three.js)

```js
import { createAlvo } from './alvo.js';
const a = createAlvo(gltf.scene, meta);
// a cada quadro:
a.restore();
mixer.update(dt);
if (acao.isRunning()) a.apply(acao.time, pontoDoInimigo);   // só durante o Attack
```

`pontoDoInimigo` é um `Vector3` no mundo, no ponto em que o golpe acerta (o meio do corpo do inimigo), não a base da carta.

## Gerar

`python3 ferramentas/alvo/alvo.py pasta/monstro.glb 0,0.42,2.3` cria `pasta/meta.json`. Precisa de `numpy`. Tem que sair sem `FALHOU`.

Corpo a corpo: acrescente `corpo=14,31,48,72`, os quadros em que o monstro sai do lugar, chega ao alvo, começa a voltar e termina de voltar.

## Campos do meta.json

Unidades e eixos do `.glb`: Y para cima, frente em +Z, chão em Y = 0. As listas têm um valor por quadro do `Attack`, a 30 quadros por segundo.

| Campo | O que é |
|---|---|
| `fps` | 30 |
| `target` | ponto `[x,y,z]` que o ataque acerta no arquivo |
| `rest` | meio do corpo parado. O `alvo.js` não usa |
| `hit` | quadro em que cada efeito chega ao alvo, por osso |
| `yaw` | quanto o monstro já virou para o alvo, de 0 a 1 |
| `weights` | por osso: 0 fica preso ao monstro, 1 anda junto com o alvo |
| `feixes` (opcional, novo) | raios que esticam da boca ao alvo: `de` e `ate` são as pontas no espaço do osso; `pesoDe` e `pesoAte`, o peso de cada ponta |
| `chao` (opcional, novo) | ossos que não mudam de altura |

Um `meta.json` antigo, sem os dois campos novos, funciona igual neste `alvo.js`.

Exemplo, com as listas cortadas:

```json
{"fps": 30, "target": [0, 0.42, 2.3], "rest": [0, 0.46, 0], "hit": {"fx_impacto": 51},
 "yaw": [0, 0.003, "...", 1, "...", 0],
 "weights": {"fx_impacto": [0, "...", 1], "fx_onda1": [0, "...", 1]},
 "feixes": {"fx_feixe": {"de": [0, 0, 0], "ate": [0, 1, 0], "pesoDe": [0, "..."], "pesoAte": [0, "...", 1]}},
 "chao": ["fx_onda1"]}
```

## O que o .glb precisa ter

- Clipe chamado `Attack`, a 30 quadros por segundo.
- Osso `Root` parado no `Attack`, sem escala. Nenhum nó acima dele com transformação própria.
- Efeitos em ossos `fx_*`, filhos diretos do `Root`, um osso por peça, escondidos com escala 0,0001. O `fx_shield` é ignorado.
- Ataque que termina em um ponto só, com impacto. Tiros paralelos não se juntam no alvo.
- Raio: uma peça comprida que, em algum quadro, liga a frente do monstro ao alvo.
