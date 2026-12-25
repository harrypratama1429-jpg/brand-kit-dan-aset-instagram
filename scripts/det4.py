import subprocess,numpy as np,cv2,sys,json,os
S=sys.argv[1]; V=S+'/gd/match.mp4'; OUT=S+'/gd/pc'
W,H=1920,1080
res=[]
for a,b in [(120,976),(1250,2406)]:
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-i',V,'-t',str(b-a),'-vf','fps=2','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    k=0
    while True:
        buf=p.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        t=a+k/2; k+=1
        f=np.frombuffer(buf,np.uint8).reshape(H,W,3)
        hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
        org=cv2.inRange(hsv,(5,120,150),(22,255,255))
        teal=cv2.inRange(hsv,(70,60,120),(95,255,255))
        org[:330]=0; org[:,:0]=0
        org=cv2.morphologyEx(org,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        org=cv2.dilate(org,np.ones((7,7),np.uint8))
        n,lab,st,cen=cv2.connectedComponentsWithStats(org)
        for i in range(1,n):
            x,y,w,h,ar=st[i]
            if h<55 or ar<1500: continue
            # torso region; check teal above/within
            x0,y0,x1,y1=max(0,x-10),max(0,y-int(h*.6)),min(W,x+w+10),min(H,y+h)
            tf=teal[y0:y1,x0:x1].mean()/255
            if tf>0.06: continue
            cx0,cy0=max(0,x-int(w*.6)),max(0,y-int(h*.9)); cx1,cy1=min(W,x+w+int(w*.6)),min(H,y+int(h*2.2))
            fn=f'{OUT}/t{int(t*10):05d}_{x}_{y}.jpg'
            cv2.imwrite(fn,f[cy0:cy1,cx0:cx1],[cv2.IMWRITE_JPEG_QUALITY,90])
            res.append(dict(t=t,x=int(x),y=int(y),w=int(w),h=int(h),fn=os.path.basename(fn)))
json.dump(res,open(S+'/gd/pc.json','w'))
print(len(res))
