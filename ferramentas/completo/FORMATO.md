# .glb completo

Um arquivo só com modelo, 7 animações, 5 sons e alvo do ataque. Continua abrindo em qualquer visualizador, que ignora os sons e o alvo.

## Gerar

`python3 ferramentas/completo/junta.py monstro.glb pasta_dos_sons meta.json pasta_de_saida "Nome"`

- Cria o `.glb` completo e a prévia `.html`, que lê tudo de dentro do `.glb`.
- `pasta_dos_sons` tem `Summon`, `Attack`, `Defense`, `Damage` e `Destroy`, em `.mp3` ou `.wav`. O `meta.json` sai do `ferramentas/alvo/alvo.py`.
- Só usa Python, sem instalar nada. Tem que sair sem `FALHOU`.
- Rodar sempre a partir do `.glb` exportado do Blender: reabrir o completo no Blender e exportar de novo perde os sons e o alvo.

## Onde fica cada coisa

No JSON do `.glb`, em `extras.monstro`:

```json
{"versao": 1,
 "sons": {"Attack": {"bufferView": 685, "mimeType": "audio/mpeg"}},
 "alvo": {"fps": 30, "target": [0, 0.4, 2.3]}}
```

- `sons`: um item por clipe com som. O arquivo de áudio inteiro está no `bufferView` indicado (`byteOffset` e `byteLength` dentro do bloco binário). Formatos: `audio/mpeg` (mp3) e `audio/wav`.
- `alvo`: o `meta.json` inteiro, explicado em `ferramentas/alvo/FORMATO.md`.

## Ler no Three.js

```js
import { lerMonstro } from './ler.js';
const gltf = await new GLTFLoader().loadAsync(url);
const { sons, alvo } = await lerMonstro(gltf);
const som = new Audio(URL.createObjectURL(sons.Attack));   // tocar junto com o clipe Attack
const mira = createAlvo(gltf.scene, alvo);                 // ferramentas/alvo/alvo.js
```

## Ler no Unity

Ainda não existe código para isso. O importador de glTF traz o modelo e os clipes, mas não os sons nem o alvo: um script precisa ler `extras.monstro`, copiar os bytes de cada `bufferView` para um `AudioClip` e refazer em C# a conta do `alvo.js`.

## Mudar a prévia

O `previa_modelo.html` é gerado. Depois de mudar `previa/previa.js`, `previa/pagina.html`, `ler.js` ou `alvo.js`: `cd ferramentas/completo/previa && npm install && node montar.mjs`.
