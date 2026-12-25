import sys, numpy as np
from PIL import Image, ImageFilter
def grade(src, mask, out, mono=False, bg_dark=0.55, bg_blur=6):
    im=Image.open(src).convert("RGB"); W,H=im.size
    m=Image.open(mask).convert("L").filter(ImageFilter.GaussianBlur(3))
    m=np.asarray(m,np.float32)[...,None]/255.
    a=np.asarray(im,np.float32)/255.
    blur=np.asarray(im.filter(ImageFilter.GaussianBlur(bg_blur)),np.float32)/255.
    lum=lambda x:(0.2126*x[...,0]+0.7152*x[...,1]+0.0722*x[...,2])[...,None]
    def sat(x,s): L=lum(x); return L+(x-L)*s
    # person: gentle grade
    p=sat(a,0.88)
    # background: blur, strong desat, darker
    b=sat(blur,0.25)*bg_dark
    x=p*m+b*(1-m)
    if mono:
        x=lum(x).repeat(3,2)
    # contrast S-curve around 0.45
    x=np.clip(x,0,1); x=x+0.18*(x-0.45)*(1-np.abs(2*x-1))*1.6
    x=np.clip(x*1.02-0.015,0,1)
    # cool shadows slightly (not on mono)
    if not mono:
        sh=(1-lum(x))**3; x[...,2:3]+=0.015*sh; x[...,0:1]-=0.008*sh
    # vignette
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H*0.55)/(H*0.75))**2)
    x=x*(1-0.45*np.clip(d-0.35,0,1)[...,None])
    # subtle grain
    rng=np.random.default_rng(7); x+=rng.normal(0,0.012,(H,W,1))
    Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(out, quality=95)
P=sys.argv[1]
grade(f"{P}/p1.png",f"{P}/p1_mask.png",f"{P}/g1.jpg",bg_dark=0.6,bg_blur=5)
grade(f"{P}/p2.png",f"{P}/p2_mask.png",f"{P}/g2.jpg",bg_dark=0.5,bg_blur=7)
grade(f"{P}/p3.png",f"{P}/p3_mask.png",f"{P}/g3.jpg",mono=True,bg_dark=0.5,bg_blur=7)
grade(f"{P}/p3.png",f"{P}/p3_mask.png",f"{P}/g3c.jpg",bg_dark=0.5,bg_blur=7)
