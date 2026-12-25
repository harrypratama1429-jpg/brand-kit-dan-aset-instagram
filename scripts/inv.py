import glob, subprocess, os, io
from PIL import Image, ImageDraw, ImageOps
pats=["real/[pv]?.*","leg/l?.mp4","push/p?.mp4","fri/v?.mp4","fri/q?.mp4","fri/r?.mp4","fri/p?.jpg","fri2/w0?.mp4","d7/v?.mp4","m/m?.mov","x/x?.mp4","rest_raw/r??.*","clips_raw/c?.mp4","bday_raw/p?.jpg","bday_raw/v.mp4","wk/k0?.jpeg","g2in/p?.jpg","wa/*.jpeg","wa2/*.jpeg","china/c??.jpg","ibu/s*.mp4","ibu/s5.webp"]
files=[]
for p in pats: files+=sorted(glob.glob(p))
th=[]
for f in files:
    if f.endswith((".mp4",".mov")):
        d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout or 0)
        b=subprocess.run(["ffmpeg","-v","error","-ss",str(d*0.4),"-i",f,"-frames:v","1","-f","image2pipe","-vcodec","mjpeg","-"],capture_output=True).stdout
        try: im=Image.open(io.BytesIO(b))
        except: continue
        lab=f"{f} {d:.0f}s"
    else:
        im=ImageOps.exif_transpose(Image.open(f)); lab=f
    im=im.convert("RGB"); im.thumbnail((180,240))
    t=Image.new("RGB",(190,270),(20,20,20)); t.paste(im,((190-im.width)//2,0))
    ImageDraw.Draw(t).text((3,248),lab[-30:],fill=(212,255,0)); th.append(t)
cols=10
for k in range(0,len(th),40):
    ch=th[k:k+40]; rows=(len(ch)+cols-1)//cols
    S=Image.new("RGB",(cols*190,rows*270))
    for i,t in enumerate(ch): S.paste(t,((i%cols)*190,(i//cols)*270))
    S.save(f"cs/inv{k//40}.jpg",quality=85)
print(len(th))
