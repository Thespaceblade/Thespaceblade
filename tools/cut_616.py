import subprocess,sys,os,shutil
from PIL import Image,ImageDraw,ImageFont
W,H,X=880,440,.55
C=[("harlem",5.4,9.0,1,"The Battle of Harlem","2010"),("battle",2.6,9.7,1.18,"The Battle of New York","2012"),("sanctum",.4,3.5,1,"The Sanctum holds","2016"),
("village",1.9,5.3,1,"Thanos's children land","2018"),("reveal",0,2.8,1,"Identity revealed","2024"),("liberty",.4,4.0,1,"The Statue of Liberty","2024")]
def font(sz,b):
    f=ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc",sz*2,index=1 if b else 0); return f
os.makedirs("ov",exist_ok=True)
g=Image.new("RGBA",(W*2,H*2)); d=ImageDraw.Draw(g)
for y in range(H*2):
    f=max(0,(y/(H*2)-.62)/.38); d.line([(0,y),(W*2,y)],fill=(4,7,14,int(185*f**1.4)))
d.text((56,H*2-134),"616 NYC",font=font(27,1),fill="white"); 
for k,*_,t,y in C:
    im=g.copy(); d=ImageDraw.Draw(im); d.text((58,H*2-66),t,font=font(14,0),fill=(255,255,255,255)); d.text((W*2-56,H*2-66),y,font=font(14,0),fill=(255,255,255,255),anchor="ra"); im.resize((W,H),Image.LANCZOS).save(f"ov/{k}.png")
seq=C+[C[0]]; a=[];f="";L=[]
for i,(k,s,e,v,*_) in enumerate(seq):
    if i==len(C): e=s+X+.2
    a+=["-framerate","30","-i",f"clips/{k}/%04d.jpg","-loop","1","-framerate","30","-i",f"ov/{k}.png"]; n=round((e-s)/v*30)/30; L.append(n)
    f+=f"[{2*i}]trim={s}:{e},setpts=(PTS-STARTPTS)/{v},fps=30,crop=1320:660:0:48,scale={W}:{H}:flags=lanczos,format=gbrp[c{i}];[{2*i+1}]format=gbrap[o{i}];[c{i}][o{i}]overlay=format=gbrp:shortest=1,trim=0:{n},setpts=PTS-STARTPTS,settb=1/30,fps=30,format=gbrp[v{i}];"
cur="v0";t=L[0]
for i in range(1,len(seq)):
    f+=f"[{cur}][v{i}]xfade=transition=fade:duration={X}:offset={t-X:.4f}[x{i}];"; t+=L[i]-X; cur=f"x{i}"
end=t-L[-1]+X
f+=f"[{cur}]trim={X}:{end:.4f},setpts=PTS-STARTPTS,format=rgb24"
shutil.rmtree("reel",ignore_errors=True); os.makedirs("reel")
subprocess.run(["ffmpeg","-y","-loglevel","error",*a,"-filter_complex",f,"reel/%04d.png"],check=True)
print(len(os.listdir("reel")),"frames",end-X)
