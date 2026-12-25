import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
S=sys.argv[1]+"/"; U="/root/.claude/uploads/913a21d0-62d8-5a2a-bab0-04fbaa81dec3/e8180651-image.png"
LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); C=np.array([18,18,18.])
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s)
ph=Image.open(U).convert("RGB")
ph=ImageEnhance.Color(ph).enhance(0.12); ph=ImageEnhance.Contrast(ph).enhance(1.15)
ph=ph.resize((1080,1440),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
def make(H,py,top,lines,fs,ty,lh,out):
    W=1080; can=np.zeros((H,W,3))+C; a=np.asarray(ph).astype(float)
    y0=max(0,-py); a=a[y0:y0+H-max(py,0)]; can[max(py,0):max(py,0)+a.shape[0]]=a
    y=np.arange(H)[:,None,None]
    k=np.clip(1-(y-max(py,0))/top,0,1)**1.3*0.95  # fade into carbon at top
    k=np.maximum(k,np.clip((y-(H-160))/160,0,1)*0.7)
    can=can*(1-k)+C*k
    img=Image.fromarray(can.astype(np.uint8)); d=ImageDraw.Draw(img)
    x=74; t="FIT AT 40 · NO EXCUSES"; f=F("Mont800.ttf",30); xx=x
    for ch in t: d.text((xx,ty-70),ch,font=f,fill=LIME); xx+=f.getlength(ch)+4
    B=F("Bebas.ttf",fs); yy=ty
    for parts in lines:
        xx=x
        for s,c in parts: d.text((xx,yy),s,font=B,fill=c); xx+=B.getlength(s)
        yy+=lh
    d.rectangle([76,yy+20,216,yy+30],fill=LIME)
    m=F("Mont600.ttf",28); d.text((1006-m.getlength("@izzi_zean"),H-80),"@izzi_zean",font=m,fill=OFF)
    img.save(out,quality=95)
L=[[("NOT MY BEST YEAR,",OFF)],[("BUT I LEARNED",OFF)],[("A ",OFF),("LOT.",LIME)]]
make(1920,480,520,L,150,230,140,S+"quote/q916.jpg")
make(1350,260,300,L,98,140,92,S+"quote/q45.jpg")
