import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S=sys.argv[1]+"/"; OUT=sys.argv[2]; PV=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
U="/root/.claude/uploads/913a21d0-62d8-5a2a-bab0-04fbaa81dec3/"
W,H,FPS=1080,1920,30; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); C=np.array([18,18,18.])
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s)
def prep(p,fx,top=0.4,bot=0.25):
    im=Image.open(U+p).convert("RGB"); s=H*1.1/im.height
    im=im.resize((round(im.width*s),round(H*1.1)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
    im=ImageEnhance.Contrast(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(0.92)
    cw=int(W*1.1); x0=int(min(im.width-cw,max(0,fx*im.width-cw/2)))
    im=im.crop((x0,0,x0+cw,im.height)); a=np.asarray(im).astype(float)
    y=np.linspace(0,1,a.shape[0])[:,None,None]
    k=np.maximum(np.clip(1-y/top,0,1)**1.4*0.85 if top else 0*y, np.clip((y-(1-bot))/bot,0,1)*0.85 if bot else 0*y)
    return Image.fromarray((a*(1-k)+C*k).astype(np.uint8))
P=[prep("3f3b379c-image.png",0.42,0.42,0.2),prep("48faf7b3-image.png",0.45,0.42,0.2),
   prep("e8180651-image.png",0.55,0.0,0.42),prep("1e01d534-image.png",1.0,0.45,0.15)]
# watch circle
w=Image.open(U+"53cee902-image.png").convert("RGB"); cx,cy,r=530,840,262
WC=w.crop((cx-r,cy-r,cx+r,cy+r)).resize((340,340),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2))
WM=Image.new("L",(340,340),0); ImageDraw.Draw(WM).ellipse([0,0,339,339],fill=255)
SEG=[(0,3.2,0),(3.2,6.6,1),(6.6,10.0,2),(10.0,15.0,3),(15.0,18.0,None)]
DUR=18.0; N=int(DUR*FPS)
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def txt(img,x,y,parts,f,t0,t,sp=0,dy=40):
    p=eo((t-t0)/0.35)
    if p<=0: return
    lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay); yy=y+dy*(1-p)
    for s,c in parts:
        for ch in s if sp else [s]:
            d.text((x,yy),ch,font=f,fill=c+(int(255*p),)); x+=f.getlength(ch)+sp
    img.alpha_composite(lay)
def kicker(img,t,t0): txt(img,74,200,[("FIT AT 40 · DAILY GRIND",LIME)],F("Mont800.ttf",34),t0,t,sp=4,dy=0)
def bar(img,t,t0,y):
    p=eo((t-t0)/0.4)
    if p>0: ImageDraw.Draw(img).rectangle([76,y,76+int(140*p),y+10],fill=LIME)
if not PV:
    o=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for f in (PV or range(N)):
    t=f/FPS
    si=[i for i,(a,b,_) in enumerate(SEG) if a<=t<b][0]; a,b,pi=SEG[si]; lt=t-a
    if pi is not None:
        im=P[pi]; z=1.1-0.06*(lt/(b-a)) if pi!=3 else 1.04+0.06*(lt/(b-a))
        cw,ch=W*1.1/z,H*1.1/z; ox=(W*1.1-cw)/2; oy=(H*1.1-ch)/2
        img=im.resize((W,H),Image.BILINEAR,box=(ox,oy,ox+cw,oy+ch)).convert("RGBA")
    else:
        img=Image.new("RGBA",(W,H),(18,18,18,255))
    d=ImageDraw.Draw(img)
    if si==0:
        kicker(img,t,0.1); txt(img,74,275,[("HARI INI:",OFF)],F("Mont800.ttf",54),0.25,t)
        txt(img,70,345,[("FULL ",OFF),("BODY",LIME)],B(200),0.4,t); txt(img,70,525,[("WORKOUT.",OFF)],B(200),0.6,t); bar(img,t,0.9,745)
    elif si==1:
        kicker(img,t,a); txt(img,70,265,[("SATU SESI.",OFF)],B(150),a+0.15,t); txt(img,70,395,[("SEMUA ",OFF),("OTOT.",LIME)],B(150),a+0.45,t); bar(img,t,a+0.8,560)
    elif si==2:
        txt(img,70,1360,[("TARIK NAPAS.",OFF)],B(180),a+0.2,t); txt(img,70,1520,[("LANJUT ",OFF),("LAGI.",LIME)],B(180),a+0.6,t); bar(img,t,a+1.0,1720)
    elif si==3:
        kicker(img,t,a); txt(img,70,270,[("SELESAI.",OFF)],B(200),a+0.15,t)
        p=eo((t-a-0.7)/0.4)
        if p>0:
            ov=Image.new("RGBA",img.size,(0,0,0,0)); od=ImageDraw.Draw(ov); yy=int(560+40*(1-p))
            od.rounded_rectangle([60,yy,1020,yy+220],28,fill=(18,18,18,int(200*p)),outline=(41,41,41,int(255*p)),width=2)
            img.alpha_composite(ov)
        cw_=960/3; L=F("Mont800.ttf",26)
        for i,(v,l,c) in enumerate([("52:58","DURASI",OFF),("303","KKAL",LIME),("100","BPM",OFF)]):
            q=eo((t-a-0.9-0.25*i)/0.35)
            if q<=0: continue
            cx_=60+cw_*i+cw_/2; lay=Image.new("RGBA",img.size,(0,0,0,0)); ld=ImageDraw.Draw(lay); yy=585+30*(1-q)
            ld.text((cx_-B(130).getlength(v)/2,yy),v,font=B(130),fill=c+(int(255*q),))
            ld.text((cx_-L.getlength(l)/2-4,yy+145),l,font=L,fill=STEEL+(int(255*q),))
            if i: ld.line([60+cw_*i,600,60+cw_*i,760],fill=(60,60,60,int(255*q)),width=2)
            img.alpha_composite(lay)
        q=eo((t-a-1.8)/0.4)
        if q>0:
            x0,y0=45,int(1440+60*(1-q)); sh=Image.new("RGBA",img.size,(0,0,0,0))
            ImageDraw.Draw(sh).ellipse([x0-6,y0+4,x0+352,y0+362],fill=(0,0,0,int(150*q)))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
            m=WM.point(lambda v:int(v*q)); img.paste(WC,(x0,y0),m); ImageDraw.Draw(img).ellipse([x0-5,y0-5,x0+345,y0+345],outline=LIME+(int(255*q),),width=7)
    else:
        txt(img,74,620,[("LU HARI INI",OFF)],B(150),a+0.1,t); txt(img,74,760,[("LATIHAN ",OFF),("APA?",LIME)],B(150),a+0.35,t)
        txt(img,74,940,[("Tulis di komen 👇".replace(" 👇",""),STEEL)],F("Mont600.ttf",40),a+0.6,t)
        bar(img,t,a+0.8,1030)
        txt(img,74,1500,[("IZZI ZEAN",OFF)],B(110),a+1.0,t); txt(img,74,1615,[("FIT AT 40 · STRONGER EVERY DAY",LIME)],F("Mont800.ttf",30),a+1.2,t,sp=3,dy=0)
    if si<4: txt(img,1006-F("Mont600.ttf",30).getlength("@izzi_zean"),1830,[("@izzi_zean",OFF)],F("Mont600.ttf",30),0,t,dy=0)
    # lime flash at cuts
    for c in (3.2,6.6,10.0,15.0):
        if 0<=t-c<0.12: img.alpha_composite(Image.new("RGBA",img.size,LIME+(int(110*(1-(t-c)/0.12)),)))
    if f>=N-12: img.alpha_composite(Image.new("RGBA",img.size,(0,0,0,int(255*(f-(N-12))/12))))
    if PV: img.convert("RGB").resize((360,640)).save(S+f"fb/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
