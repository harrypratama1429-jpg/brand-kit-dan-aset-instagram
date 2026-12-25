import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]+"/"; base=sys.argv[2]; watch=sys.argv[3]; out=sys.argv[4]
LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s)
img=Image.open(base).convert("RGBA"); W,H=img.size
# stats panel
ov=Image.new("RGBA",img.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
od.rounded_rectangle([60,780,1020,1000],28,fill=(18,18,18,200),outline=(41,41,41,255),width=2)
img=Image.alpha_composite(img,ov); d=ImageDraw.Draw(img)
B=F("Bebas.ttf",130); L=F("Mont800.ttf",26)
cols=[("52:58","DURASI",OFF),("303","KKAL",LIME),("100","BPM",OFF)]
cw=960/3
for i,(v,l,c) in enumerate(cols):
    cx=60+cw*i+cw/2
    d.text((cx-B.getlength(v)/2,805),v,font=B,fill=c)
    tw=sum(L.getlength(ch)+4 for ch in l)-4; x=cx-tw/2
    for ch in l: d.text((x,950),ch,font=L,fill=STEEL); x+=L.getlength(ch)+4
    if i: d.line([60+cw*i,815,60+cw*i,975],fill=(60,60,60),width=2)
# watch circle
w=Image.open(watch).convert("RGB"); cx,cy,r=530,840,262
w=w.crop((cx-r,cy-r,cx+r,cy+r)).resize((360,360),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2))
m=Image.new("L",(360,360),0); ImageDraw.Draw(m).ellipse([0,0,359,359],fill=255)
x0,y0=45,1430
sh=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([x0-6,y0+4,x0+372,y0+382],fill=(0,0,0,150))
img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(14)))
img.paste(w,(x0,y0),m); d=ImageDraw.Draw(img)
d.ellipse([x0-5,y0-5,x0+365,y0+365],outline=LIME,width=7)
img.convert("RGB").save(out,quality=95)
