// Refaz o previa_modelo.html. Só é preciso depois de mudar previa.js, ler.js, alvo.js ou pagina.html.
// Uso, dentro desta pasta: npm install && node montar.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';

const aqui = fileURLToPath(new URL('.', import.meta.url));
const r = await build({ entryPoints: [aqui + 'previa.js'], bundle: true, format: 'esm', minify: true, write: false, nodePaths: [aqui + 'node_modules'] });
const codigo = r.outputFiles[0].text.replaceAll('</script', '<\\/script');
writeFileSync(aqui + '../previa_modelo.html', readFileSync(aqui + 'pagina.html', 'utf8').replace('__CODIGO__', () => codigo));
