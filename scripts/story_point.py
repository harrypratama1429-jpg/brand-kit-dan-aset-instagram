import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
S=sys.argv[1]+"/"; U=sys.argv[2]; out=sys.argv[3]
LIME=(212,255,0); OFF=(245,245,245); C=np.array([18,18,18.]); W,H=1080,1920
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s)
ph=Image.open(U).convert("RGB"); ph=ImageEnhance.Contrast(ph).enhance(1.05); ph=ImageEnhance.Color(ph).enhance(0.92)
ph=ph.resize((1080,1440),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
py=590; can=np.zeros((H,W,3))+C; can[py:]=np.asarray(ph).astype(float)[:H-py]
y=np.arange(H)[:,None,None]
k=np.maximum(np.clip(1-(y-py)/260,0,1)**1.3*0.97, np.clip((y-(H-170))/170,0,1)*0.6)
img=Image.fromarray((can*(1-k)+C*k).astype(np.uint8)); d=ImageDraw.Draw(img)
xx=74; f=F("Mont800.ttf",32)
for ch in "FIT AT 40 · TIPS": d.text((xx,170),ch,font=f,fill=LIME); xx+=f.getlength(ch)+4
B=F("Bebas.ttf",140)
d.text((70,220),"TAU GA ",font=B,fill=OFF); d.text((70+B.getlength("TAU GA "),220),"BEDANYA",font=B,fill=LIME)
d.text((70,355),"WARMING UP &",font=B,fill=OFF)
d.text((70,490),"STRETCHING?",font=B,fill=OFF)
d.rectangle([76,660,216,670],fill=LIME)
m=F("Mont600.ttf",30); d.text((1006-m.getlength("@izzi_zean"),1830),"@izzi_zean",font=m,fill=OFF)
img.save(out,quality=95)
