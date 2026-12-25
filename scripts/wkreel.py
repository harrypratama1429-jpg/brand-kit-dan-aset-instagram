import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
VD=os.environ.get("VD","wk")
S=sys.argv[1]+"/"; OUT=sys.argv[2]; PV=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
MK="/home/user/izzi_zean/FINAL/Maskot_PNG/ekspresi/"
W,H,FPS=1080,1920,30; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s); M8=lambda s:F("Mont800.ttf",s); M6=lambda s:F("Mont600.ttf",s)
# timeline: (start_frame, nframes, source, kind)
TL=[(0,90,VD+"/b1.mp4","hook")]
for i in range(6): TL.append((90+45*i,45,VD+f"/s{i+1}.mp4","fb"))
TL+= [(360,150,VD+"/b2.mp4","back"),(510,90,"wk/lp2g.png","leg"),(600,90,"wk/lp1g.png","leg"),(690,150,None,"total"),(840,96,VD+"/cta.mp4","cta"),(936,75,None,"end")]
N=1011
SEC={"fb":(90,"01","FULL BODY",None,None),"back":(360,"02","BACK DAY","48:51","283"),"leg":(510,"03","LEG DAY","38:36","432")}
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def txt(img,x,y,parts,f,t,sp=0,dy=36,a=1.0,center=False):
    p=eo(t/0.35)
    if p<=0: return
    if center:
        tw=sum((sum(f.getlength(ch)+sp for ch in s)-sp) if sp else f.getlength(s) for s,c in parts); x=x-tw/2
    lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay); yy=y+dy*(1-p)
    for s,c in parts:
        if not sp: d.text((x+3,yy+4),s,font=f,fill=(0,0,0,int(130*p*a)))
        for ch in (s if sp else [s]):
            d.text((x,yy),ch,font=f,fill=c+(int(255*p*a),)); x+=f.getlength(ch)+sp
    img.alpha_composite(lay)
def gradimg(top=0,bot=0,kt=0.8,kb=0.85):
    g=np.zeros((H,W,4),np.uint8); y=np.arange(H).astype(float); a=np.zeros(H)
    if top: a=np.maximum(a,np.clip(1-y/top,0,1)**1.3*255*kt)
    if bot: a=np.maximum(a,np.clip((y-(H-bot))/bot,0,1)**1.3*255*kb)
    g[...,3]=a[:,None]; g[...,:3]=18; return Image.fromarray(g)
GV=gradimg(560,620,0.8,0.9)
def wcrop(path,cx,cy,r,D):
    w=Image.open(path).convert("RGB").crop((cx-r,cy-r,cx+r,cy+r)).resize((D,D),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2))
    m=Image.new("L",(D,D),0); ImageDraw.Draw(m).ellipse([0,0,D-1,D-1],fill=255); return w,m
D=290; WS=[wcrop(S+"wk/w0.png",530,840,290,D),wcrop(S+"bd/watch.png",500,790,345,D),wcrop(S+"ld/w2.png",595,858,255,D)]
MAS={k:Image.open(MK+f"e_{k}.png").convert("RGBA") for k in ["tanya"]}
def mascot(img,k,lt,x,y,h=300):
    m=MAS[k]; s=h/m.height; p=eo(lt/0.3)
    if p<=0: return
    sc=0.6+0.4*p; mm=m.resize((max(1,int(m.width*s*sc)),max(1,int(m.height*s*sc))),Image.LANCZOS)
    bob=int(6*np.sin(lt*4)); img.alpha_composite(mm,(int(x+(m.width*s-mm.width)/2),int(y+(h-mm.height)+bob)))
