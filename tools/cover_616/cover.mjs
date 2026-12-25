// usage: orbit.mjs <out> <size WxH> <pixel ratio> <job.json>   job: [{key, label, warm, poses:[{name,off,az,h,r,fov}], move:{from,to,secs}}]
import { spawn } from 'node:child_process'; import { createServer } from 'node:http';
import { readFileSync, writeFileSync, existsSync, mkdtempSync, statSync, mkdirSync } from 'node:fs';
import { join, extname, normalize } from 'node:path'; import { tmpdir } from 'node:os';
const root=process.env.NYC616, [out,size,ratio,jobFile]=process.argv.slice(2); mkdirSync(out,{recursive:true});
const T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.bin':'application/octet-stream','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.jpg':'image/jpeg'};
const server=createServer((q,r)=>{const p=normalize(join(root,decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/,'')||'index.html'));if(!p.startsWith(root)||!existsSync(p)||statSync(p).isDirectory()){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':T[extname(p)]||'application/octet-stream'});r.end(readFileSync(p))});
await new Promise(r=>server.listen(0,'127.0.0.1',r)); const site='http://127.0.0.1:'+server.address().port;
const jobs=JSON.parse(readFileSync(jobFile,'utf8')), clip=true, FPS=30, [W,H]=size.split('x').map(Number), port=9900+Math.floor(Math.random()*900);
const chrome=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--no-first-run','--no-default-browser-check',`--window-size=${W},${H}`,`--remote-debugging-port=${port}`,`--user-data-dir=${mkdtempSync(join(tmpdir(),'cap-'))}`,'about:blank'],{stdio:'ignore'});
const sleep=t=>new Promise(r=>setTimeout(r,t)); let tabs; for(let i=0;i<60&&!tabs;i++){await sleep(200);try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json()}catch{}}
const ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0; const P=new Map(); ws.onmessage=e=>{const d=JSON.parse(e.data);if(P.has(d.id)){P.get(d.id)(d);P.delete(d.id)}};
const send=(method,params={})=>new Promise(r=>{P.set(++id,r);ws.send(JSON.stringify({id,method,params}))}), ev=async x=>(await send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true})).result?.result?.value;
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:+ratio,mobile:false});
await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const R=requestAnimationFrame.bind(window),N=performance.now.bind(performance);let q=[],held=false,t=0;
 window.requestAnimationFrame=f=>held?(q.push(f),q.length):R(n=>held?q.push(f):f(n)); performance.now=()=>held?t:N();
 window.__hold=()=>{t=N();held=true}; window.__step=ms=>{t+=ms;const c=q;q=[];for(const f of c)f(t)};})()`});
const HIDE=`(()=>{const c=[...document.querySelectorAll('canvas')].sort((a,b)=>b.width*b.height-a.width*a.height)[0];const s=document.createElement('style');s.textContent='body *{visibility:hidden!important}canvas.cap__{visibility:visible!important}';c.classList.add('cap__');document.head.append(s)})()`;
const shot=async f=>{const r=await send('Page.captureScreenshot',{format:'jpeg',quality:clip?96:85});writeFileSync(f,Buffer.from(r.result.data,'base64'))};

// The camera circles a labelled landmark: az in degrees, h height above the ground, r distance, off a shift of the aim point.
const RIG=label=>`(()=>{const v=NYC.views[0],l=v.S.labels.find(l=>JSON.stringify([l.t,l.text,l.name,l.s,(v.labelEls[v.S.labels.indexOf(l)]||{}).textContent]).includes(${JSON.stringify(label)}));
 if(!l)return 'no label: '+v.labelEls.map(e=>e.textContent).join(' | ');
 const c=l.p.clone();v.swing=0;v.fly=null;v.controls.autoRotate=false;v.controls.update=()=>{v.swing=0;const q=window.__q;if(!q)return;const a=q.az*Math.PI/180;if(q.rel){const T=v.home.t,d=v.home.p.clone().sub(T),x=d.x*Math.cos(a)+d.z*Math.sin(a),z=-d.x*Math.sin(a)+d.z*Math.cos(a);v.controls.target.copy(T);v.cam.position.set(T.x+x*q.r,v.home.p.y+q.h,T.z+z*q.r);v.cam.lookAt(T);v.cam.updateMatrixWorld();return}v.controls.target.set(c.x+q.off[0],q.off[1],c.z+q.off[2]);
 v.cam.position.set(v.controls.target.x+Math.sin(a)*q.r,q.h,v.controls.target.z+Math.cos(a)*q.r);v.cam.fov=q.fov;v.cam.lookAt(v.controls.target);v.cam.updateMatrixWorld()};return JSON.stringify([c.x,c.y,c.z].map(Math.round))+' home '+JSON.stringify([v.home.p.x-c.x,v.home.p.y,v.home.p.z-c.z,v.home.t.x-c.x,v.home.t.y,v.home.t.z-c.z,v.home.fov].map(Math.round))})()`;
for(const j of jobs){const key=j.key;await send('Page.navigate',{url:'about:blank'});await sleep(200);await send('Page.navigate',{url:`${site}/map.html?bench=1#${key}`});
 let ok=false;const t0=Date.now();while(Date.now()-t0<45000){await sleep(250);if(ok=await ev(`!!(window.NYC&&NYC.views[0]&&NYC.views[0].state==='ready'&&NYC.views[0].key==='${key}')`))break}
 if(!ok){console.log(key,'did not load');continue}
 await sleep(5000);await ev(HIDE);await ev("dispatchEvent(new PointerEvent('pointerdown')),0");if(j.label)console.log(key,await ev(RIG(j.label)));else await ev('NYC.views[0].swing=0');if(j.centered)await ev('NYC.views[0].opts.inset=null,0');await ev('__hold()');
 const step=n=>ev(`(()=>{for(let i=0;i<${n};i++)__step(${1000/FPS})})()`), pose=q=>ev(`window.__q=${JSON.stringify(q)}`);
 if(j.poses){await pose(j.poses[0]);await step(Math.round((j.warm||0)*FPS));for(const q of j.poses){await pose(q);await step(6);await shot(`${out}/${key}-${q.name}.jpg`)}}
 if(j.still){await step(Math.round(j.warm*FPS));for(let i=0;i<4;i++){await step(5);await shot(`${out}/${key}.jpg`)}}
 if(j.orbit){const {base,amp,rise,frames:n}=j.orbit;mkdirSync(`${out}/b`,{recursive:true});mkdirSync(`${out}/m`,{recursive:true});
  const at=i=>({...base,az:base.az+amp*Math.sin(2*Math.PI*i/n),h:base.h+rise*Math.sin(2*Math.PI*i/n+1)}),nm=i=>String(i).padStart(4,'0')+'.jpg';
  await pose(at(0));await step(Math.round((j.warm||0)*FPS)+6);for(let i=0;i<8;i++){await step(4);await shot(`${out}/skip.jpg`)}
  for(let i=0;i<n;i++){await pose(at(i));await step(1);await shot(`${out}/b/${nm(i)}`)}
  await ev(j.matte);for(let i=0;i<n;i++){await pose(at(i));await step(1);await shot(`${out}/m/${nm(i)}`)}j.matte=0}
 if(j.probe)console.log(await ev(j.probe));if(j.matte){await ev(j.matte);await step(2);await shot(`${out}/${key}-matte.jpg`)}
 if(j.move){const {from:a,to:b,secs}=j.move,n=Math.round(secs*FPS),mix=(x,y,k)=>Array.isArray(x)?x.map((v,i)=>mix(v,y[i],k)):x+(y-x)*k;mkdirSync(`${out}/${key}`,{recursive:true});
  await pose(a);await step(Math.round((j.warm||0)*FPS)+6);
  for(let i=0;i<n;i++){const k=i/(n-1);await pose(Object.fromEntries([['rel',!!a.rel]].concat(['off','az','h','r','fov'].map(p=>[p,mix(a[p],b[p],k)]))));await step(1);await shot(`${out}/${key}/${String(i).padStart(4,'0')}.jpg`)}}
 console.log(key,((Date.now()-t0)/1000).toFixed(1)+'s')}
ws.close();chrome.kill();server.close();process.exit(0);
