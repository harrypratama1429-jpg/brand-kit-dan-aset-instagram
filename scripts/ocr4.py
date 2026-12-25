import json,cv2,sys
from rapidocr_onnxruntime import RapidOCR
from concurrent.futures import ProcessPoolExecutor
S=sys.argv[1]; R=json.load(open(S+'/gd/pc.json'))
def run(chunk):
    o=RapidOCR(); out=[]
    for r in chunk:
        im=cv2.imread(S+'/gd/pc/'+r['fn'])
        im=cv2.resize(im,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
        res,_=o(im)
        txt=[(t,float(c)) for b,t,c in (res or [])]
        out.append((r['fn'],txt))
    return out
R=[r for r in R if r['h']>=60]
print(len(R),flush=True)
ch=[R[i::4] for i in range(4)]
allr=[]
with ProcessPoolExecutor(4) as ex:
    for o in ex.map(run,ch): allr+=o
json.dump(allr,open(S+'/gd/ocr.json','w'))
