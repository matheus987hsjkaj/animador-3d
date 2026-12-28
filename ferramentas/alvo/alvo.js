// Leva o Attack ate um alvo escolhido no app (Three.js). Usa o arquivo <monstro>_alvo.json, feito pelo alvo.py.
//
//   const mira = new Mira(gltf.scene, await (await fetch('monstro_alvo.json')).json());
//   mira.atacar(acaoAttack, monstroInimigo);        // toca o Attack no alvo (Object3D ou Vector3, no chao)
//   mira.atualizar(mixer, dt);                      // a cada quadro, NO LUGAR de mixer.update(dt)
//
// Opcoes de atacar: { altura, girar }. altura: do chao ate o ponto do golpe, em unidades do mundo (padrao: a do arquivo).
// girar:false se o app ja vira o monstro para o alvo. O alvo pode andar durante o ataque.
import { Matrix4, Vector3, Quaternion } from 'three';

const Y = new Vector3(0, 1, 0), limita = (v, a, b) => Math.min(b, Math.max(a, v)), suave = t => { t = limita(t, 0, 1); return t * t * (3 - 2 * t); };

export class Mira {
  constructor(modelo, dados) {
    if (dados.versao !== 1) throw new Error('alvo: versao desconhecida ' + dados.versao);
    this.modelo = modelo; this.d = dados; this.fixo = new Vector3(...dados.alvo); this.acao = null;
    this.ossos = Object.entries(dados.efeitos).map(([nome, e]) => {
      const osso = modelo.getObjectByName(nome) ?? modelo.getObjectByName(nome.replace(/\./g, ''));   // o Three.js tira o ponto dos nomes
      if (!osso) throw new Error('alvo: falta o osso ' + nome);
      return { osso, de: e.de && new Vector3(...e.de), ate: e.ate && new Vector3(...e.ate), p: new Vector3(), q: new Quaternion(), s: new Vector3() };
    });
  }

  atacar(acao, alvo, { altura = null, girar = true } = {}) {
    this.parar();
    Object.assign(this, { acao, alvo, altura, girar, base: this.modelo.quaternion.clone() });
    acao.reset().play();
    return acao;
  }

  // solta o alvo e devolve o monstro ao giro de antes
  parar() {
    this.#restaura();
    if (this.acao) this.modelo.quaternion.copy(this.base);
    this.acao = null;
  }

  atualizar(mixer, dt) {
    this.#restaura();   // o mixer so escreve o que mudou, entao o quadro anterior precisa voltar antes
    mixer.update(dt);
    if (!this.acao) return;
    const t = this.acao.time;
    if (!this.acao.isRunning() || t >= this.d.duracao) return this.parar();
    const m = this.modelo;
    m.quaternion.copy(this.base); m.updateWorldMatrix(true, false);
    const chao = this.#local();
    if (this.girar) {   // vira ate a metade do preparo e volta depois do ultimo efeito
      const g = suave(t / (this.d.acerto * .6)) * (1 - suave((t - this.d.fim) / Math.max(this.d.duracao - this.d.fim, 1e-3)));
      m.quaternion.multiply(new Quaternion().setFromAxisAngle(Y, Math.atan2(chao.x, chao.z) * g)); m.updateWorldMatrix(true, false);
      chao.copy(this.#local());
    }
    this.#leva(chao);
  }

  // base do alvo no espaco do monstro
  #local() {
    const v = this.alvo.isObject3D ? this.alvo.getWorldPosition(new Vector3()) : this.alvo.clone();
    return this.modelo.worldToLocal(v);
  }

  #restaura() {
    if (!this.mexido) return;
    for (const o of this.ossos) { o.osso.position.copy(o.p); o.osso.quaternion.copy(o.q); o.osso.scale.copy(o.s); }
    this.mexido = false;
  }

  #leva(chao) {
    const { fixo: A, d: { boca_z: z0 } } = this, L = A.z - z0, perto = .3 * L;   // o trecho final anda inteiro com o alvo, para o estouro nao esticar
    const h = this.altura === null ? A.y : this.altura / this.modelo.getWorldScale(new Vector3()).y;
    const dz = Math.max(chao.z, z0 + .4 * L) - A.z, dx = chao.x - A.x;
    const move = p => {
      const w = limita((p.z - z0) / (L - perto), 0, 1), y = chao.y + (p.y < A.y ? p.y * h / A.y : p.y - A.y + h);
      return p.set(p.x + w * dx, p.y + w * (y - p.y), p.z + w * dz);
    };
    // os efeitos sao filhos do Root, que em alguns monstros nasce virado: entra no espaco do modelo e volta
    const pai = this.ossos[0].osso.parent; pai.updateWorldMatrix(true, false);
    const ida = new Matrix4().copy(this.modelo.matrixWorld).invert().multiply(pai.matrixWorld), volta = ida.clone().invert();
    const leva = v => move(v.applyMatrix4(ida)).applyMatrix4(volta);
    for (const o of this.ossos) {
      const b = o.osso; o.p.copy(b.position); o.q.copy(b.quaternion); o.s.copy(b.scale);
      if (!o.de) { leva(b.position); continue; }
      const pt = v => v.clone().multiply(o.s).applyQuaternion(o.q).add(o.p), a0 = pt(o.de), b0 = pt(o.ate), v0 = b0.clone().sub(a0), n0 = v0.length();
      if (n0 < 1e-3) { leva(b.position); continue; }
      const a1 = leva(a0.clone()), v1 = leva(b0).sub(a1), n1 = v1.length();
      b.quaternion.premultiply(new Quaternion().setFromUnitVectors(v0.divideScalar(n0), v1.divideScalar(n1)));
      const e = o.ate.clone().sub(o.de), k = Math.abs(e.x) > Math.abs(e.y) ? (Math.abs(e.x) > Math.abs(e.z) ? 'x' : 'z') : (Math.abs(e.y) > Math.abs(e.z) ? 'y' : 'z');
      b.scale[k] *= n1 / n0;
      b.position.copy(a1).sub(o.de.clone().multiply(b.scale).applyQuaternion(b.quaternion));
    }
    this.mexido = true;
  }
}
