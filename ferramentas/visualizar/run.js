const{chromium}=require('playwright'),fs=require('fs'),http=require('http'),pa=require('path');
const sv=http.createServer((q,r)=>{const f=pa.join(__dirname,q.url=='/'?'index.html':q.url);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d)})}).listen(8123);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
for(const k of (process.argv[2]||'n,d,s').split(',')){const p=await b.newPage();p.setDefaultTimeout(0);p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:8123/');await p.waitForFunction('window.ok');await p.evaluate(k=>load(k),k);
const o=await p.evaluate(()=>meas());console.log('\n#####',k);for(const x in o)console.log(x,JSON.stringify(o[x]));
for(const n of['Idle','Summon','Attack','Defense','Defense_Idle','Damage','Destroy'].filter(()=>!process.argv[2])){const d=await p.evaluate(([n])=>sheet(n,8),[n]);fs.writeFileSync(`out/${k}_${n}.jpg`,Buffer.from(d.split(',')[1],'base64'))}await p.close()}
await b.close();sv.close()})()
