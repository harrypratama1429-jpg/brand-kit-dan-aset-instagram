import sys, subprocess, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S=sys.argv[1]+"/"; OUT=sys.argv[2]; PV=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
W,H,FPS=1080,1920,30; LIME=(212,255,0); OFF=(245,245,245); STEEL=(160,160,160); CRIM=(229,57,53); C=np.array([18,18,18.])
F=lambda n,s: ImageFont.truetype(S+"fonts/"+n,s); B=lambda s:F("Bebas.ttf",s)
MX="/home/user/izzi_zean/FINAL/Maskot_PNG/ekspresi/"
def grade(im):
    im=ImageEnhance.Contrast(im).enhance(1.06); return ImageEnhance.Color(im).enhance(0.9)
def portrait(p,fx=0.5,zoom=1.0,fy=0.5):
    im=grade(Image.open(S+"wu/"+p).convert("RGB")); s=H*1.08*zoom/im.height
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
    cw,ch=int(W*1.08),int(H*1.08); x0=int(min(im.width-cw,max(0,fx*im.width-cw/2))); y0=int(min(im.height-ch,max(0,fy*im.height-ch/2)))
    return im.crop((x0,y0,x0+cw,y0+ch))
def landfit(p):
    im=grade(Image.open(S+"wu/"+p).convert("RGB"))
    bg=im.resize((int(H*1.08*im.width/im.height),int(H*1.08))).filter(ImageFilter.GaussianBlur(30))
    bg=ImageEnhance.Brightness(bg).enhance(0.45); cw=int(W*1.08); x0=(bg.width-cw)//2; bg=bg.crop((x0,0,x0+cw,bg.height))
    fg=im.resize((cw,int(cw*im.height/im.width)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
    bg.paste(fg,(0,int(bg.height*0.52-fg.height/2))); return bg
def anchor(p,zoom,fx,fy,ty):
    im=grade(Image.open(S+"wu/"+p).convert("RGB")); cw,ch=int(W*1.08),int(H*1.08); sc=cw*zoom/im.width
    im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2))
    can=Image.new("RGB",(cw,ch),(18,18,18)); ox=int(cw/2-fx*im.width); oy=int(ty*1.08-fy*im.height)
    can.paste(im,(ox,oy)); a=np.asarray(can).astype(float); y=np.arange(ch)[:,None,None]
    k=np.clip(1-(y-max(oy,0))/280,0,1)**1.3*0.97; return Image.fromarray((a*(1-k)+C*k).astype(np.uint8))
P={"hook":anchor("p3.jpg",1.0,0.5,0.0,700),"wu":portrait("p2.jpg",0.5),"st":portrait("p1.jpg",0.45),
   "s1":landfit("p0.jpg"),"s2":anchor("p3.jpg",1.5,0.27,0.08,820),"rumus":portrait("p4.jpg",0.55)}
def mload(n,h=360):
    m=Image.open(MX+n).convert("RGBA"); return m.resize((int(m.width*h/m.height),h),Image.LANCZOS)
import random
RIG={}
for k in "ABCD":
    for b in ("","_b"):
        m=Image.open(S+"talk/rig/m"+k+b+".png").convert("RGBA"); bb=m.getbbox(); m=m.crop(bb)
        RIG[k+b]=m.resize((int(m.width*430/m.height),430),Image.LANCZOS)
