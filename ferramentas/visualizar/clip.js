const PORT=+(process.argv[4]||8126);
const{chromium}=require('playwright'),fs=require('fs'),http=require('http'),pa=require('path');
const sv=http.createServer((q,r)=>fs.readFile(pa.join(__dirname,q.url),(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':q.url.endsWith('.js')?'text/javascript':q.url.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d)})).listen(PORT);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));await p.goto('http://localhost:'+PORT+'/clip.html');await p.waitForFunction('window.ok');
const W=420,H=420;await p.evaluate(([k,W,H])=>init(k,W,H),[process.argv[2],W,H]);
const J=JSON.parse(process.argv[3]);for(const n in J){const L=[];for(const y of J[n].y)for(const f of J[n].f)L.push([J[n].c||n,f,y,J[n].d||2.9,J[n].t||.5,J[n].u??.45]);const d=await p.evaluate(([L,c,W,H])=>sheet(L,c,W,H),[L,J[n].f.length,W,H]);fs.writeFileSync(`out/k_${n}.jpg`,Buffer.from(d.split(',')[1],'base64'))}await b.close();sv.close()})()
