// usage: cap.mjs <out> <mode> keys...   mode: still | clip:<seconds>:<fps>:<w>x<h>[:warm seconds]
import { spawn } from 'node:child_process'; import { createServer } from 'node:http';
import { readFileSync, writeFileSync, existsSync, mkdtempSync, statSync, mkdirSync } from 'node:fs';
import { join, extname, normalize } from 'node:path'; import { tmpdir } from 'node:os';
const root=process.env.NYC616, [out,mode,...keys]=process.argv.slice(2); mkdirSync(out,{recursive:true});
const T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.bin':'application/octet-stream','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.jpg':'image/jpeg'};
const server=createServer((q,r)=>{const p=normalize(join(root,decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/,'')||'index.html'));if(!p.startsWith(root)||!existsSync(p)||statSync(p).isDirectory()){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':T[extname(p)]||'application/octet-stream'});r.end(readFileSync(p))});
await new Promise(r=>server.listen(0,'127.0.0.1',r)); const site='http://127.0.0.1:'+server.address().port;
const m=mode.split(':'), clip=m[0]==='clip', [W,H]=clip?m[3].split('x').map(Number):[1056,528], port=9900+Math.floor(Math.random()*900);
const chrome=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--no-first-run','--no-default-browser-check',`--window-size=${W},${H}`,`--remote-debugging-port=${port}`,`--user-data-dir=${mkdtempSync(join(tmpdir(),'cap-'))}`,'about:blank'],{stdio:'ignore'});
const sleep=t=>new Promise(r=>setTimeout(r,t)); let tabs; for(let i=0;i<60&&!tabs;i++){await sleep(200);try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json()}catch{}}
const ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0; const P=new Map(); ws.onmessage=e=>{const d=JSON.parse(e.data);if(P.has(d.id)){P.get(d.id)(d);P.delete(d.id)}};
const send=(method,params={})=>new Promise(r=>{P.set(++id,r);ws.send(JSON.stringify({id,method,params}))}), ev=async x=>(await send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true})).result?.result?.value;
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});
await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const R=requestAnimationFrame.bind(window),N=performance.now.bind(performance);let q=[],held=false,t=0;
 window.requestAnimationFrame=f=>held?(q.push(f),q.length):R(n=>held?q.push(f):f(n)); performance.now=()=>held?t:N();
 window.__hold=()=>{t=N();held=true}; window.__step=ms=>{t+=ms;const c=q;q=[];for(const f of c)f(t)};})()`});
const HIDE=`(()=>{const c=[...document.querySelectorAll('canvas')].sort((a,b)=>b.width*b.height-a.width*a.height)[0];const s=document.createElement('style');s.textContent='body *{visibility:hidden!important}canvas.cap__{visibility:visible!important}';c.classList.add('cap__');document.head.append(s)})()`;
const shot=async f=>{const r=await send('Page.captureScreenshot',{format:'jpeg',quality:clip?96:85});writeFileSync(f,Buffer.from(r.result.data,'base64'))};
for(const key of keys){ await send('Page.navigate',{url:'about:blank'});await sleep(200);await send('Page.navigate',{url:`${site}/map.html?bench=1#${key}`});
 let ok=false;const t0=Date.now();while(Date.now()-t0<45000){await sleep(250);if(ok=await ev(`!!(window.NYC&&NYC.views[0]&&NYC.views[0].state==='ready'&&NYC.views[0].key==='${key}')`))break}
 if(!ok){console.log(key,'did not load');continue}
 await sleep(clip?5000:3000);await ev(HIDE);
 if(!clip){await shot(`${out}/${key}.jpg`);console.log(key,((Date.now()-t0)/1000).toFixed(1)+'s');continue}
 const n=Math.round(m[1]*m[2]),dt=1000/m[2]; mkdirSync(`${out}/${key}`,{recursive:true});await ev('__hold()');
 for(let i=0;i<Math.round((m[4]||0)*m[2]);i++)await ev(`__step(${dt})`);
 const sub=+(m[5]||1), z=+(m[6]||0); if(z)await ev(`window.__f0=NYC.views[0].cam.fov`);
 for(let i=0;i<n;i++){if(z)await ev(`NYC.views[0].cam.fov=__f0*(1-${z}*${i}/${n})`);for(let j=0;j<sub;j++)await ev(`__step(${sub>1?1000/m[2]/sub:dt})`);await shot(`${out}/${key}/${String(i).padStart(4,'0')}.jpg`)} console.log(key,n,'frames',((Date.now()-t0)/1000).toFixed(1)+'s')}
ws.close();chrome.kill();server.close();process.exit(0);
