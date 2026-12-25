import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]+"/"; OUT=sys.argv[2]; PV=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
MK="/home/user/izzi_zean/FINAL/Maskot_PNG/ekspresi/"
W,H,FPS=1080,1920,30; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18)
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s)
# scenes: (start,end,kind)
SC=[(0,3.0,"hook"),(3.0,8.0,"back"),(8.0,15.0,"fact"),(15.0,23.0,"ben"),(23.0,27.5,"stats"),(27.5,30.5,"cta"),(30.5,33.0,"end")]
N=int(33.0*FPS); VS,VE=int(3.0*FPS),int(23.0*FPS)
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
def fill(path,cx,cy=None,extra=1.0):
    im=Image.open(path).convert("RGB"); s=max(W/im.width,H/im.height)*extra
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    cx=int(cx*s); x0=min(max(0,cx-W//2),im.width-W)
    cy=im.height//2 if cy is None else int(cy*s); y0=min(max(0,cy-H//2),im.height-H)
    return im.crop((x0,y0,x0+W,y0+H))
P1=fill(S+"bd/p1.png",485,None,1.12); P3=fill(S+"bd/p3.png",560)
def kb(im,lt,dur,z0=1.0,z1=1.08,fy=0.5):
    z=z0+(z1-z0)*min(1,lt/dur); w,h=int(W/z),int(H/z); x=(W-w)//2; y=int((H-h)*fy)
    return im.crop((x,y,x+w,y+h)).resize((W,H),Image.BILINEAR).convert("RGBA")
G_HOOK=gradimg(700,650,0.85,0.9); G_VID=gradimg(380,900,0.7,0.95); G_ST=gradimg(650,700,0.85,0.95); G_CTA=gradimg(300,1000,0.6,0.97)
MAS={k:Image.open(MK+f"e_{k}.png").convert("RGBA") for k in ["n1","n2","n3","tanya","jempol"]}
def mascot(img,k,lt,x,y,h=300):
    m=MAS[k]; s=h/m.height; p=eo(lt/0.3)
    if p<=0: return
    sc=0.6+0.4*p; mm=m.resize((max(1,int(m.width*s*sc)),max(1,int(m.height*s*sc))),Image.LANCZOS)
    bob=int(6*np.sin(lt*4)); img.alpha_composite(mm,(int(x+(m.width*s-mm.width)/2),int(y+(h-mm.height)+bob)))
# watch circle
wimg=Image.open(S+"bd/watch.png").convert("RGB"); D=330; wx,wy,r=500,790,345
WC=wimg.crop((wx-r,wy-r,wx+r,wy+r)).resize((D,D),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2))
WM=Image.new("L",(D,D),0); ImageDraw.Draw(WM).ellipse([0,0,D-1,D-1],fill=255)
raw2=subprocess.Popen(["ffmpeg","-v","error","-i",S+"bd/cta.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE); CS,CE=int(27.5*FPS),int(30.5*FPS); last2=None
raw=subprocess.Popen(["ffmpeg","-v","error","-i",S+"bd/vid.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
if not PV:
    o=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
M8=lambda s:F("Mont800.ttf",s); M6=lambda s:F("Mont600.ttf",s)
for f in range(N):
    vf=None
    if VS<=f<VE: vf=Image.frombuffer("RGB",(W,H),raw.stdout.read(W*H*3)).convert("RGBA")
    if CS<=f<CE:
        b=raw2.stdout.read(W*H*3)
        if len(b)==W*H*3: last2=Image.frombuffer("RGB",(W,H),b).convert("RGBA")
        vf=last2
    if PV and f not in PV: continue
    t=f/FPS; si=max(i for i,(a,b,k) in enumerate(SC) if t>=a-1e-6); a0,a1,k=SC[si]; lt=t-a0
    if k=="hook":
        img=Image.alpha_composite(kb(P1,lt,3.0,1.0,1.07,0.45),G_HOOK)
        txt(img,74,150,[("FIT AT 40 · BACK DAY",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,205,[("GENGGAMAN LU",OFF)],B(170),lt-0.1)
        txt(img,70,360,[("KUAT ",LIME),("GAK?",OFF)],B(170),lt-0.3)
        txt(img,74,1600,[("Ternyata ini bisa jadi",OFF)],M8(46),lt-0.7)
        txt(img,74,1662,[("alarm kesehatan.",LIME)],M8(46),lt-0.9)
    elif k in("back","fact","ben"):
        img=Image.alpha_composite(vf,G_VID)
        txt(img,74,130,[("FIT AT 40 · BACK DAY",LIME)],M8(32),9,sp=4,dy=0)
        if k=="back":
            txt(img,70,1250,[("BACK ",OFF),("DAY.",LIME)],B(190),lt-0.05)
            txt(img,74,1450,[("Punggung yang kerja.",OFF)],M8(46),lt-0.5)
            txt(img,74,1515,[("Tapi yang nahan bar?",OFF)],M8(46),lt-1.4)
            txt(img,70,1590,[("TANGAN LU.",LIME)],B(130),lt-2.6)
        elif k=="fact":
            ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); p=eo(lt/0.35)
            od.rounded_rectangle([50,1080,1030,1760],30,fill=CARB+(int(225*p),),outline=(41,41,41,int(255*p)),width=2)
            img.alpha_composite(ov)
            txt(img,100,1120,[("FAKTA · RISET THE LANCET",LIME)],M8(30),lt-0.1,sp=4,dy=0)
            txt(img,100,1175,[("Tiap genggaman 5 kg lebih lemah",OFF)],M8(42),lt-0.3)
            txt(img,100,1230,[("dikaitkan dengan risiko kematian",OFF)],M8(42),lt-0.5)
            if lt>0.9:
                v=min(16,int(16*eo((lt-0.9)/1.2))); txt(img,94,1270,[(f"+{v}%",LIME)],B(300),9,dy=0)
            txt(img,100,1565,[("Prediktornya lebih kuat",OFF)],M6(38),lt-2.6)
            txt(img,100,1612,[("dari tekanan darah.",OFF)],M6(38),lt-2.8)
            txt(img,100,1690,[("Leong dkk. 2015 · ±140rb orang, 17 negara",STEEL)],M6(28),lt-3.2,dy=0)
            if lt>5.2:
                txt(img,70,830,[("KABAR BAIKNYA:",OFF)],B(110),lt-5.2)
                txt(img,70,925,[("BISA DILATIH.",LIME)],B(110),lt-5.5)
        else:
            txt(img,74,1150,[("KENAPA GENGGAMAN",OFF)],B(120),lt-0.05)
            txt(img,74,1260,[("PENTING?",LIME)],B(120),lt-0.2)
            items=[("01","Narik beban lebih mantap"),("02","Gendong anak, bawa galon"),("03","Penanda badan sehat")]
            cur=0
            for i,(n,s) in enumerate(items):
                st=0.6+i*2.4
                if lt<st: continue
                cur=i; y=1410+i*112; p=eo((lt-st)/0.35)
                ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
                od.rounded_rectangle([74-40*(1-p),y,74+690-40*(1-p),y+92],20,fill=CARB+(int(220*p),),outline=LIME+(int(255*p),) if i==cur and lt<st+2.4 else (60,60,60,int(255*p)),width=3)
                img.alpha_composite(ov)
                txt(img,100,y+12,[(n,LIME)],B(72),lt-st,dy=0)
                txt(img,185,y+24,[(s,OFF)],M8(36),lt-st-0.05,dy=0)
            if lt>=0.6:
                kk=["n1","n2","n3"][cur]; st=0.6+cur*2.4
                mascot(img,kk,lt-st,790,1450,320)
    elif k=="stats":
        img=Image.alpha_composite(kb(P3,lt,4.5,1.0,1.05,0.4),G_ST)
        txt(img,74,150,[("FIT AT 40 · BACK DAY",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,205,[("SESI ",OFF),("HARI INI.",LIME)],B(130),lt-0.1)
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); p=eo((lt-0.4)/0.35)
        if p>0:
            od.rounded_rectangle([60,1500,1020,1720],28,fill=CARB+(int(220*p),),outline=(41,41,41,int(255*p)),width=2); img.alpha_composite(ov)
        cw=960/3
        for i,(v,l,c) in enumerate([("48:51","DURASI",OFF),("283","KKAL",LIME),("88","BPM",OFF)]):
            x=60+cw*i+cw/2
            txt(img,x,1525,[(v,c)],B(130),lt-0.5-i*0.15,dy=20,center=True)
            txt(img,x,1670,[(l,STEEL)],M8(26),lt-0.6-i*0.15,sp=4,dy=0,center=True)
            if i and p>0: ImageDraw.Draw(img).line([60+cw*i,1535,60+cw*i,1695],fill=(60,60,60),width=2)
        p=eo((lt-0.9)/0.4)
        if p>0:
            x0,y0=50,1130+int(40*(1-p)); sh=Image.new("RGBA",(W,H),(0,0,0,0))
            ImageDraw.Draw(sh).ellipse([x0-6,y0+6,x0+D+12,y0+D+20],fill=(0,0,0,int(160*p)))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
            wm=WM.point(lambda v:int(v*p)); img.paste(WC,(x0,y0),wm)
            ImageDraw.Draw(img).ellipse([x0-5,y0-5,x0+D+5,y0+D+5],outline=LIME+(int(255*p),),width=7)
    elif k=="cta":
        img=Image.alpha_composite(kb(P3,lt,3.0,1.06,1.12,0.35),G_CTA)
        txt(img,74,1230,[("CHALLENGE",LIME)],M8(32),lt-0.05,sp=4,dy=0)
        txt(img,70,1285,[("LU KUAT GANTUNG",OFF)],B(150),lt-0.1)
        txt(img,70,1425,[("BERAPA ",OFF),("DETIK?",LIME)],B(150),lt-0.3)
        txt(img,74,1610,[("Coba dead hang, tulis di komen.",OFF)],M8(44),lt-0.7)
        mascot(img,"tanya",lt-0.4,60,820,320)
    else:
        img=Image.new("RGBA",(W,H),CARB+(255,))
        txt(img,74,700,[("IZZI ZEAN",OFF)],B(200),lt-0.05)
        txt(img,74,900,[("FIT AT 40 · ",LIME),("STRONGER EVERY DAY",OFF)],M8(36),lt-0.3,dy=0)
        p=eo((lt-0.5)/0.4)
        if p>0: ImageDraw.Draw(img).rectangle([76,970,76+int(140*p),980],fill=LIME)
        txt(img,74,1010,[("Follow @izzi_zean",STEEL)],M6(34),lt-0.6,dy=0)
    if k!="end": txt(img,1006-M6(30).getlength("@izzi_zean"),1830,[("@izzi_zean",OFF)],M6(30),9,dy=0,a=0.8)
    for a,b,kk in SC[1:]:
        c=int(a*FPS)
        if 0<=f-c<4: img.alpha_composite(Image.new("RGBA",img.size,LIME+(int(110*(1-(f-c)/4)),)))
    if f>=N-12: img.alpha_composite(Image.new("RGBA",img.size,(0,0,0,int(255*(f-(N-12))/12))))
    if PV: img.convert("RGB").resize((360,640)).save(S+f"bd/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
