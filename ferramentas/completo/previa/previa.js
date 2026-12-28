// Prévia de um .glb completo: tudo (modelo, sons e alvo) sai de dentro do próprio .glb.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { createAlvo } from '../../alvo/alvo.js';
import { lerMonstro } from '../ler.js';

const $ = q => document.querySelector(q);
const CLIPES = ['Idle', 'Summon', 'Attack', 'Defense', 'Defense_Idle', 'Damage', 'Destroy'];
const REPETEM = ['Idle', 'Defense_Idle'];

const render = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
render.setPixelRatio(Math.min(devicePixelRatio, 2));
$('#v').append(render.domElement);
const cena = new THREE.Scene();
cena.background = new THREE.Color(0x111a2a);
const camera = new THREE.PerspectiveCamera(35, 1, .01, 60);
camera.position.set(2.5, 1.5, 3.1);
const orbita = new OrbitControls(camera, render.domElement);
orbita.target.set(0, .4, .7);
orbita.maxPolarAngle = 1.55;
orbita.enableDamping = true;
cena.add(new THREE.HemisphereLight(0xffffff, 0x556080, 2.1));
const sol = new THREE.DirectionalLight(0xffffff, 2.2);
sol.position.set(1.5, 3, 2);
cena.add(sol);

// a mesa é opaca para esconder o que está embaixo da carta
const mesa = new THREE.Mesh(new THREE.CircleGeometry(7, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x26324a, roughness: 1 }));
mesa.position.y = -.006;
cena.add(mesa);
const carta = cor => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(.62, .9).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: cor, roughness: .9 }));
  m.position.y = -.003;
  cena.add(m);
  return m;
};
carta(0xa8622e);
const cartaAlvo = carta(0x5d4a86);
const inimigo = new THREE.Mesh(new THREE.CapsuleGeometry(.16, .42, 6, 16), new THREE.MeshStandardMaterial({ color: 0x8fa3c4, transparent: true, opacity: .45 }));
cena.add(inimigo);

const bytes = Uint8Array.from(atob($('#glb').textContent), c => c.charCodeAt(0));
const gltf = await new GLTFLoader().parseAsync(bytes.buffer, '');
const { sons: blobs, alvo: meta } = await lerMonstro(gltf);
const modelo = gltf.scene;
modelo.traverse(o => { if (o.isMesh) o.frustumCulled = false; });
cena.add(modelo);
const mixer = new THREE.AnimationMixer(modelo), mira = createAlvo(modelo, meta), acoes = {}, sons = {};
for (const c of gltf.animations) acoes[c.name] = mixer.clipAction(c);
for (const n in blobs) sons[n] = new Audio(URL.createObjectURL(blobs[n]));

const porAlvo = (x, z) => { inimigo.position.set(x, meta.target[1], z); cartaAlvo.position.x = x; cartaAlvo.position.z = z; };
porAlvo(meta.target[0], meta.target[2]);
let atual, vel = 1;
function tocar(nome, comSom = true) {
  for (const s of Object.values(sons)) { s.pause(); s.currentTime = 0; }
  mixer.stopAllAction();
  atual = acoes[nome].reset();
  atual.setLoop(REPETEM.includes(nome) ? THREE.LoopRepeat : THREE.LoopOnce);
  atual.clampWhenFinished = true;
  atual.play();
  modelo.visible = true;
  document.querySelectorAll('#b button').forEach(b => b.classList.toggle('on', b.dataset.c === nome));
  if (comSom && sons[nome] && $('#som').checked) { sons[nome].playbackRate = vel; sons[nome].play().catch(() => {}); }
}
mixer.addEventListener('finished', () => {
  const nome = atual.getClip().name;
  if (nome === 'Defense') tocar('Defense_Idle');
  else if (nome === 'Destroy') { modelo.visible = false; setTimeout(() => { if (!modelo.visible) tocar('Idle'); }, 900); }
  else tocar('Idle');
});
function quadro(dt) {
  mira.restore();
  mixer.update(dt);
  if (atual === acoes.Attack && (atual.isRunning() || window.TESTE)) mira.apply(atual.time, inimigo.position);
}
for (const nome of CLIPES) {
  const b = document.createElement('button');
  b.textContent = nome;
  b.dataset.c = nome;
  b.onclick = () => tocar(nome);
  $('#b').append(b);
}
$('#vel').oninput = e => {
  vel = +e.target.value;
  $('#vv').textContent = vel + 'x';
  for (const s of Object.values(sons)) s.playbackRate = vel;
};
$('#som').onchange = e => { for (const s of Object.values(sons)) s.muted = !e.target.checked; };

let inicio = [0, 0];
render.domElement.addEventListener('pointerdown', e => { inicio = [e.clientX, e.clientY]; });
render.domElement.addEventListener('pointerup', e => {
  if (Math.hypot(e.clientX - inicio[0], e.clientY - inicio[1]) > 5) return;
  const k = render.domElement.getBoundingClientRect(), raio = new THREE.Raycaster();
  raio.setFromCamera(new THREE.Vector2((e.clientX - k.left) / k.width * 2 - 1, 1 - (e.clientY - k.top) / k.height * 2), camera);
  const p = raio.intersectObject(mesa)[0]?.point;
  if (p && Math.hypot(p.x, p.z) > .9) { porAlvo(p.x, p.z); tocar('Attack'); }
});
const ajustar = () => {
  const w = $('#v').clientWidth, h = $('#v').clientHeight;
  render.setSize(w, h);
  camera.aspect = w / h;
  camera.fov = w < h ? 52 : 35;
  camera.updateProjectionMatrix();
};
addEventListener('resize', ajustar);
ajustar();
tocar('Idle', false);
const relogio = new THREE.Clock();
render.setAnimationLoop(() => {
  const dt = Math.min(relogio.getDelta(), .1);
  if (window.TESTE) return;
  quadro(dt * vel);
  orbita.update();
  render.render(cena, camera);
});
// usado só para testar a página: congela um clipe em um instante
window.L = {
  modelo, acoes, sons, blobs, meta, inimigo, porAlvo, tocar,
  em(nome, t) { window.TESTE = true; tocar(nome, false); mira.restore(); mixer.setTime(0); atual.time = t; quadro(0); orbita.update(); render.render(cena, camera); },
};
window.PRONTO = true;
