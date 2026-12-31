import sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np
S="/tmp/claude-0/s/692029293177/scratchpad/"; U=glob.glob("/root/.claude/uploads/*/")[0]
R="/home/user/brand-kit-dan-aset-instagram/FINAL/"
W,H=1080,1350; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18); GRAPH=(41,41,41)
B=lambda s: ImageFont.truetype(S+"fonts/Bebas.ttf",s)
def MV(s,w):
    f=ImageFont.truetype(S+"fonts/MontVar.ttf",s); f.set_variation_by_name(w); return f
M8=lambda s: MV(s,"ExtraBold"); M6=lambda s: MV(s,"SemiBold")
HERO=sys.argv[1]; BOX=tuple(int(v) for v in sys.argv[2].split(","))
img=Image.new("RGBA",(W,H),CARB+(255,))
hp=ImageOps.exif_transpose(Image.open(U+HERO)).convert("RGB").crop(BOX).resize((620,620),Image.LANCZOS)
hx=W-620; xs=np.arange(620)[None,:]; ys=np.arange(620)[:,None]
a=np.clip(xs/260,0,1)**1.3*np.clip((620-ys)/220,0,1)**1.2
img.paste(hp,(hx,0),Image.fromarray((a*255).astype(np.uint8)))
d=ImageDraw.Draw(img)
def sp(x,y,s,f,c,t=4):
    for ch in s: d.text((x,y),ch,font=f,fill=c); x+=f.getlength(ch)+t
def shd(x,y,s,f,c): d.text((x+3,y+4),s,font=f,fill=(0,0,0,150)); d.text((x,y),s,font=f,fill=c)
sp(70,80,"FIT AT 40 · REKAP 3 HARI",M8(30),LIME)
shd(66,125,"PUSH.",B(150),OFF); shd(66,262,"PULL.",B(150),OFF); shd(66,399,"LEG.",B(150),LIME)
def watch(path,cx,cy,r,D,base):
    wt=ImageOps.exif_transpose(Image.open(U+path)).convert("RGB"); k=wt.size[0]/base
    c=wt.crop((int((cx-r)*k),int((cy-r)*k),int((cx+r)*k),int((cy+r)*k))).resize((D,D),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2))
    m=Image.new("L",(D,D),0); ImageDraw.Draw(m).ellipse([0,0,D-1,D-1],fill=255); return c,m
rows=[("01","PUSH DAY","Chest · Shoulder · Tricep",None,"9","GERAKAN",None),
      ("02","PULL DAY","Punggung & bicep","58:57","314","KKAL",("4d7527b8-image.png",490,892,300,1086)),
      ("03","LEG DAY","Kaki & glutes","36:00","329","KKAL",("e8ba4d3f-image.jpg",735,1335,360,1500))]
y0=620; ch=150; gap=18
for i,(n,t,sub,dur,v,u,w) in enumerate(rows):
    yy=y0+i*(ch+gap)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([66,yy,W-66,yy+ch],24,fill=GRAPH+(240,)); od.rectangle([66,yy+24,76,yy+ch-24],fill=LIME+(255,))
    img.alpha_composite(ov); d=ImageDraw.Draw(img)
    d.text((104,yy+22),n,font=B(100),fill=LIME)
    d.text((214,yy+28),t,font=B(72),fill=OFF); d.text((216,yy+98),sub,font=M8(24),fill=STEEL)
    rx=W-66-30
    if w:
        D=110; c,m=watch(*w[:4],D,w[4]); wx=rx-D; wy=yy+(ch-D)//2
        ImageDraw.Draw(img).ellipse([wx-5,wy-5,wx+D+5,wy+D+5],fill=LIME); img.paste(c,(wx,wy),m); d=ImageDraw.Draw(img); rx=wx-26
        d.text((rx-B(64).getlength(dur),yy+20),dur,font=B(64),fill=OFF)
        s2=f"{v} {u}"; d.text((rx-M8(28).getlength(s2),yy+94),s2,font=M8(28),fill=LIME)
    else:
        d.text((rx-B(96).getlength(v)-M8(26).getlength(u)-14,yy+24),v,font=B(96),fill=LIME)
        d.text((rx-M8(26).getlength(u),yy+66),u,font=M8(26),fill=OFF)
yb=y0+3*(ch+gap)+20
d.text((70,yb),"BESOK:",font=B(70),fill=STEEL); d.text((70+B(70).getlength("BESOK: "),yb),"REST DAY.",font=B(70),fill=LIME)
d.text((72,yb+82),"Istirahat juga bagian dari latihan.",font=M6(30),fill=OFF)
d.text((72,H-62),"@izzi_zean",font=M6(26),fill=OFF+(200,))
mas=Image.open(R+"Maskot_PNG/ekspresi/e_santai.png").convert("RGBA"); s=205/mas.height; mas=mas.resize((int(mas.width*s),205),Image.LANCZOS)
img.alpha_composite(mas,(W-66-mas.width,H-mas.height-18))
img.convert("RGB").save(S+"up/rekap3.jpg",quality=95); print("ok")
