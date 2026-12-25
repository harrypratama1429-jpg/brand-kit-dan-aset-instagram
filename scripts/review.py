import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw
S=sys.argv[1]; step=int(sys.argv[2]); a=int(sys.argv[3]); b=int(sys.argv[4]); out=sys.argv[5]
faces=json.load(open(S+"/futsal/faces.json"))
raw=subprocess.check_output(["ffmpeg","-loglevel","error","-ss","0.9","-t","16.5","-i",S+"/futsal/f.mp4","-f","rawvideo","-pix_fmt","rgb24","-"])
fr=np.frombuffer(raw,np.uint8).reshape(-1,1024,576,3)
idx=list(range(a,min(b,len(fr)),step)); cols=5; tw,th=288,512
sheet=Image.new("RGB",(cols*(tw+4),((len(idx)+cols-1)//cols)*(th+4)),"white")
for k,i in enumerate(idx):
    im=Image.fromarray(fr[i]); d=ImageDraw.Draw(im)
    for x,y,w,h,s in faces[i]: d.rectangle([x,y,x+w,y+h],outline=(255,0,0),width=3)
    for gx in range(0,576,96): d.line([gx,0,gx,1024],fill=(255,255,0),width=1)
    for gy in range(0,1024,128): d.line([0,gy,576,gy],fill=(255,255,0),width=1)
    d.rectangle([0,0,90,30],fill="black"); d.text((5,5),f"f{i}",fill="yellow")
    sheet.paste(im.resize((tw,th)),((k%cols)*(tw+4),(k//cols)*(th+4)))
sheet.save(out,quality=85)
