const {chromium}=require("playwright"),fs=require("fs");
const [src,out,scale,part="0/1"]=process.argv.slice(2),[k,m]=part.split("/").map(Number);
(async()=>{const b=await chromium.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",args:["--allow-file-access-from-files","--disable-web-security"]});const p=await b.newPage({viewport:{width:1280,height:640},deviceScaleFactor:+scale});
await p.goto("file://"+__dirname+"/comp.html");await p.evaluate(()=>Promise.all([document.fonts.load("290px Anton"),document.fonts.load("600 25px Inter")]));
const u=f=>"data:image/jpeg;base64,"+fs.readFileSync(f).toString("base64");fs.mkdirSync(out,{recursive:true});const F=fs.readdirSync(src+"/b").sort(),n=F.length;
for(let i=k;i<n;i+=m){await p.evaluate(async([c,mk,dx])=>{const l=async s=>{const i=new Image;i.src=s;await i.decode();return i};const mi=await l(mk);await l(c);
 const cv=document.createElement("canvas");cv.width=mi.width;cv.height=mi.height;const g=cv.getContext("2d");g.filter="brightness(1.9) contrast(3)";g.drawImage(mi,0,0);const mu=cv.toDataURL("image/jpeg",.95);await l(mu);
 sky.style.backgroundImage=city.style.backgroundImage=`url(${c})`;city.style.webkitMaskImage=`url(${mu})`;t.style.transform=`translateX(${dx}px)`;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))},[u(`${src}/b/${F[i]}`),u(`${src}/m/${F[i]}`),n>9?18*Math.sin(2*Math.PI*i/n):0]);
await p.screenshot({path:`${out}/${F[i].replace("jpg","png")}`})}await b.close()})()
