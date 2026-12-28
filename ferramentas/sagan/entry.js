import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {createAlvo} from '../out/alvo.js';
const D=window.DADOS,$=q=>document.querySelector(q),b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));$('#v').append(r.domElement);
const S=new THREE.Scene();S.background=new THREE.Color(0x111a2a);const cam=new THREE.PerspectiveCamera(35,1,.01,60);cam.position.set(2.5,1.5,3.1);
const ct=new OrbitControls(cam,r.domElement);ct.target.set(0,.4,.7);ct.maxPolarAngle=1.55;ct.enableDamping=true;
S.add(new THREE.HemisphereLight(0xffffff,0x556080,2.1));const sol=new THREE.DirectionalLight(0xffffff,2.2);sol.position.set(1.5,3,2);S.add(sol);
// mesa opaca com a carta: esconde o que esta embaixo
const mesa=new THREE.Mesh(new THREE.CircleGeometry(7,64).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({color:0x26324a,roughness:1}));mesa.position.y=-.006;S.add(mesa);
const carta=c=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(.62,.9).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({color:c,roughness:.9}));m.position.y=-.003;S.add(m);return m};carta(0xa8622e);const cAlvo=carta(0x5d4a86);
const alvo=new THREE.Mesh(new THREE.CapsuleGeometry(.16,.42,6,16),new THREE.MeshStandardMaterial({color:0x8fa3c4,transparent:true,opacity:.45}));S.add(alvo);
const poeAlvo=(x,z)=>{alvo.position.set(x,.4,z);cAlvo.position.x=x;cAlvo.position.z=z};poeAlvo(0,2.3+.0);
const sons={};for(const k in D.sons)sons[k]=new Audio('data:audio/mpeg;base64,'+D.sons[k]);
let mx,ac={},at,mira,modelo,vel=1;
const g=await new GLTFLoader().parseAsync(b64(D.glb).buffer,'');modelo=g.scene;modelo.traverse(o=>{if(o.isMesh)o.frustumCulled=false});S.add(modelo);mx=new THREE.AnimationMixer(modelo);mira=createAlvo(modelo,D.meta);
for(const c of g.animations)ac[c.name]=mx.clipAction(c);
const LOOP=['Idle','Defense_Idle'];
function toca(n,som=true){Object.values(sons).forEach(s=>{s.pause();s.currentTime=0});mx.stopAllAction();at=ac[n];at.reset();at.setLoop(LOOP.includes(n)?THREE.LoopRepeat:THREE.LoopOnce);at.clampWhenFinished=true;at.play();modelo.visible=true;
  document.querySelectorAll('#b button').forEach(b=>b.classList.toggle('on',b.dataset.c===n));if(som&&sons[n]&&$('#som').checked){sons[n].playbackRate=vel;sons[n].play().catch(()=>{})}}
mx.addEventListener('finished',()=>{const n=at.getClip().name;Object.values(sons).forEach(s=>s.pause());if(n==='Defense')toca('Defense_Idle');else if(n==='Destroy'){modelo.visible=false;setTimeout(()=>{if(!modelo.visible)toca('Idle')},900)}else toca('Idle')});
const pt=new THREE.Vector3();function quadro(dt){mira.restore();mx.update(dt);if(at===ac.Attack&&(at.isRunning()||window.TESTE))mira.apply(at.time,pt.copy(alvo.position))}
for(const n of['Idle','Summon','Attack','Defense','Defense_Idle','Damage','Destroy']){const b=document.createElement('button');b.textContent=n;b.dataset.c=n;b.onclick=()=>toca(n);$('#b').append(b)}
$('#vel').oninput=e=>{vel=+e.target.value;$('#vv').textContent=vel+'x'};
let px;r.domElement.addEventListener('pointerdown',e=>px=[e.clientX,e.clientY]);r.domElement.addEventListener('pointerup',e=>{if(Math.hypot(e.clientX-px[0],e.clientY-px[1])>5)return;const k=r.domElement.getBoundingClientRect(),ray=new THREE.Raycaster();ray.setFromCamera(new THREE.Vector2((e.clientX-k.left)/k.width*2-1,1-(e.clientY-k.top)/k.height*2),cam);const h=ray.intersectObject(mesa)[0];if(h&&Math.hypot(h.point.x,h.point.z)>.9){poeAlvo(h.point.x,h.point.z);toca('Attack')}});
const tam=()=>{const w=$('#v').clientWidth,h=$('#v').clientHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?52:35;cam.updateProjectionMatrix()};addEventListener('resize',tam);tam();
toca('Idle',false);const cl=new THREE.Clock();r.setAnimationLoop(()=>{const dt=Math.min(cl.getDelta(),.1);if(!window.TESTE){quadro(dt*vel);ct.update();r.render(S,cam)}});
window.L={THREE,S,cam,r,modelo,mx,ac,mira,alvo,poeAlvo,toca,quadro,em(n,t){toca(n,false);mira.restore();mx.setTime(0);at.time=t;quadro(0)},ct};window.PRONTO=true;
