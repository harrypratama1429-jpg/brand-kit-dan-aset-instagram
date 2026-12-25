import json,cv2,sys,numpy as np,os
from rapidocr_onnxruntime import RapidOCR
from concurrent.futures import ProcessPoolExecutor
S=sys.argv[1]; R=[r for r in json.load(open(S+'/gd/pc.json')) if r['h']>=70]
os.makedirs(S+'/gd/num',exist_ok=True)
def run(chunk):
    o=RapidOCR(); out=[]
    for r in chunk:
        im=cv2.imread(S+'/gd/pc/'+r['fn']); x,y,w,h=r['x'],r['y'],r['w'],r['h']
        ox=x-max(0,x-int(w*.6)); oy=y-max(0,y-int(h*.9))
        t=im[oy:oy+h,ox:ox+w]
        hsv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV)
        wm=((hsv[...,2]>170)&(hsv[...,1]<90)).astype(np.uint8)
        if wm.sum()<25: continue
        ys,xs=np.nonzero(wm)
        x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
        if (y1-y0)<12: continue
        c=255-wm[y0:y1+1,x0:x1+1]*255
        c=cv2.copyMakeBorder(c,8,8,8,8,cv2.BORDER_CONSTANT,value=255)
        c=cv2.resize(c,None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST)
        c=cv2.cvtColor(c,cv2.COLOR_GRAY2BGR)
        res,_=o(c)
        if res:
            txt=' '.join(str(e[1]) for e in res); conf=max(float(e[2]) for e in res)
            out.append((r['fn'],txt,conf))
            if '4' in txt.split(): cv2.imwrite(S+'/gd/num/'+r['fn'],im)
    return out
ch=[R[i::4] for i in range(4)]
allr=[]
with ProcessPoolExecutor(4) as ex:
    for o in ex.map(run,ch): allr+=o
json.dump(allr,open(S+'/gd/ocr5.json','w'))
from collections import Counter
print(len(R),Counter(t for f,t,c in allr if c>0.5).most_common(40))
