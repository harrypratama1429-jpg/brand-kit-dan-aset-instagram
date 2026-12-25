import json,cv2,numpy as np,sys
from PIL import Image,ImageDraw
S=sys.argv[1]
R=[r for r in json.load(open(S+'/gd/pc.json')) if r['h']>=75 and r['t']<2380]
cand=[]
for r in R:
  im=cv2.imread(S+'/gd/pc/'+r['fn']);x,y,w,h=r['x'],r['y'],r['w'],r['h']
  ox=x-max(0,x-int(w*.6)); oy=y-max(0,y-int(h*.9))
  t=im[oy:oy+h,ox:ox+w];hsv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV)
  wm=((hsv[...,2]>160)&(hsv[...,1]<100)).astype(np.uint8)
  # orange torso mask
  om=cv2.inRange(hsv,(5,120,150),(22,255,255))
  n,lab,st,cen=cv2.connectedComponentsWithStats(wm)
  big=[i for i in range(1,n) if st[i,4]>=0.004*w*h and st[i,3]>=0.15*h]
  if len(big)!=1: continue
  i=big[0];bx,by,bw,bh,ba=st[i]
  if not(0.45<bw/bh<1.0): continue
  if bh>0.6*h or bh<0.18*h: continue
  # must be surrounded by orange
  pad=4;reg=om[max(0,by-pad):by+bh+pad,max(0,bx-pad):bx+bw+pad]
  if reg.mean()/255<0.35: continue
  fill=ba/(bw*bh)
  if fill>0.6: continue
  cand.append(dict(r,fill=float(fill)))
print(len(cand))
json.dump(cand,open(S+'/gd/single.json','w'))
W,H=150,200;cols=12
for k in range(0,len(cand),96):
  ch=cand[k:k+96];rows=(len(ch)+cols-1)//cols
  sh=Image.new('RGB',(cols*W,rows*(H+14)),'white');d=ImageDraw.Draw(sh)
  for j,r in enumerate(ch):
    a=Image.open(S+'/gd/pc/'+r['fn']);a.thumbnail((W,H));xx=(j%cols)*W;yy=(j//cols)*(H+14)
    sh.paste(a,(xx,yy+14));tt=r['t'];d.text((xx,yy),f"{k+j} {int(tt//60)}:{int(tt%60):02d}",fill='black')
  sh.save(S+f'/cs/sg{k//96}.jpg')
