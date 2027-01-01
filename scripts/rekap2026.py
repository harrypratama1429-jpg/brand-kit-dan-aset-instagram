import glob, subprocess, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S="/tmp/claude-0/s/692029293177/scratchpad/"; R=S+"rk/"; U=glob.glob("/root/.claude/uploads/*/")[0]
OUT="/home/user/brand-kit-dan-aset-instagram/FINAL/Reels_Rekap2026_"
MUS=glob.glob(U+"0973a447-*.mp3")[0]
W,H,FPS=1080,1920,30; LIME=(212,255,0); OFF=(245,245,245); STEEL=(150,150,150); CARB=(18,18,18); GRAPH=(41,41,41)
B=lambda s: ImageFont.truetype(S+"fonts/Bebas.ttf",s)
def MV(s,w):
    f=ImageFont.truetype(S+"fonts/MontVar.ttf",s); f.set_variation_by_name(w); return f
M8=lambda s: MV(s,"ExtraBold"); M6=lambda s: MV(s,"SemiBold")
# (key, start_frac or abs, dur, mode)
CL=[("5fccecf7",0.40,2.6,"fill"),("4e34c324",0.40,1.4,"fill"),("4806278a",0.40,1.3,"fill"),("6de70971",0.40,1.3,"fill"),
    ("ea5ea37d",0.40,1.3,"fill"),("c3a7aea3",0.40,1.3,"fill"),("08f661c2",0.40,1.3,"fill"),("5d12244f",0.40,2.0,"fill"),
    ("6d89747b",0.35,2.5,"fill"),("86f2c05d",0.40,1.5,"fill"),("518c0ae5",0.30,3.0,"fill"),("c8542576",0.40,2.5,"fill"),
    ("927f686c",63.2,3.5,"fill"),("469e9e9d",0.40,3.0,"fill"),("5bcc5fad",0.0,4.2,"fit")]
GR="unsharp=5:5:0.6,eq=contrast=1.08:saturation=1.1,colorbalance=rs=-0.03:bs=0.05:rh=0.05:bh=-0.03,vignette=PI/5,fps=30"
def run(c): subprocess.run(c,check=True)
os.makedirs(R+"c",exist_ok=True); lst=[]; marks=[]; t=0
for i,(k,ss,du,mode) in enumerate(CL):
    f=glob.glob(U+k+"*")[0]
    info=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=color_transfer","-select_streams","v","-of","json",f],capture_output=True,text=True).stdout)
    D=float(info["format"]["duration"]); st=ss*D if ss<1 else ss
    tm="zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if info["streams"][0].get("color_transfer")=="arib-std-b67" else ""
    sc=("scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920" if mode=="fill"
        else "scale=1080:-2:flags=lanczos,pad=1080:1920:0:(oh-ih)/2:color=0x121212")
    o=R+f"c/{i:02d}.mov"
    run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{st}","-i",f,"-t",f"{du}","-vf",tm+sc+","+GR,"-af","aresample=48000","-ac","2",
         "-c:v","libx264","-crf","15","-preset","fast","-c:a","pcm_s16le","-shortest",o])
    lst.append(o); marks.append(t); t+=du
T=t
with open(R+"l.txt","w") as fh: fh.write("".join(f"file '{x}'\n" for x in lst))
run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","0","-i",R+"l.txt","-c:v","libx264","-crf","15","-preset","fast","-c:a","pcm_s16le",R+"base.mov"])
M=marks
def sec(i): return M[i]
def shd(d,x,y,s,f,c,a=255): d.text((x+3,y+5),s,font=f,fill=(0,0,0,int(170*a/255))); d.text((x,y),s,font=f,fill=c+(a,))
def center(d,y,s,f,c,a=255): shd(d,(W-f.getlength(s))/2,y,s,f,c,a)
def pop(t,t0,d=0.3): return float(np.clip((t-t0)/d,0,1))
def sp(d,x,y,s,f,c,t=4):
    for ch in s: d.text((x,y),ch,font=f,fill=c); x+=f.getlength(ch)+t