cache={}; readers={}
def frame(src,i,n):
    if src.endswith(".png"):
        if src not in cache: cache[src]=Image.open(S+src).convert("RGB")
        im=cache[src]; z=1.0+0.07*i/n; w,h=int(W/z),int(H/z); x=(W-w)//2; y=int((H-h)*0.4)
        return im.crop((x,y,x+w,y+h)).resize((W,H),Image.BILINEAR).convert("RGBA")
    if src not in readers:
        readers[src]=[subprocess.Popen(["ffmpeg","-v","error","-i",S+src,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE),None]
    r=readers[src]; b=r[0].stdout.read(W*H*3)
    if len(b)==W*H*3: r[1]=Image.frombuffer("RGB",(W,H),b).convert("RGBA")
    return r[1].copy()
if not PV:
    o=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for f in range(N):
    seg=[s for s in TL if s[0]<=f<s[0]+s[1]][0]; st,n,src,k=seg; i=f-st
    img=frame(src,i,n) if src else None
    if PV and f not in PV: continue
    t=f/FPS
    if k=="hook":
        img=Image.alpha_composite(img,GV); lt=t
        txt(img,74,1230,[("FIT AT 40 · WEEKLY RECAP",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,1280,[("REKAP",OFF)],B(200),lt-0.1)
        txt(img,70,1460,[("SEMINGGU.",LIME)],B(200),lt-0.3)
        txt(img,74,1680,[("Ini latihan gw minggu ini.",OFF)],M8(44),lt-0.9)
    elif k in SEC:
        s0,num,name,dur,kc=SEC[k]; lt=(f-s0)/FPS
        img=Image.alpha_composite(img,GV)
        if k=="back":
            txt(img,74,1380,[(f"LATIHAN {num}",LIME)],M8(32),lt-0.05,sp=4,dy=0)
            txt(img,70,1425,[(name,OFF)],B(170),lt-0.1)
        elif k=="fb":
            txt(img,74,1470,[(f"LATIHAN {num}",LIME)],M8(32),lt-0.05,sp=4,dy=0)
            txt(img,70,1515,[(name,OFF)],B(170),lt-0.1)
        else:
            txt(img,74,150,[(f"LATIHAN {num}",LIME)],M8(32),lt-0.05,sp=4,dy=0)
            txt(img,70,200,[(name,OFF)],B(170),lt-0.1)
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); p=eo((lt-0.4)/0.35)
        if p>0 and dur:
            od.rounded_rectangle([74,1620,74+560,1720],24,fill=CARB+(int(215*p),),outline=(60,60,60,int(255*p)),width=2); img.alpha_composite(ov)
            txt(img,104,1635,[(dur,OFF)],B(80),lt-0.45,dy=0)
            ImageDraw.Draw(img).line([300,1640,300,1700],fill=(70,70,70),width=2)
            txt(img,330,1635,[(kc,LIME)],B(80),lt-0.55,dy=0); txt(img,330+B(80).getlength(kc)+14,1662,[("KKAL",STEEL)],M8(28),lt-0.6,sp=3,dy=0)
        if k=="fb":
            d=ImageDraw.Draw(img); idx=(f-90)//45
            for j in range(6):
                x=74+j*44; d.rounded_rectangle([x,1720,x+32,1728],4,fill=LIME if j<=idx else (90,90,90))
    elif k=="total":
        lt=(f-690)/FPS; img=Image.new("RGBA",(W,H),CARB+(255,))
        txt(img,74,150,[("FIT AT 40 · MINGGU INI",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,200,[("3 LATIHAN.",OFF)],B(170),lt-0.1)
        rows=[("FULL BODY","6 gerakan",None,None),("BACK DAY","48:51","283",1),("LEG DAY","38:36","432",2)]
        for j,(lab,a,kc,wi) in enumerate(rows):
            y0=470+j*420; tt=lt-0.4-j*0.35; p=eo(tt/0.4)
            if p<=0: continue
            ov=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ov).rounded_rectangle([60,y0,1020,y0+370],30,fill=(41,41,41,int(255*p))); img.alpha_composite(ov)
            if wi is not None:
                w,m=WS[wi]; ws=w.resize((300,300)); ms=m.resize((300,300))
                img.paste(ws,(90,y0+35),ms.point(lambda v:int(v*p))); ImageDraw.Draw(img).ellipse([86,y0+31,394,y0+339],outline=LIME+(int(255*p),),width=5)
                x=440
            else:
                ImageDraw.Draw(img).rounded_rectangle([90,y0+35,390,y0+335],150,outline=LIME+(int(255*p),),width=5)
                txt(img,240,y0+120,[("01",LIME)],B(130),tt,dy=0,center=True); x=440
            txt(img,x,y0+50,[(lab,STEEL)],M8(30),tt,sp=4,dy=0)
            txt(img,x,y0+100,[(a,OFF)],B(120 if kc else 100),tt-0.05,dy=10)
            if kc:
                txt(img,x,y0+225,[(kc,LIME)],B(100),tt-0.1,dy=10)
                txt(img,x+B(100).getlength(kc)+14,y0+268,[("KKAL",STEEL)],M8(28),tt-0.15,sp=3,dy=0)
    elif k=="cta":
        lt=(f-840)/FPS; img=Image.alpha_composite(img,GV)
        txt(img,74,1260,[("KOMEN DI BAWAH",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,1310,[("MINGGU INI LU",OFF)],B(128),lt-0.1)
        txt(img,70,1430,[("LATIHAN ",OFF),("BERAPA KALI?",LIME)],B(128),lt-0.3)
        mascot(img,"tanya",lt-0.4,800,960,260)
    else:
        lt=(f-936)/FPS; img=Image.new("RGBA",(W,H),CARB+(255,))
        txt(img,74,700,[("IZZI ZEAN",OFF)],B(200),lt-0.05)
        txt(img,74,900,[("FIT AT 40 · ",LIME),("STRONGER EVERY DAY",OFF)],M8(36),lt-0.3,dy=0)
        p=eo((lt-0.5)/0.4)
        if p>0: ImageDraw.Draw(img).rectangle([76,970,76+int(140*p),980],fill=LIME)
        txt(img,74,1010,[("Follow @izzi_zean",STEEL)],M6(34),lt-0.6,dy=0)
    if k!="end": txt(img,1006-M6(30).getlength("@izzi_zean"),1830,[("@izzi_zean",OFF)],M6(30),9,dy=0,a=0.8)
    for s in TL[1:]:
        if 0<=f-s[0]<4 and s[3]!="fb" or (s[3]=="fb" and 0<=f-s[0]<3):
            img.alpha_composite(Image.new("RGBA",img.size,LIME+(int((110 if s[3]!="fb" else 70)*(1-(f-s[0])/4)),)))
    if f>=N-12: img.alpha_composite(Image.new("RGBA",img.size,(0,0,0,int(255*(f-(N-12))/12))))
    if PV: img.convert("RGB").resize((360,640)).save(S+f"wk/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
