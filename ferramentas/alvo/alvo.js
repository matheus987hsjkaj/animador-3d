// Leva o ataque (ação "Attack") até o alvo escolhido, lendo a posição dele a cada quadro.
// Uso: const a = createAlvo(modelo, META);  a.restore(); mixer.update(dt); a.apply(acao.time, alvoNoMundo);
// alvoNoMundo é o ponto onde o golpe acerta (o meio do corpo do inimigo), não a base da carta.
// Chame restore sempre, e apply somente durante Attack. O meta.json sai do alvo.py e vale com escala 1.
// Mesmo formato do mago/entrega, com dois campos a mais e opcionais: feixes (raios que esticam da boca até o alvo) e chao (efeitos que ficam no chão).
import * as THREE from 'three';
export function createAlvo(model, meta, escala = 1) {
  const get = n => { const o = model.getObjectByName(n) || model.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(n)); if (!o) throw new Error('osso ausente: ' + n); return o; };
  const ALVO = new THREE.Vector3(...meta.target).multiplyScalar(escala);
  const pesados = Object.keys(meta.weights).map(n => [get(n), meta.weights[n]]);
  const topo = [];
  model.traverse(o => { if (o.isBone && !o.parent.isBone) topo.push(o); });
  const orientar = (meta.orient || []).map(get);
  const origem = meta.origem ? new THREE.Vector3(...meta.origem).multiplyScalar(escala) : null;
  const profundidade = o => { let n = 0; while (o.parent) { o = o.parent; n++; } return n; };
  pesados.sort((a, b) => profundidade(a[0]) - profundidade(b[0]));
  const feixes = Object.entries(meta.feixes || {}).map(([n, b]) => ({ o: get(n), de: new THREE.Vector3(...b.de).multiplyScalar(escala), ate: new THREE.Vector3(...b.ate).multiplyScalar(escala), pesoDe: b.pesoDe, pesoAte: b.pesoAte }));
  const chao = new Set((meta.chao || []).map(get));
  const salvos = new Map();
  const guardar = o => { if (!salvos.has(o)) salvos.set(o, [o.position.clone(), o.quaternion.clone(), o.scale.clone()]); };
  const amostra = (v, f) => { const i = Math.min(Math.floor(f), v.length - 1), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (f - i); };
  const UP = new THREE.Vector3(0, 1, 0);
  const qModelo = new THREE.Quaternion(), qPai = new THREE.Quaternion();
  const girar = (o, qLocalModelo) => { // gira o osso por uma rotação expressa no referencial do modelo
    model.getWorldQuaternion(qModelo); o.parent.getWorldQuaternion(qPai);
    const mundo = qModelo.clone().multiply(qLocalModelo).multiply(qModelo.clone().invert());
    o.quaternion.premultiply(qPai).premultiply(mundo).premultiply(qPai.clone().invert());
  };
  const posModelo = o => model.worldToLocal(o.getWorldPosition(new THREE.Vector3()));
  const pontaModelo = (o, v) => model.worldToLocal(o.localToWorld(v.clone()));
  const colocar = (o, p) => { o.position.copy(o.parent.worldToLocal(model.localToWorld(p.clone()))); o.updateWorldMatrix(false, true); };
  return {
    restore() { salvos.forEach(([p, q, s], o) => { o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); }); salvos.clear(); },
    apply(tempo, alvoMundo) {
      model.updateMatrixWorld(true);
      const t = model.worldToLocal(alvoMundo.clone());
      const angulo = Math.atan2(t.x, t.z), distancia = Math.hypot(t.x, t.z);
      if (!Number.isFinite(angulo) || !Number.isFinite(t.y)) return;
      const f = THREE.MathUtils.clamp(tempo * meta.fps, 0, meta.yaw.length - 1);
      const giro = new THREE.Quaternion().setFromAxisAngle(UP, angulo * amostra(meta.yaw, f));
      const inteiro = new THREE.Quaternion().setFromAxisAngle(UP, angulo);
      const ajuste = new THREE.Vector3(-ALVO.x, t.y - ALVO.y, distancia - ALVO.z);
      const noChao = ajuste.clone().setY(0), ajusteDe = o => chao.has(o) ? noChao : ajuste;
      // posição final de quem segue o alvo (calculada antes de girar o monstro)
      const finais = pesados.map(([o]) => posModelo(o).add(ajusteDe(o)).applyQuaternion(inteiro));
      const pontas = feixes.map(b => [b.de, b.ate].map(v => pontaModelo(b.o, v).add(ajusteDe(b.o)).applyQuaternion(inteiro)));
      const antes = topo.map(o => [o, posModelo(o)]);
      for (const [o, p] of antes) { guardar(o); colocar(o, p.applyQuaternion(giro)); girar(o, giro); o.updateWorldMatrix(false, true); }
      model.updateMatrixWorld(true);
      const destinos = pesados.map(([o, w], i) => [o, posModelo(o).lerp(finais[i], amostra(w, f))]);
      const retas = feixes.map((b, i) => [pontaModelo(b.o, b.de).lerp(pontas[i][0], amostra(b.pesoDe, f)), pontaModelo(b.o, b.ate).lerp(pontas[i][1], amostra(b.pesoAte, f))]);
      for (const [o, p] of destinos) { guardar(o); colocar(o, p); }
      feixes.forEach((b, i) => { // liga as duas pontas: gira, estica no comprimento e encaixa o começo
        const a0 = pontaModelo(b.o, b.de), v0 = pontaModelo(b.o, b.ate).sub(a0), v1 = retas[i][1].clone().sub(retas[i][0]), n0 = v0.length(), n1 = v1.length();
        guardar(b.o);
        if (n0 < 1e-5 || n1 < 1e-5) { colocar(b.o, posModelo(b.o).add(retas[i][0].clone().sub(a0))); return; }
        girar(b.o, new THREE.Quaternion().setFromUnitVectors(v0.divideScalar(n0), v1.divideScalar(n1)));
        const e = b.ate.clone().sub(b.de).toArray().map(Math.abs);
        b.o.scale.setComponent(e.indexOf(Math.max(...e)), b.o.scale.getComponent(e.indexOf(Math.max(...e))) * n1 / n0);
        b.o.updateWorldMatrix(false, true);
        colocar(b.o, posModelo(b.o).add(retas[i][0].clone().sub(pontaModelo(b.o, b.de))));
      });
      if (origem) { // inclina as ondas para a altura/distância do alvo
        const de = ALVO.clone().sub(origem).normalize().applyQuaternion(giro);
        const para = new THREE.Vector3(0, t.y, distancia).sub(origem).normalize().applyQuaternion(giro);
        const q = new THREE.Quaternion().setFromUnitVectors(de, para);
        for (const o of orientar) { guardar(o); girar(o, q); o.updateWorldMatrix(false, true); }
      }
    }
  };
}