def spw(s,f,t=4): return sum(f.getlength(ch)+t for ch in s)-t
N=int(T*FPS)
dec=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",R+"base.mov","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",R+"base.mov",
    "-map","0:v","-map","1:a","-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",R+"ov.mp4"],stdin=subprocess.PIPE)
ys=np.arange(H)[:,None,None]; top=np.clip((620-ys)/620,0,1)**1.2*0.75; bot=np.clip((ys-1300)/620,0,1)**1.1*0.8
SH=(1-np.maximum(top,bot)).astype(np.float32)
mas=Image.open("/home/user/brand-kit-dan-aset-instagram/FINAL/Maskot_PNG/ekspresi/e_jempol.png").convert("RGBA")
for i in range(N):
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    t=i/FPS; fr=np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(np.float32)
    dark = (sec(13)<=t<sec(14))
    if dark: fr=np.array(Image.fromarray(fr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)*0.35
    else: fr=fr*SH
    im=Image.fromarray(fr.clip(0,255).astype(np.uint8)).convert("RGBA"); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    # persistent kicker
    sp(d,70,110,"FIT AT 40 · REKAP 2026",M8(30),LIME)
    # cut flash
    for m in M[1:]:
        if 0<=t-m<0.08: d.rectangle([0,0,W,H],fill=(245,245,245,70))
    if t<sec(1):
        a=int(255*pop(t,0.1)); center(d,190,"2026",B(260),LIME,a); center(d,440,"GW NGAPAIN AJA?",B(120),OFF,int(255*pop(t,0.5)))
    elif t<sec(8):
        a=int(255*pop(t,sec(1))); shd(d,70,180,"01",B(110),LIME,a); shd(d,70,285,"LATIHAN.",B(150),OFF,a)
        tags=["PUSH","PULL","LEG","FULL BODY","BACK","REST"]; k=min(len(tags),int((t-sec(1))/0.9)+1); x=72
        for tg in tags[:k]:
            f=M8(30); w=f.getlength(tg)+36; d.rounded_rectangle([x,450,x+w,500],25,outline=LIME,width=3); d.text((x+18,459),tg,font=f,fill=LIME); x+=w+14
    elif t<sec(8)+0.001 or t<sec(8):
        pass
    if sec(7)<=t<sec(8):
        for j,(lab,dur,kc) in enumerate([("PULL DAY","58:57","314 KKAL"),("LEG DAY","36:00","329 KKAL")]):
            a=int(255*pop(t,sec(7)+0.15+j*0.35)); y0=1380+j*150
            d.rounded_rectangle([66,y0,W-66,y0+128],22,fill=CARB+(int(a*0.88),)); d.rectangle([66,y0+22,76,y0+106],fill=LIME+(a,))
            d.text((100,y0+22),lab,font=B(80),fill=OFF+(a,)); r=W-100
            d.text((r-M8(34).getlength(kc),y0+72),kc,font=M8(34),fill=LIME+(a,)); d.text((r-B(76).getlength(dur),y0+6),dur,font=B(76),fill=OFF+(a,))
    if sec(8)<=t<sec(10):
        a=int(255*pop(t,sec(8))); shd(d,70,180,"02",B(110),LIME,a); shd(d,70,285,"NIGHT WALK.",B(150),OFF,a)
        shd(d,72,450,"Jalan kaki juga dihitung.",M6(38),OFF,int(255*pop(t,sec(8)+0.5)))
    if sec(10)<=t<sec(11):
        a=int(255*pop(t,sec(10))); shd(d,70,180,"03",B(110),LIME,a); shd(d,70,285,"3 LAGU ORIGINAL.",B(150),OFF,a)
        for j,s in enumerate(["TETAPLAH TERSENYUM","BREAK THE CHAIN","KU KAN TERUS MAJU"]):
            aa=int(255*pop(t,sec(10)+0.4+j*0.45)); y0=1380+j*120
            d.rounded_rectangle([66,y0,W-66,y0+100],20,fill=CARB+(int(aa*0.85),)); d.text((100,y0+14),f"0{j+1}",font=B(76),fill=LIME+(aa,)); d.text((190,y0+14),s,font=B(76),fill=OFF+(aa,))
        shd(d,72,450,"Lagu gw sendiri buat backsound.",M6(38),OFF,int(255*pop(t,sec(10)+0.3)))
    if sec(11)<=t<sec(12):
        a=int(255*pop(t,sec(11))); shd(d,70,180,"04",B(110),LIME,a); shd(d,70,285,"BEDAH BUKU.",B(150),OFF,a)
        shd(d,72,450,"48 Laws of Power, Robert Greene.",M6(38),OFF,int(255*pop(t,sec(11)+0.4)))
    if sec(12)<=t<sec(13):
        a=int(255*pop(t,sec(12))); shd(d,70,180,"05",B(110),LIME,a); shd(d,70,285,"MINI INTERVIEW.",B(150),OFF,a)
        aa=int(255*pop(t,sec(12)+0.5)); y0=1420
        d.rounded_rectangle([66,y0,W-66,y0+170],24,fill=CARB+(int(aa*0.88),)); d.rectangle([66,y0+24,76,y0+146],fill=LIME+(aa,))
        d.text((100,y0+14),"1.198",font=B(120),fill=LIME+(aa,)); x=100+B(120).getlength("1.198 ")
        d.text((x,y0+30),"ORANG NONTON PART 1",font=M8(34),fill=OFF+(aa,)); d.text((x,y0+80),"15 share · 12 save",font=M6(30),fill=STEEL+(aa,))
    if dark:
        a=int(255*pop(t,sec(13))); center(d,420,"30 HARI TERAKHIR",M8(40),LIME,a)
        rows=[("34","POSTINGAN"),("30","REELS"),("3.947","TOTAL REACH")]
        for j,(n,l) in enumerate(rows):
            aa=int(255*pop(t,sec(13)+0.3+j*0.45)); y=540+j*300
            center(d,y,n,B(230),OFF if j<2 else LIME,aa); center(d,y+215,l,M8(38),STEEL,aa)
    if t>=sec(14):
        a=int(255*pop(t,sec(14))); center(d,230,"2026: BERES.",B(150),OFF,a); center(d,390,"2027: GAS LAGI.",B(150),LIME,int(255*pop(t,sec(14)+0.6)))
        aa=int(255*pop(t,sec(14)+1.2)); pf=M8(36); s="FOLLOW @izzi_zean"; pw=pf.getlength(s)+80
        d.rounded_rectangle([(W-pw)/2,1450,(W+pw)/2,1535],42,fill=LIME+(aa,)); d.text(((W-pw)/2+40,1470),s,font=pf,fill=CARB+(aa,))
    d.text((70,H-100),"@izzi_zean",font=M6(28),fill=OFF+(210,))
    pt="Progress, not perfection."; d.text((W-70-M6(24).getlength(pt),H-98),pt,font=M6(24),fill=STEEL+(220,))
    im.alpha_composite(ov); enc.stdin.write(im.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); dec.terminate()
run(["ffmpeg","-nostdin","-v","error","-y","-i",R+"ov.mp4","-i",MUS,"-filter_complex",
     f"[1:a]afade=t=in:d=0.5,afade=t=out:st={T-1.8}:d=1.8,loudnorm=I=-14:TP=-1.5[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-t",f"{T}",OUT+"MySound.mp4"])
run(["ffmpeg","-nostdin","-v","error","-y","-i",R+"ov.mp4","-i",MUS,"-filter_complex",
     f"[0:a]afade=t=out:st={T-1.5}:d=1.5,loudnorm=I=-16:TP=-1.5[a]",
     "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k",OUT+"SuaraAsli.mp4"])
print("done",round(T,1),N)
