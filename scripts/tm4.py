import json,cv2,numpy as np,sys
from PIL import Image,ImageDraw
S=sys.argv[1]
P=json.load(open(S+'/gd/pc.json'))
def digit(r):
  im=cv2.imread(S+'/gd/pc/'+r['fn']);x,y,w,h=r['x'],r['y'],r['w'],r['h']
  ox=x-max(0,x-int(w*.6)); oy=y-max(0,y-int(h*.9))
  t=im[oy:oy+h,ox:ox+w]
  if t.size==0: return None
  hsv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV)
  wm=((hsv[...,2]>150)&(hsv[...,1]<110)).astype(np.uint8)
  om=cv2.inRange(hsv,(4,110,130),(24,255,255))
  n,lab,st,cen=cv2.connectedComponentsWithStats(wm)
  best=None
  for i in range(1,n):
    bx,by,bw,bh,ba=st[i]
    if bh<0.15*h or bh>0.6*h or ba<15: continue
    if not(0.35<bw/bh<1.1): continue
    reg=om[max(0,by-3):by+bh+3,max(0,bx-3):bx+bw+3]
    if reg.mean()/255<0.3: continue
    if best is None or ba>best[4]: best=st[i]
  if best is None: return None
  bx,by,bw,bh,ba=best
  m=(lab[by:by+bh,bx:bx+bw]>0).astype(np.uint8)*255
  m=(lab[by:by+bh,bx:bx+bw]==np.argmax([0]+[1 if (st[i]==best).all() else 0 for i in range(1,n)])).astype(np.uint8)*255
  return cv2.resize(m,(24,32),interpolation=cv2.INTER_AREA).astype(np.float32)/255
T=[]
for fn in ['t13730_409_521.jpg','t23860_549_491.jpg']:
  r=[q for q in P if q['fn']==fn][0];d=digit(r);T.append(d)
  cv2.imwrite(S+'/cs/tpl_'+fn,(cv2.resize(d,(96,128))*255).astype(np.uint8))
sc=[]
for r in P:
  if r['h']<65 or r['t']>2380: continue
  d=digit(r)
  if d is None: continue
  s=max(float(np.sum(d*t)/np.sqrt(np.sum(d*d)*np.sum(t*t)+1e-6)) for t in T)
  sc.append((s,r))
sc.sort(key=lambda z:-z[0])
print(len(sc),[round(s,3) for s,_ in sc[:10]])
json.dump([dict(r,s=s) for s,r in sc[:400]],open(S+'/gd/tm4.json','w'))
W,H=150,200;cols=12
top=sc[:192]
for k in range(0,len(top),96):
  ch=top[k:k+96];rows=(len(ch)+cols-1)//cols
  sh=Image.new('RGB',(cols*W,rows*(H+14)),'white');d=ImageDraw.Draw(sh)
  for j,(s,r) in enumerate(ch):
    a=Image.open(S+'/gd/pc/'+r['fn']);a.thumbnail((W,H));xx=(j%cols)*W;yy=(j//cols)*(H+14)
    sh.paste(a,(xx,yy+14));tt=r['t'];d.text((xx,yy),f"{k+j} {int(tt//60)}:{int(tt%60):02d} {s:.2f}",fill='black')
  sh.save(S+f'/cs/tm{k//96}.jpg')
