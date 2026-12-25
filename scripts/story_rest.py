import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
S=sys.argv[1]+"/"; src=sys.argv[2]; out=sys.argv[3]
W,H=1080,1920; LIME=(212,255,0); OFF=(245,245,245)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s)
im=Image.open(src).convert("RGB")
s=H/im.height; im=im.resize((round(im.width*s),H),Image.LANCZOS)
x0=min(im.width-W,max(0,int(im.width-W)))  # right-aligned crop keeps him in frame
im=im.crop((x0,0,x0+W,H)).filter(ImageFilter.UnsharpMask(2,60,2))
im=ImageEnhance.Contrast(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(0.92)
a=np.asarray(im).astype(float)
y=np.linspace(0,1,H)[:,None,None]
top=np.clip(1-y/0.42,0,1)**1.4*0.88; bot=np.clip((y-0.86)/0.14,0,1)*0.75
xx=np.linspace(-1,1,W)[None,:,None]; vig=0.25*np.clip(xx**2+((y-0.6)*1.6)**2-0.4,0,1)
a=a*(1-np.maximum(top,np.maximum(bot,vig)))+np.array([18,18,18])*np.maximum(top,np.maximum(bot,vig))
img=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert("RGBA"); d=ImageDraw.Draw(img)
def tr(x,y,t,f,c,sp=0):
    for ch in t: d.text((x,y),ch,font=f,fill=c); x+=f.getlength(ch)+sp
tr(74,200,"FIT AT 40 · DAILY GRIND",F("Mont800.ttf",34),LIME,4)
B=F("Bebas.ttf",190)
m=F("Mont800.ttf",54)
d.text((74,275),"HARI INI:",font=m,fill=OFF)
d.text((70,345),"FULL ",font=B,fill=OFF); d.text((70+B.getlength("FULL "),345),"BODY",font=B,fill=LIME)
d.text((70,515),"WORKOUT.",font=B,fill=OFF)
d.rectangle([76,725,76+140,735],fill=LIME)
d.text((1006-ImageFont.truetype(S+"fonts/Mont600.ttf",30).getlength("@izzi_zean"),1830),"@izzi_zean",font=F("Mont600.ttf",30),fill=OFF+(200,))
img.convert("RGB").save(out,quality=95)
