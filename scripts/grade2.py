import sys, numpy as np, colorsys
from PIL import Image, ImageFilter
lum=lambda x:(0.2126*x[...,0]+0.7152*x[...,1]+0.0722*x[...,2])[...,None]
def sat(x,s): L=lum(x); return L+(x-L)*s
def hsv(a):
    mx=a.max(2);mn=a.min(2);d=mx-mn+1e-6;r,g,b=a[...,0],a[...,1],a[...,2]
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    return h,(mx-mn)/(mx+1e-6),mx
def finish(x,mono,H,W):
    if mono: x=lum(x).repeat(3,2)
    x=np.clip(x,0,1); x=x+0.18*(x-0.45)*(1-np.abs(2*x-1))*1.6
    x=np.clip(x*1.02-0.015,0,1)
    if not mono:
        sh=(1-lum(x))**3; x[...,2:3]+=0.015*sh; x[...,0:1]-=0.008*sh
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H*0.55)/(H*0.75))**2)
    x=x*(1-0.5*np.clip(d-0.3,0,1)[...,None])
    x+=np.random.default_rng(7).normal(0,0.01,(H,W,1))
    return np.clip(x,0,1)
def go(src,out,mask=None,mono=False,bg_dark=0.65,bg_blur=0,feather=10):
    im=Image.open(src).convert("RGB");W,H=im.size
    a=np.asarray(im,np.float32)/255.
    h,s,v=hsv(a)
    # kill loud colors: blue stool, orange/yellow wheel, red tape — only strong saturations
    blue=((h>185)&(h<255)&(s>0.35)).astype(np.float32)
    loud=np.maximum(blue,((s>0.6)&(v>0.45)&~((h>300)|(h<15))).astype(np.float32))  # keep magenta shirt logo
    loud=np.asarray(Image.fromarray((loud*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)),np.float32)[...,None]/255.
    x=sat(a,0.88)
    if mask:
        m=np.asarray(Image.open(mask).convert("L").filter(ImageFilter.GaussianBlur(feather)),np.float32)[...,None]/255.
        src_bg=np.asarray(im.filter(ImageFilter.GaussianBlur(bg_blur)),np.float32)/255. if bg_blur else a
        b=sat(src_bg,0.3)*bg_dark
        x=x*m+b*(1-m)
    else: m=np.zeros_like(loud)
    x=x*(1-loud*(1-m))+sat(x,0.1)*0.8*loud*(1-m)
    Image.fromarray((finish(x,mono,H,W)*255).astype(np.uint8)).save(out,quality=95)
P=sys.argv[1]
go(f"{P}/p1.png",f"{P}/g1.jpg")
go(f"{P}/p2.png",f"{P}/g2.jpg",f"{P}/p2_mask.png",bg_dark=0.62,bg_blur=3)
go(f"{P}/p3.png",f"{P}/g3.jpg",f"{P}/p3_mask.png",mono=True,bg_dark=0.62,bg_blur=3)
