// abre a pagina sem navegador: DOM do jsdom + placa de video falsa; confere se o modelo entra, comeca no Idle e os 7 clipes tocam. Nao mostra imagem.
import fs from 'fs';import vm from 'vm';import {JSDOM,VirtualConsole} from 'jsdom';import {pathToFileURL} from 'url';
const html=fs.readFileSync(process.argv[2],'utf8');const vc=new VirtualConsole();vc.on('jsdomError',e=>{});
const dom=new JSDOM(html,{url:'https://exemplo.test/',pretendToBeVisual:true,virtualConsole:vc});const w=dom.window,g=globalThis;
const sai=(k,v)=>Object.defineProperty(g,k,{value:v,configurable:true,writable:true});
for(const k of['window','document','HTMLElement','HTMLCanvasElement','HTMLImageElement','Event','MutationObserver','navigator','Node','Element'])sai(k,k==='window'?w:w[k]);sai('self',g);
const erros=[];process.on('unhandledRejection',e=>erros.push('rej '+(e?.stack||e)));process.on('uncaughtException',e=>erros.push('exc '+(e?.stack||e)));
sai('innerWidth',1200);sai('innerHeight',800);sai('devicePixelRatio',1);sai('addEventListener',w.addEventListener.bind(w));
let quadros=[];sai('requestAnimationFrame',f=>(quadros.push(f),quadros.length));w.requestAnimationFrame=g.requestAnimationFrame;sai('cancelAnimationFrame',()=>{});
sai('Worker',class{postMessage(){}terminate(){}});
const C={};let cid=1;const nomes=new Map();let desenhos=0;
const P={7936:'x',7937:'x',7938:'WebGL 2.0',35724:'WebGL GLSL ES 3.00',3379:8192,34076:8192,34024:8192,34930:16,35661:32,35660:16,34921:16,36347:1024,36348:30,36349:1024,36183:4,3386:[8192,8192],2978:[0,0,1200,800],3088:[0,0,1200,800],34852:8,35375:24,35376:65536,35371:14,36063:8,35373:14};
const gl=new Proxy({canvas:null,drawingBufferWidth:1200,drawingBufferHeight:800,VERSION:7938,SHADING_LANGUAGE_VERSION:35724,SCISSOR_BOX:3088,VIEWPORT:2978,
 getContextAttributes:()=>({alpha:true,antialias:true}),getExtension:n=>({getSupportedProfiles:()=>[]}),getSupportedExtensions:()=>[],getParameter:p=>p in P?P[p]:0,getShaderPrecisionFormat:()=>({precision:23,rangeMin:127,rangeMax:127}),
 getShaderParameter:()=>true,getProgramParameter:(p,q)=>q===gl.ACTIVE_UNIFORMS||q===gl.ACTIVE_ATTRIBUTES?0:true,getProgramInfoLog:()=>'',getShaderInfoLog:()=>'',getError:()=>0,isContextLost:()=>false,checkFramebufferStatus:()=>gl.FRAMEBUFFER_COMPLETE,getUniformLocation:()=>({}),getAttribLocation:()=>0,getUniformBlockIndex:()=>0,drawElements:()=>{desenhos++},drawArrays:()=>{desenhos++}},
 {get(t,k){if(k in t)return t[k];if(typeof k!=='string')return;if(/^[A-Z0-9_]+$/.test(k)){if(!nomes.has(k))nomes.set(k,900000+cid++);return nomes.get(k)}if(/^create/.test(k))return()=>({id:cid++});return()=>{}}});
w.HTMLCanvasElement.prototype.getContext=function(k){if(/webgl/.test(k)){return gl}return new Proxy({},{get:(t,q)=>q==='getImageData'?(x,y,a,b)=>({data:new Uint8ClampedArray(a*b*4),width:a,height:b}):()=>({})})};
// imagem falsa que "carrega" na hora
const criaNS=w.document.createElementNS.bind(w.document);let imgs=0;w.document.createElementNS=(ns,t)=>{const e=criaNS(ns,t);if(t==='img'){Object.defineProperty(e,'src',{set(v){imgs++;setTimeout(()=>e.dispatchEvent(new w.Event('load')),0)},get:()=>'x'});Object.defineProperty(e,'width',{value:64});Object.defineProperty(e,'height',{value:64})}return e};
class DT{constructor(){this.files=[];this.items={add:f=>this.files.push(f)}}};sai('DataTransfer',DT);
const inp=w.document.getElementById('file');let fs_=[];Object.defineProperty(inp,'files',{get:()=>fs_,set:v=>{fs_=v}});
const pv=w.document.getElementById('viewport');Object.defineProperty(pv,'clientWidth',{value:1200});Object.defineProperty(pv,'clientHeight',{value:800});
sai('createImageBitmap',undefined);
const mods=[...w.document.querySelectorAll('script[type=module]')].map(s=>s.textContent);
let i=0;for(const m of mods){const f=`/tmp/_m${i++}.mjs`;fs.writeFileSync(f,m);await import(pathToFileURL(f).href)}
const espera=ms=>new Promise(r=>setTimeout(r,ms)),passo=()=>{const q=quadros;quadros=[];q.forEach(f=>f(performance.now()))};
const $=k=>w.document.getElementById(k);
for(let k=0;k<200&&$('status').textContent!=='MODELO CARREGADO'&&!/ERRO/.test($('status').textContent);k++){await espera(50);passo()}
await espera(50);const txt=()=>[...$('clip').options].find(o=>o.value===$('clip').value)?.textContent;
console.log('estado:',$('status').textContent,'|',$('modelname').textContent,'|',$('modelmeta').textContent,'| imagens',imgs);console.log('comeca em:',txt(),'| botao',$('play').textContent,'| aviso visivel',$('toast').style.display,$('toast').textContent.slice(0,90));
for(const o of [...$('clip').options]){$('clip').value=o.value;$('clip').dispatchEvent(new w.Event('change'));const d0=desenhos;const rel=[];for(let k=0;k<26;k++){await espera(20);passo();rel.push($('clock').textContent)}console.log(txt(),'desenhou',desenhos-d0,'relogio',rel[0],'->',rel[25])}
console.log('erros:',erros.length,erros.slice(0,3).join('\n').slice(0,900));process.exit(erros.length?1:0);
