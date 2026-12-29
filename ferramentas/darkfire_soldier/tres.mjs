// carrega o .glb (sem as imagens) no GLTFLoader do Three.js e toca os 7 clipes no AnimationMixer, sem desenhar
import fs from 'fs';import * as T from 'three';import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const b=fs.readFileSync(process.argv[2]);const n=b.readUInt32LE(12);const g=JSON.parse(b.subarray(20,20+n));const bin=b.subarray(28+n);
delete g.images;delete g.textures;delete g.samplers;g.materials=g.materials.map(m=>({name:m.name}));g.buffers=[{byteLength:g.buffers[0].byteLength,uri:'data:application/octet-stream;base64,'+bin.subarray(0,g.buffers[0].byteLength).toString('base64')}];
globalThis.ProgressEvent??=class{};const d=await new GLTFLoader().parseAsync(JSON.stringify(g),'');
const sc=d.scene,mx=new T.AnimationMixer(sc);let corpo;sc.traverse(o=>{if(o.isSkinnedMesh&&o.name.startsWith('Darkfire_Soldier'))corpo??=o});
console.log('three',T.REVISION,'clipes',d.animations.map(a=>a.name+' '+a.duration.toFixed(3)).join(', '),'ossos',corpo.skeleton.bones.length);
const v=new T.Vector3();const pos=()=>{sc.updateMatrixWorld(true);corpo.skeleton.update();const r=[];for(let i=0;i<corpo.geometry.attributes.position.count;i+=3){corpo.getVertexPosition(i,v);v.applyMatrix4(corpo.matrixWorld);r.push(v.x,v.y,v.z)}return r};
const P={};for(const a of d.animations){mx.stopAllAction();const c=mx.clipAction(a);c.reset().setLoop(T.LoopOnce);c.clampWhenFinished=true;c.play();let ymin=9,tops=[];const N=Math.round(a.duration*30);for(let f=0;f<=N;f++){mx.setTime(Math.min(f/30,a.duration-1e-5));if(f%6&&f!=N)continue;const p=pos();let lo=9,hi=-9;for(let i=1;i<p.length;i+=3){lo=Math.min(lo,p[i]);hi=Math.max(hi,p[i])}ymin=Math.min(ymin,lo);if(f==0)P[a.name+'0']=p;if(f==N)P[a.name+'1']=p;if(f==0||f==N)tops.push(hi.toFixed(3))}
let on=0;sc.traverse(o=>{if(o.isBone&&o.name.startsWith('fx_')&&o.scale.x>.0011)on++});console.log(a.name,'topo inicio/fim',tops.join(' / '),'y min',ymin.toFixed(3),'efeitos acesos no fim',on)}
const D=(a,b)=>Math.max(...P[a].map((x,i)=>Math.abs(x-P[b][i]))).toFixed(5);
console.log('emendas',['Idle1','Attack0','Attack1','Damage0','Damage1','Defense0','Destroy0','Summon1'].map(k=>k+' '+D(k,'Idle0')).join(', '),'Defense1-DefIdle0',D('Defense1','Defense_Idle0'),'DefIdle loop',D('Defense_Idle1','Defense_Idle0'));
