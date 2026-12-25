import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]+"/"; OUT=sys.argv[2]
W,H=1080,1920; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18); GRAPH=(41,41,41); CRIM=(229,57,53)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s)
img=Image.new("RGBA",(W,H),CARB+(255,)); d=ImageDraw.Draw(img)
# faint grid (spreadsheet / office feel)
for x in range(0,W,90): d.line([x,0,x,H],fill=(28,28,28),width=2)
for y in range(0,H,90): d.line([0,y,W,y],fill=(28,28,28),width=2)
# glows
gl=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(gl)
gd.ellipse([500,1050,1300,1850],fill=LIME+(40,)); gd.ellipse([-300,200,500,1000],fill=CRIM+(22,))
img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(160))); d=ImageDraw.Draw(img)
def tracked(x,y,t,f,c,tr=4):
    for ch in t: d.text((x,y),ch,font=f,fill=c); x+=f.getlength(ch)+tr
    return x
f=F("Mont800.ttf",30); t="MINI INTERVIEW"; tw=sum(f.getlength(c)+4 for c in t)-4
d.rounded_rectangle([74,250,74+tw+90,306],28,outline=LIME,width=3)
d.ellipse([96,265,122,291],fill=CRIM); tracked(140,261,t,f,LIME)
d.text((70,340),"BOS LU TIPE",font=B(165),fill=OFF)
d.text((70,500),"MICRO",font=B(230),fill=LIME)
d.text((70,715),"MANAGE?",font=B(230),fill=OFF)
d.rectangle([76,955,216,964],fill=LIME)
d.text((76,990),"79% orang pernah ngalamin. ",font=F("Mont800.ttf",42),fill=OFF)
d.text((76,1046),"Lu termasuk?",font=F("Mont800.ttf",42),fill=LIME)
# mic icon
mx,my=820,560
d.rounded_rectangle([mx,my,mx+90,my+150],45,fill=OFF)
for k in range(4): d.line([mx+12,my+30+k*28,mx+78,my+30+k*28],fill=(60,60,60),width=4)
d.arc([mx-25,my+60,mx+115,my+200],0,180,fill=LIME,width=10)
d.line([mx+45,my+200,mx+45,my+250],fill=LIME,width=10); d.line([mx+5,my+250,mx+85,my+250],fill=LIME,width=10)
# notification stack
msgs=[("09:01","Udah sampai mana?"),("09:03","Kok belum dibales?"),("09:04","Update tiap 15 menit ya."),("09:06","Font-nya ganti aja deh."),("09:07","Cc saya di semua email.")]
y=1150; MN=F("Mont800.ttf",30); MS=F("Mont600.ttf",32); MT=F("Mont600.ttf",24)
for i,(tm,m) in enumerate(msgs):
    x=74+(i%2)*36; w=590; h=96
    card=Image.new("RGBA",(W,H),(0,0,0,0)); cd=ImageDraw.Draw(card)
    cd.rounded_rectangle([x+6,y+10,x+w+6,y+h+10],24,fill=(0,0,0,140))
    card=card.filter(ImageFilter.GaussianBlur(8)); cd=ImageDraw.Draw(card)
    cd.rounded_rectangle([x,y,x+w,y+h],24,fill=(30,30,30,245),outline=(60,60,60,255),width=2)
    cd.ellipse([x+18,y+18,x+78,y+78],fill=CRIM); cd.text((x+48,y+48),"B",font=B(44),fill=OFF,anchor="mm")
    cd.text((x+96,y+12),"Bos",font=MN,fill=OFF); cd.text((x+w-20,y+18),tm,font=MT,fill=STEEL,anchor="ra")
    cd.text((x+96,y+50),m,font=MS,fill=(210,210,210))
    img.alpha_composite(card); y+=110
d=ImageDraw.Draw(img)
# unread badge
bx,by=74+590-30,1120
d.rounded_rectangle([bx-60,by,bx+100,by+52],26,fill=CRIM); d.text((bx+20,by+26),"12 BARU",font=F("Mont800.ttf",26),fill=OFF,anchor="mm")
# mascot
m=Image.open("/home/user/izzi_zean/FINAL/Maskot_PNG/ekspresi/e_pusing.png").convert("RGBA"); h=400
m=m.resize((int(m.width*h/m.height),h),Image.LANCZOS); img.alpha_composite(m,(W-m.width-30,1330))
d=ImageDraw.Draw(img)
tracked(74,1760,"FIT AT 40 · KERJAAN",F("Mont800.ttf",32),LIME)
ws=F("Mont600.ttf",30); d.text((1006-ws.getlength("@izzi_zean"),1830),"@izzi_zean",font=ws,fill=OFF)
img.convert("RGB").save(OUT,quality=95)
