const W=1280,H=640,P=Math.PI*2,sn=x=>Math.sin(P*x),cs=x=>Math.cos(P*x),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mx=(a,b,f)=>a+(b-a)*f,fr=x=>x-Math.floor(x);
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
let g;const im={},S={};
const lin=(x0,y0,x1,y1,...c)=>{const q=g.createLinearGradient(x0,y0,x1,y1);c.forEach((k,i)=>q.addColorStop(i/(c.length-1),k));return q},rad=(x,y,r,...c)=>{const q=g.createRadialGradient(x,y,0,x,y,r);c.forEach((k,i)=>q.addColorStop(i/(c.length-1),k));return q};
const bg=(...c)=>{g.fillStyle=c.length>1?lin(0,0,0,H,...c):c[0];g.fillRect(0,0,W,H);g.translate(0,dy)};
const txt=(s,x,y,z,f,c,o={})=>{g.save();g.font=`${o.w||400} ${z}px '${f}'`;g.letterSpacing=(o.ls||0)*z+'px';g.textAlign=o.a||'left';g.textBaseline=o.b||'alphabetic';g.lineJoin='round';if(o.sh){g.shadowColor=o.sh;g.shadowBlur=o.sb||30}if(o.st){g.strokeStyle=o.st;g.lineWidth=o.sw||8;g.strokeText(s,x,y)}g.fillStyle=c;g.fillText(s,x,y);const m=g.measureText(s).width;g.restore();return m};
const tw=(s,z,f,o={})=>{g.save();g.font=`${o.w||400} ${z}px '${f}'`;g.letterSpacing=(o.ls||0)*z+'px';const m=g.measureText(s).width;g.restore();return m};
const rr=(x,y,w,h,r,f,s,l=2)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=l;g.stroke()}};
const card=(x,y,w,h,r,f,c='rgba(0,0,0,.35)',b=30)=>{g.save();g.shadowColor=c;g.shadowBlur=b;g.shadowOffsetY=b/3;rr(x,y,w,h,r,f);g.restore()};
const ci=(x,y,r,f,s,l=2)=>{g.beginPath();g.arc(x,y,r,0,P);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=l;g.stroke()}};
const ln=(p,c,l=2,o={})=>{g.save();g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));if(o.z)g.closePath();g.lineJoin=g.lineCap='round';if(o.f){g.fillStyle=o.f;g.fill()}if(c){g.strokeStyle=c;g.lineWidth=l;if(o.d)g.setLineDash(o.d);g.lineDashOffset=o.o||0;g.stroke()}g.restore()};
const at=(x,y,r,k,f)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);f();g.restore()},al=(a,f)=>{g.save();g.globalAlpha*=cl(a);f();g.restore()};
const cap=()=>{};
const check=(x,y,k,c,l=5)=>ln([[x-7*k,y],[x-2*k,y+6*k],[x+8*k,y-7*k]],c,l);
const along=(p,u)=>{if(!p.L){p.L=[0];for(let i=1;i<p.length;i++)p.L.push(p.L[i-1]+Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]))}const s=fr(u)*p.L[p.length-1];let i=p.L.findIndex(v=>v>s);if(i<1)i=1;const f=(s-p.L[i-1])/(p.L[i]-p.L[i-1]||1),a=p[i-1],b=p[i];return[mx(a[0],b[0],f),mx(a[1],b[1],f),Math.atan2(b[1]-a[1],b[0]-a[0])]};
const layer=(a,f)=>{if(a<=.01)return;const k=g.canvas.width/W,o=g,q=layer.c||(layer.c=document.createElement('canvas'));q.width=o.canvas.width;q.height=o.canvas.height;g=q.getContext('2d');g.scale(k,k);f();g=o;g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=cl(a);g.drawImage(q,0,0);g.restore()};
// the real Blue Marble photo, turned by a radians about a vertical axis
const globe=(X,Y,R,a)=>{const k=g.canvas.width/W,r=Math.round(R*k),n=2*r+1,q=im.earth;if(!globe.p){const c=document.createElement('canvas');c.width=q.width;c.height=q.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(q,0,0);globe.p=x.getImageData(0,0,c.width,c.height)}
const p=globe.p,w=p.width,d=p.data,cx=w*.4997,cy=w*.4990,pr=w*.4435,o=new ImageData(n,n),e=o.data,ca=Math.cos(a),sa=Math.sin(a);
for(let v=0;v<n;v++)for(let u=0;u<n;u++){const x=(u-r)/r,y=(v-r)/r,h=x*x+y*y;if(h>1.02)continue;const z=Math.sqrt(Math.max(0,1-h));let sx=x*ca+z*sa,sz=z*ca-x*sa,sy=y;const m=Math.hypot(sx,sy),lim=.99;if(m>lim){sx*=lim/m;sy*=lim/m}
const fx=cx+sx*pr,fy=cy+sy*pr,x0=fx|0,y0=fy|0,tx=fx-x0,ty=fy-y0,b=(y0*w+x0)*4,j=(v*n+u)*4;const rim=Math.pow(1-z,2.4)*.62;for(let c=0;c<3;c++){let l=(d[b+c]*(1-tx)+d[b+4+c]*tx)*(1-ty)+(d[b+w*4+c]*(1-tx)+d[b+w*4+4+c]*tx)*ty;l=l*1.08+[70,140,255][c]*rim;e[j+c]=l}
e[j+3]=255*cl((1-Math.sqrt(h))*r+.5)}
const t=document.createElement('canvas');t.width=t.height=n;t.getContext('2d').putImageData(o,0,0);g.drawImage(t,X-R,Y-R,2*R,2*R)};
