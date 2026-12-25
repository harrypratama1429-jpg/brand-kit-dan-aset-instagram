import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/-home-user/913a21d0-62d8-5a2a-bab0-04fbaa81dec3/scratchpad/'
M=S+'masc/'; F=S+'fonts/'
f=lambda n,s: ImageFont.truetype(F+n,s)
W,H=1080,1920; C=(18,18,18); LIME=(212,255,0); OFF=(245,245,245); ST=(150,150,150); GR=(41,41,41)
img=Image.new('RGBA',(W,H),C+(255,)); d=ImageDraw.Draw(img)
# lime glow behind main
g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((230,330,850,950),fill=90); g=g.filter(ImageFilter.GaussianBlur(120))
img.alpha_composite(Image.composite(Image.new('RGBA',(W,H),LIME+(255,)),Image.new('RGBA',(W,H),(0,0,0,0)),g))
d=ImageDraw.Draw(img)
d.text((70,90),'BRAND KIT V1.2 · KARAKTER',font=f('Mont800.ttf',30),fill=ST)
d.text((66,130),'MINI ',font=f('Bebas.ttf',150),fill=OFF)
w=d.textlength('MINI ',font=f('Bebas.ttf',150)); d.text((66+w,130),'IZZI',font=f('Bebas.ttf',150),fill=LIME)
m=Image.open(M+'m_tee.png'); s=880/m.height; m=m.resize((int(m.width*s),880),Image.LANCZOS)
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse((330,1170,750,1215),fill=140); sh=sh.filter(ImageFilter.GaussianBlur(14))
img.alpha_composite(Image.composite(Image.new('RGBA',(W,H),(0,0,0,255)),Image.new('RGBA',(W,H),(0,0,0,0)),sh))
img.alpha_composite(m,((W-m.width)//2,300))
cards=[('!','FAKTA / SEMANGAT'),('?','PERTANYAAN'),('ZZ','ISTIRAHAT'),('...','SIBUK')]
t=Image.open(M+'m_tee.png'); ts=200/t.height; t=t.resize((int(t.width*ts),200),Image.LANCZOS)
cw,chh=225,300; x0=(W-4*cw-3*20)//2; y0=1260
for i,(sym,lab) in enumerate(cards):
    cx=x0+i*(cw+20); cy=y0
    d.rounded_rectangle((cx,cy,cx+cw,cy+chh),radius=22,fill=GR)
    img.alpha_composite(t,(cx+(cw-t.width)//2-15,cy+30))
    d.text((cx+cw-50,cy+20),sym,font=f('Bebas.ttf',70),fill=LIME)
    d.text((cx+cw/2,cy+chh-30),lab,font=f('Mont800.ttf',20),fill=OFF,anchor='mm')
d.text((70,1600),'Kaos putih · tato kelihatan · muka asli @izzi_zean.',font=f('Mont600.ttf',30),fill=ST)
d.text((70,1645),'Simbol lime dipake sesuai isi scene.',font=f('Mont600.ttf',30),fill=ST)
d.text((W/2,1893),'@izzi_zean',font=f('Mont600.ttf',22),fill=ST,anchor='mm')
img.convert('RGB').save('/home/user/izzi_zean/FINAL/BrandKit_V1.2_Maskot_MiniIzzi.jpg',quality=92)