pcm=subprocess.run(["ffmpeg","-v","error","-i",S+"wu/vo/vo.wav","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
xa=np.frombuffer(pcm,np.int16).astype(np.float32)/32768; hop=16000//30; NN=int(55.7*30)+5
xa=np.concatenate([xa,np.zeros(hop*NN,np.float32)])
env=np.array([np.sqrt(np.mean(xa[i*hop:(i+1)*hop]**2)+1e-9) for i in range(NN)]); env=env/(np.percentile(env[env>1e-3],95)+1e-9)
env=np.convolve(env,[0.25,0.5,0.25],"same")
SEQ=[]; cur="A"; hold=0
for i in range(NN):
    e=env[i]; want="A" if e<0.12 else "B" if e<0.35 else ("D" if (i//3)%3==0 else "C")
    if want!=cur and hold>=2: cur,hold=want,0
    else: hold+=1
    SEQ.append(cur)
random.seed(5); BL=set(); tb=40
while tb<NN: BL.update(range(tb,tb+4)); tb+=random.randint(70,130)
def bubble(sym,col):
    b=Image.new("RGBA",(130,130),(0,0,0,0)); d=ImageDraw.Draw(b)
    d.ellipse([4,4,126,126],fill=(255,255,255,255)); d.ellipse([12,12,118,118],fill=col+(255,))
    if sym=="x": d.line([42,42,88,88],fill=(255,255,255,255),width=14); d.line([88,42,42,88],fill=(255,255,255,255),width=14)
    elif sym=="v": d.line([36,68,56,88,94,44],fill=(18,18,18,255),width=14)
    else:
        f=B(96); w=f.getlength(sym); d.text((65-w/2,16),sym,font=f,fill=(18,18,18,255))
    return b
BUB={"?":bubble("?",LIME),"1":bubble("1",LIME),"2":bubble("2",LIME),"x":bubble("x",CRIM),"v":bubble("v",LIME),"!":bubble("!",LIME)}
M={k:mload(v) for k,v in dict(tanya="e_tanya.png",n1="e_n1.png",n2="e_n2.png",kesal="e_kesal.png",pusing="e_pusing.png",jempol="e_jempol.png",semangat="e_semangat.png").items()}
# scenes: (start,end,photo,mascot)
SC=[(0,5.4,"hook","?"),(5.4,19.5,"wu","1"),(19.5,27.1,"st","2"),(27.1,37.3,"s1","x"),(37.3,42.9,"s2","x"),(42.9,49.0,"rumus","v"),(49.0,53.2,None,"!"),(53.2,55.7,None,None)]
DUR=55.7; N=int(DUR*FPS)
GT=np.zeros((H,W,4),np.uint8); yy=np.arange(H)
a=np.maximum(np.clip(1-yy/1100,0,1)**1.1*0.95, np.clip((yy-1300)/620,0,1)**1.5*0.7)*255
GT[...,:3]=18; GT[...,3]=a[:,None]; GT=Image.fromarray(GT)
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def eb(x):
    x=max(0,min(1,x)); c1=1.7; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
def txt(img,x,y,parts,f,t,sp=0,dy=34):
    p=eo(t/0.35)
    if p<=0: return
    lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay); yy=y+dy*(1-p)
    for s,c in parts:
        for ch in (s if sp else [s]):
            d.text((x,yy),ch,font=f,fill=c+(int(255*p),)); x+=f.getlength(ch)+sp
    img.alpha_composite(lay)
def bar(img,t,y):
    p=eo(t/0.4)
    if p>0: ImageDraw.Draw(img).rectangle([76,y,76+int(140*p),y+10],fill=LIME)
def kick(img,t,s="FIT AT 40 · TIPS"): txt(img,74,190,[(s,LIME)],F("Mont800.ttf",32),t,sp=4,dy=0)
MB=F("Mont800.ttf",46); MR=F("Mont600.ttf",42)
def chip(img,x,y,s,col,t,f=None):
    f=f or F("Mont800.ttf",34); p=eo(t/0.3)
    if p<=0: return
    w=f.getlength(s)+40; lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay); yy=y+20*(1-p)
    d.rounded_rectangle([x,yy,x+w,yy+62],31,fill=col+(int(235*p),)); d.text((x+20,yy+12),s,font=f,fill=(18,18,18,int(255*p)))
    img.alpha_composite(lay); return x+w
def xitem(img,x,y,s,t,ok=False):
    p=eo(t/0.35)
    if p<=0: return
    lay=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(lay); yy=y+30*(1-p); al=int(255*p)
    col=LIME if ok else CRIM
    d.ellipse([x,yy+4,x+50,yy+54],fill=col+(al,))
    if ok: d.line([x+12,yy+30,x+22,yy+40,x+39,yy+18],fill=(18,18,18,al),width=7)
    else: d.line([x+15,yy+19,x+35,yy+39],fill=(255,255,255,al),width=7); d.line([x+35,yy+19,x+15,yy+39],fill=(255,255,255,al),width=7)
    yl=yy
    for i,line in enumerate(s.split("\n")):
        d.text((x+72,yl+2),line,font=MB if i==0 else MR,fill=(OFF if i==0 else (215,215,215))+(al,)); yl+=58 if i==0 else 52
    img.alpha_composite(lay)
if not PV:
    o=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for f in (PV or range(N)):
    t=f/FPS; si=[i for i,s in enumerate(SC) if s[0]<=t<s[1]][0]; a0,b0,ph,mk=SC[si]; lt=t-a0
    if ph:
        im=P[ph]; z=1.08-0.06*lt/(b0-a0); cw,ch=W*1.08/z,H*1.08/z; ox=(W*1.08-cw)/2; oy=(H*1.08-ch)/2
        img=im.resize((W,H),Image.BILINEAR,box=(ox,oy,ox+cw,oy+ch)).convert("RGBA"); img.alpha_composite(GT)
    else: img=Image.new("RGBA",(W,H),(18,18,18,255))
    if si==0:
        kick(img,lt-0.05)
        txt(img,70,240,[("WARMING UP",OFF)],B(165),lt-0.15)
        txt(img,70,400,[("≠ ",LIME),("STRETCHING.",OFF)],B(165),lt-0.4)
        bar(img,lt-0.7,580)
        txt(img,74,620,[("Banyak yang nganggep sama.",OFF)],MB,lt-0.9)
    elif si==1:
        kick(img,lt-0.05,"01 · SEBELUM LATIHAN")
        txt(img,70,240,[("WARMING ",OFF),("UP",LIME)],B(165),lt-0.1)
        bar(img,lt-0.4,420)
        txt(img,74,460,[("Gerak ringan & dinamis, 5–10 menit.",OFF)],MB,lt-3.1)
        txt(img,74,525,[("Badan anget, sendi siap diajak kerja.",OFF)],MR,lt-10.5)
        x=74
        for k,s in enumerate(["Jalan cepat","Arm circle","Squat tanpa beban"]):
            tk=[6.6,7.8,9.0][k]
            if lt>tk:
                x2=chip(img,x if k<2 else 74,620 if k<2 else 700,s,LIME,lt-tk)
                if k<2 and lt>tk and x2: x=x2+16
            elif k<2: x+=F("Mont800.ttf",34).getlength(s)+56
    elif si==2:
        kick(img,lt-0.05,"02 · SESUDAH LATIHAN")
        txt(img,70,240,[("STRETCH",OFF),("ING",LIME)],B(165),lt-0.1)
        bar(img,lt-0.4,420)
        txt(img,74,460,[("Tahan posisi 10–30 detik.",OFF)],MB,lt-2.8)
        txt(img,74,525,[("Sampai kerasa ketarik, bukan sakit.",OFF)],MR,lt-4.5)
        txt(img,74,585,[("Tujuannya: otot lebih lentur.",OFF)],MR,lt-5.8)
    elif si==3:
        kick(img,lt-0.05,"YANG SERING SALAH")
        txt(img,70,240,[("SALAH ",OFF),("#1",CRIM)],B(165),lt-0.1)
        xitem(img,74,450,"Stretching lama pas badan dingin,\nterus langsung angkat beban.",lt-0.5)
        txt(img,74,610,[("Ditahan >60 detik sebelum latihan,",OFF)],MB,lt-6.1)
        txt(img,74,672,[("tenaga bisa turun sementara.",LIME)],MB,lt-8.2)
        txt(img,74,745,[("Riset: Simic dkk. 2013, Kay & Blazevich 2012",STEEL)],F("Mont600.ttf",28),lt-8.8)
    elif si==4:
        kick(img,lt-0.05,"YANG SERING SALAH")
        txt(img,70,240,[("SALAH ",OFF),("#2 & #3",CRIM)],B(165),lt-0.1)
        xitem(img,74,450,"Stretching sambil mantul-mantul.\nOtot malah bisa ketarik paksa.",lt-0.5)
        xitem(img,74,620,"Ditahan sampai sakit.\nCukup sampai kerasa ketarik.",lt-3.9)
    elif si==5:
        kick(img,lt-0.05)
        txt(img,70,240,[("RUMUS ",OFF),("GAMPANG.",LIME)],B(165),lt-0.1)
        xitem(img,74,450,"SEBELUM = Warming up",lt-2.6,ok=True)
        xitem(img,74,540,"SESUDAH = Stretching",lt-4.4,ok=True)
    elif si==6:
        txt(img,74,520,[("SELAMA INI",OFF)],B(170),lt-0.05)
        txt(img,74,690,[("LU YANG ",OFF),("MANA?",LIME)],B(170),lt-0.3)
        bar(img,lt-0.6,880)
        txt(img,74,920,[("Tulis di komen.",STEEL)],MR,lt-0.8)
    else:
        txt(img,74,720,[("IZZI ZEAN",OFF)],B(200),lt-0.05)
        txt(img,74,920,[("FIT AT 40 · ",LIME),("STRONGER EVERY DAY",OFF)],F("Mont800.ttf",36),lt-0.3,dy=0)
        bar(img,lt-0.5,990); txt(img,74,1030,[("Follow @izzi_zean",STEEL)],F("Mont600.ttf",34),lt-0.6,dy=0)
    if si<7:
        e=env[min(f,NN-1)]; spr=RIG[SEQ[min(f,NN-1)]+("_b" if f in BL else "")]
        pin=eb(t/0.45); sc=max(0.01,pin)*(1+0.012*e)
        mm=spr.resize((max(1,int(spr.width*sc)),max(1,int(spr.height*sc))),Image.BILINEAR)
        ang=1.2*math.sin(t*1.7)+1.8*min(e,1.2)*math.sin(t*6.0)
        pad=Image.new("RGBA",(mm.width+60,mm.height+30),(0,0,0,0)); pad.alpha_composite(mm,(30,30)); mm=pad.rotate(ang,resample=Image.BICUBIC,center=(pad.width//2,pad.height))
        bob=int(5*math.sin(t*3.2)); x=1060-mm.width; y=1800-mm.height+bob
        sh=Image.new("RGBA",img.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([x+min(30,mm.width//3),1770,x+max(mm.width-30,mm.width//3+1),1805],fill=(0,0,0,90)); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        img.alpha_composite(mm,(x,y))
        if mk:
            bq=eb(lt/0.4)
            if bq>0.05:
                bm=BUB[mk].resize((int(130*bq),int(130*bq)),Image.BILINEAR); img.alpha_composite(bm,(x+10-bm.width//2+40,y+40-bm.height//2))
    if si<7: txt(img,74,1830,[("@izzi_zean",OFF)],F("Mont600.ttf",30),9,dy=0)
    for c in [s[0] for s in SC[1:]]:
        if 0<=t-c<0.13: img.alpha_composite(Image.new("RGBA",img.size,LIME+(int(100*(1-(t-c)/0.13)),)))
    if f>=N-12: img.alpha_composite(Image.new("RGBA",img.size,(0,0,0,int(255*(f-(N-12))/12))))
    if PV: img.convert("RGB").resize((360,640)).save(S+f"wu/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
