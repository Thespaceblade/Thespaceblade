"""Cut the orbit shots into one seamless loop. usage: cut_616.py <frames dir> <out dir>"""
import os,shutil,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
SRC,OUT=sys.argv[1:3]
W,H,X,SKIP=1200,600,.9,4
# "cover" is the composited frames from tools/cover_616, which carry their own text
C=[("cover","","","null"),("battle","The Battle of New York","2012","eq=contrast=1.06:gamma=.93:saturation=1.12"),("ultron","Avengers Tower","2015","eq=gamma=1.14:saturation=1.05"),
("liberty","The Statue of Liberty","2024","eq=gamma=1.06"),("incursion","The Incursion","2027","eq=gamma=1.4:contrast=1.06:saturation=1.15")]
font=lambda sz,b:ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc",sz*2,index=1 if b else 0)
os.makedirs("ov",exist_ok=True)
LOGO=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"logo_616.png")); LOGO=LOGO.resize((LOGO.width*132//LOGO.height,132),Image.LANCZOS)
for k,t,y,_ in C:
    im=Image.new("RGBA",(W*2,H*2)); d=ImageDraw.Draw(im)
    if k=="cover": im.resize((W,H)).save(f"ov/{k}.png"); continue
    for r in range(H*2):
        f=max(0,(r/(H*2)-.66)/.34); d.line([(0,r),(W*2,r)],fill=(4,7,14,int(190*f**1.4)))
    im.alpha_composite(LOGO,(76,H*2-242)); d.text((78,H*2-90),"Every MCU moment in New York, on a real 3D model of the city",font=font(20,0),fill="white")
    d.text((W*2-76,H*2-90),f"{t}, {y}",font=font(20,0),fill="white",anchor="ra")
    im.resize((W,H),Image.LANCZOS).save(f"ov/{k}.png")
seq=C+[C[0]]; a=[]; f=""; L=[]
for i,(k,_,_,g) in enumerate(seq):
    n=(len(os.listdir(f"{SRC}/{k}"))-SKIP)/30
    if i==len(C): n=X+.2
    L.append(n); a+=["-framerate","30","-start_number",str(SKIP),"-i",f"{SRC}/{k}/%04d.jpg","-loop","1","-framerate","30","-i",f"ov/{k}.png"]
    crop="null" if k=="cover" else "crop=1584:792:0:72"
    f+=f"[{2*i}]{crop},scale={W}:{H}:flags=lanczos,{g},format=gbrp[c{i}];[{2*i+1}]format=gbrap[o{i}];[c{i}][o{i}]overlay=format=gbrp:shortest=1,trim=0:{n},setpts=PTS-STARTPTS,settb=1/30,fps=30,format=gbrp[v{i}];"
cur,t="v0",L[0]
for i in range(1,len(seq)):
    f+=f"[{cur}][v{i}]xfade=transition=fade:duration={X}:offset={t-X:.4f}[x{i}];"; t+=L[i]-X; cur=f"x{i}"
f+=f"[{cur}]trim={X}:{t-L[-1]+X:.4f},setpts=PTS-STARTPTS,format=rgb24"
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
subprocess.run(["ffmpeg","-y","-loglevel","error",*a,"-filter_complex",f,f"{OUT}/%04d.png"],check=True)
print(len(os.listdir(OUT)),"frames")
