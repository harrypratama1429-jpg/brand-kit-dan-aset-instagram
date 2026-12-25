import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S=sys.argv[1]+"/"; base=sys.argv[2]; watch=sys.argv[3]; out=sys.argv[4]
LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s)
W,H=1080,1920
p=Image.open(base).convert("RGB"); PH=1560; s=PH/p.height; PY=330
p=p.resize((round(p.width*s),PH),Image.LANCZOS)
cx=int(615*s); p=p.crop((cx-540,0,cx+540,PH))
bg=Image.new("RGB",(W,H),CARB); bg.paste(p,(0,PY)); p=bg
p=ImageEnhance.Contrast(p).enhance(1.05)
img=p.convert("RGBA")
# gradients top & bottom
g=Image.new("L",(1,H))
for y in range(H):
    t=255 if y<PY else (max(0,1-(y-PY)/330)**1.3*255 if y<PY+330 else 0)
    b=min(255,max(0,(y-1400)/(PY+PH-1400))**1.1*255) if y>1400 else 0
    g.putpixel((0,y),int(max(t,b)))
ov=Image.new("RGBA",(W,H),CARB+(0,)); ov.putalpha(g.resize((W,H)))
img=Image.alpha_composite(img,ov); d=ImageDraw.Draw(img)
def tracked(x,y,t,f,c,tr=4,center=False):
    tw=sum(f.getlength(ch)+tr for ch in t)-tr
    if center: x=x-tw/2
    for ch in t: d.text((x,y),ch,font=f,fill=c); x+=f.getlength(ch)+tr
# kicker + headline
tracked(540,110,"FIT AT 40 · BACK DAY",F("Mont800.ttf",32),LIME,center=True)
B=F("Bebas.ttf",170)
for i,(t,c) in enumerate([("BACK DAY.",OFF),("DONE.",LIME)]):
    d.text((540-B.getlength(t)/2,165+i*150),t,font=B,fill=c)
d.rectangle([470,500,610,508],fill=LIME)
# stats panel
pan=Image.new("RGBA",(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pan)
pd.rounded_rectangle([60,1500,1020,1720],28,fill=CARB+(215,),outline=(41,41,41,255),width=2)
img=Image.alpha_composite(img,pan); d=ImageDraw.Draw(img)
BN=F("Bebas.ttf",130); L=F("Mont800.ttf",26); cw=960/3
for i,(v,l,c) in enumerate([("48:51","DURASI",OFF),("283","KKAL",LIME),("88","BPM",OFF)]):
    x=60+cw*i+cw/2
    d.text((x-BN.getlength(v)/2,1525),v,font=BN,fill=c)
    tracked(x,1670,l,L,STEEL,center=True)
    if i: d.line([60+cw*i,1535,60+cw*i,1695],fill=(60,60,60),width=2)
# watch circle
w=Image.open(watch).convert("RGB"); wx,wy,r=500,790,345
D=330
w=w.crop((wx-r,wy-r,wx+r,wy+r)).resize((D,D),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2))
m=Image.new("L",(D,D),0); ImageDraw.Draw(m).ellipse([0,0,D-1,D-1],fill=255)
x0,y0=W-D-50,1150
sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).ellipse([x0-6,y0+6,x0+D+12,y0+D+20],fill=(0,0,0,160))
img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(14)))
img.paste(w,(x0,y0),m); d=ImageDraw.Draw(img)
d.ellipse([x0-5,y0-5,x0+D+5,y0+D+5],outline=LIME,width=7)
tracked(540,1800,"@izzi_zean",F("Mont600.ttf",30),OFF,tr=2,center=True)
img.convert("RGB").save(out,quality=95)
