import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
S=sys.argv[1]; out=sys.argv[2]; fs=[int(x) for x in sys.argv[3:]]
ims=[]
for f in fs:
    t=0.9+f/30
    raw=subprocess.check_output(["ffmpeg","-loglevel","error","-ss",f"{t:.4f}","-i",S+"/futsal/f.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"])
    im=Image.fromarray(np.frombuffer(raw,np.uint8).reshape(1024,576,3)); d=ImageDraw.Draw(im)
    for g in range(0,576,48): d.line([g,0,g,1024],fill=(255,255,0) if g%96==0 else (120,120,0),width=1); d.text((g+2,2),str(g),fill="yellow")
    for g in range(0,1024,48): d.line([0,g,576,g],fill=(255,255,0) if g%96==0 else (120,120,0),width=1); d.text((2,g+2),str(g),fill="yellow")
    d.rectangle([200,0,280,16],fill="black"); d.text((205,2),f"f{f}",fill="cyan")
    ims.append(im)
sh=Image.new("RGB",(580*len(ims),1024),"white")
for i,im in enumerate(ims): sh.paste(im,(i*580,0))
sh.save(out,quality=88)
