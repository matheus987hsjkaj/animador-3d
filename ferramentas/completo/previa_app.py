#!/usr/bin/env python3
"""Faz a previa .html funcionar tambem no visualizador do app, que bloqueia enderecos blob: (modelo branco e sem som).

Uso: python3 previa_app.py monstro.html   (depois do completo/junta.py; o .glb separado nao muda)
As texturas do .glb embutido viram data: e os sons tocam por Web Audio, que nao carrega endereco nenhum.
"""
import base64, json, re, struct, sys
arq = sys.argv[1]
h = open(arq, encoding='utf-8').read()
m = re.search(r'(<script type="text/plain" id="glb">)([^<]+)(</script>)', h)
if not m or 'previa-app' in h:
    sys.exit('FALHOU: previa sem .glb embutido ou ja convertida')
b = base64.b64decode(m[2])
n = struct.unpack_from('<I', b, 12)[0]
doc, bin_ = json.loads(b[20:20 + n]), b[28 + n:]
for im in doc['images']:
    v = doc['bufferViews'][im.pop('bufferView')]
    o = v.get('byteOffset', 0)
    im['uri'] = f"data:{im['mimeType']};base64," + base64.b64encode(bin_[o:o + v['byteLength']]).decode()
t = json.dumps(doc, separators=(',', ':')).encode()
t += b' ' * (-len(t) % 4)
g = struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(bin_)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_
js = '''<script id="previa-app">
window.createImageBitmap = undefined; // sem ele o three.js usa <img>, que aceita data:
(() => {
  const blobs = new Map(), criar = URL.createObjectURL.bind(URL);
  URL.createObjectURL = b => { const u = criar(b); blobs.set(u, b); return u; };
  let ctx;
  window.Audio = class {
    constructor(u) { this.blob = blobs.get(u); this.vel = 1; this.mudo = false; this.vez = 0; this.currentTime = 0; }
    set playbackRate(v) { this.vel = v; if (this.no) this.no.playbackRate.value = v; }
    get playbackRate() { return this.vel; }
    set muted(v) { this.mudo = v; if (this.ganho) this.ganho.gain.value = v ? 0 : 1; }
    get muted() { return this.mudo; }
    pause() { this.vez++; if (this.no) { try { this.no.stop(); } catch (e) {} this.no = null; } }
    async play() {
      this.pause();
      const vez = this.vez;
      ctx ||= new (window.AudioContext || window.webkitAudioContext)();
      ctx.resume();
      const t0 = performance.now();
      this.som ||= await ctx.decodeAudioData(await this.blob.arrayBuffer());
      if (vez !== this.vez) return;
      this.ganho = ctx.createGain(); this.ganho.gain.value = this.mudo ? 0 : 1; this.ganho.connect(ctx.destination);
      this.no = ctx.createBufferSource(); this.no.buffer = this.som; this.no.playbackRate.value = this.vel; this.no.connect(this.ganho);
      this.no.start(0, Math.min((performance.now() - t0) / 1000 * this.vel, this.som.duration)); // continua no tempo da animacao
      window.TOCOU = (window.TOCOU || 0) + 1;
    }
  };
})();
</script>'''
h = h[:m.start()] + js + m[1] + base64.b64encode(g).decode() + m[3] + h[m.end():]
open(arq, 'w', encoding='utf-8').write(h)
print('ok:', arq, round(len(h) / 1e6, 1), 'MB,', len(doc['images']), 'texturas embutidas')
