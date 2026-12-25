import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
S=sys.argv[1]+"/"; OUT=sys.argv[2]
W,H=1080,1920; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18); CRIM=(229,57,53)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s)
im=Image.open(S+"bd/p1.png").convert("RGB"); s=max(W/im.width,H/im.height)*1.1
im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
cx=int(470*s); x0=min(max(0,cx-W//2),im.width-W); y0=im.height-H
im=im.crop((x0,y0,x0+W,y0+H)); bg=Image.new('RGB',(W,H),CARB); bg.paste(im,(0,320)); im=bg; im=ImageEnhance.Color(im).enhance(0.75); im=ImageEnhance.Contrast(im).enhance(1.08)
img=im.convert("RGBA")
g=np.zeros((H,W,4),np.uint8); y=np.arange(H).astype(float)
a=np.maximum(np.where(y<320,255,np.clip(1-(y-320)/900,0,1)**1.1*255), np.clip((y-1350)/570,0,1)**1.3*255*0.9)
g[...,3]=a[:,None]; g[...,:3]=18; img.alpha_composite(Image.fromarray(g)); d=ImageDraw.Draw(img)
def tracked(x,y,t,f,c,tr=4):
    for ch in t: d.text((x,y),ch,font=f,fill=c); x+=f.getlength(ch)+tr
    return x
# chip MINI INTERVIEW with REC dot
f=F("Mont800.ttf",30); t="MINI INTERVIEW"; tw=sum(f.getlength(c)+4 for c in t)-4
d.rounded_rectangle([74,250,74+tw+90,306],28,outline=LIME,width=3)
d.ellipse([96,265,122,291],fill=CRIM); tracked(140,261,t,f,LIME)
# headline
d.text((70,340),"BOS LU TIPE",font=B(165),fill=OFF)
d.text((70,500),"MICRO",font=B(230),fill=LIME)
d.text((70,715),"MANAGE?",font=B(230),fill=OFF)
d.rectangle([76,955,216,964],fill=LIME)
d.text((76,990),"79% orang pernah ngalamin.",font=F("Mont800.ttf",44),fill=OFF)
d.text((76,1050),"Lu termasuk?",font=F("Mont800.ttf",44),fill=LIME)
# mic icon right of MICRO
mx,my=820,560
d.rounded_rectangle([mx,my,mx+90,my+150],45,fill=OFF)
for k in range(4): d.line([mx+12,my+30+k*28,mx+78,my+30+k*28],fill=(60,60,60),width=4)
d.arc([mx-25,my+60,mx+115,my+200],0,180,fill=LIME,width=10)
d.line([mx+45,my+200,mx+45,my+250],fill=LIME,width=10); d.line([mx+5,my+250,mx+85,my+250],fill=LIME,width=10)
# mascot
m=Image.open("/home/user/izzi_zean/FINAL/Maskot_PNG/ekspresi/e_kesal.png").convert("RGBA"); h=360
m=m.resize((int(m.width*h/m.height),h),Image.LANCZOS); img.alpha_composite(m,(W-m.width-40,990))
d=ImageDraw.Draw(img)
fs=F("Mont800.ttf",32); tracked(74,1700,"FIT AT 40 · KERJAAN",fs,LIME)
ws=F("Mont600.ttf",30); d.text((1006-ws.getlength("@izzi_zean"),1830),"@izzi_zean",font=ws,fill=OFF)
img.convert("RGB").save(OUT,quality=95)
