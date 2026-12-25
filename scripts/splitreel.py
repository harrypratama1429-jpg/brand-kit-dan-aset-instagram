import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
VD=os.environ.get("VD","wk")
S=sys.argv[1]+"/"; OUT=sys.argv[2]; PV=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
MK="/home/user/izzi_zean/FINAL/Maskot_PNG/ekspresi/"
W,H,FPS=1080,1920,30; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s); M8=lambda s:F("Mont800.ttf",s); M6=lambda s:F("Mont600.ttf",s)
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
D=290; _WS=[wcrop(S+"wk/w0.png",530,840,290,D),wcrop(S+"bd/watch.png",500,790,345,D),wcrop(S+"ld/w2.png",595,858,255,D)]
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

VD=os.environ.get("VD","sp")
TL=[(0,78,VD+"/hook.mp4","hook")]
names=["leg1","leg2","back1","back2","chest1","chest2","sh1","sh2","arm1","arm2"]
SECS=[("LEG DAY","Kaki & glutes"),("BACK DAY","Punggung"),("CHEST DAY","Dada"),("SHOULDER DAY","Bahu"),("ARM DAY","Bicep & tricep")]
for j,n in enumerate(names): TL.append((78+75*j,75,VD+f"/{n}.mp4",("sec",j//2)))
TL+=[(828,96,"wk/cta.mp4","cta"),(924,75,None,"end")]
N=999
if not PV:
    o=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for f in range(N):
    st,n,src,k=[s for s in TL if s[0]<=f<s[0]+s[1]][0]; i=f-st
    img=frame(src,i,n) if src else None
    if PV and f not in PV: continue
    t=f/FPS
    if k=="hook":
        img=Image.alpha_composite(img,GV); lt=t
        txt(img,74,1230,[("FIT AT 40 · SPLIT LATIHAN",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,1280,[("SEMUA OTOT",OFF)],B(190),lt-0.1)
        txt(img,70,1450,[("KEBAGIAN.",LIME)],B(190),lt-0.3)
        txt(img,74,1660,[("Leg. Back. Chest. Shoulder. Arms.",OFF)],M8(40),lt-0.8)
    elif isinstance(k,tuple):
        j=k[1]; s0=78+150*j; lt=(f-s0)/FPS; name,sub=SECS[j]
        img=Image.alpha_composite(img,GV)
        txt(img,74,1400,[(f"0{j+1} / 05",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,1445,[(name,OFF)],B(180),lt-0.1)
        txt(img,74,1630,[(sub,STEEL)],M8(38),lt-0.3,dy=0)
        d=ImageDraw.Draw(img)
        for q in range(5):
            x=74+q*44; d.rounded_rectangle([x,1715,x+32,1723],4,fill=LIME if q<=j else (90,90,90))
    elif k=="cta":
        lt=(f-828)/FPS; img=Image.alpha_composite(img,GV)
        txt(img,74,1260,[("KOMEN DI BAWAH",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,1310,[("LU PALING SUKA",OFF)],B(128),lt-0.1)
        txt(img,70,1430,[("LATIHAN ",OFF),("YANG MANA?",LIME)],B(128),lt-0.3)
        mascot(img,"tanya",lt-0.4,800,960,260)
    else:
        lt=(f-924)/FPS; img=Image.new("RGBA",(W,H),CARB+(255,))
        txt(img,74,700,[("IZZI ZEAN",OFF)],B(200),lt-0.05)
        txt(img,74,900,[("FIT AT 40 · ",LIME),("STRONGER EVERY DAY",OFF)],M8(36),lt-0.3,dy=0)
        p=eo((lt-0.5)/0.4)
        if p>0: ImageDraw.Draw(img).rectangle([76,970,76+int(140*p),980],fill=LIME)
        txt(img,74,1010,[("Follow @izzi_zean",STEEL)],M6(34),lt-0.6,dy=0)
    if k!="end": txt(img,1006-M6(30).getlength("@izzi_zean"),1830,[("@izzi_zean",OFF)],M6(30),9,dy=0,a=0.8)
    for s in TL[1:]:
        big = not isinstance(s[3],tuple) or (s[0]-78)%150==0
        if 0<=f-s[0]<4:
            img.alpha_composite(Image.new("RGBA",img.size,LIME+(int((110 if big else 60)*(1-(f-s[0])/4)),)))
    if f>=N-12: img.alpha_composite(Image.new("RGBA",img.size,(0,0,0,int(255*(f-(N-12))/12))))
    if PV: img.convert("RGB").resize((360,640)).save(S+f"sp/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
