import sys, subprocess, json, numpy as np, onnxruntime as ort, cv2
src,out,ss,dur,vf,iw,ih=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5],int(sys.argv[6]),int(sys.argv[7])
CIN="eq=contrast=1.18:brightness=-0.05:saturation=0.9,colorbalance=rs=-0.12:gs=-0.02:bs=0.14:rm=0.04:bm=-0.02:rh=0.10:gh=0.03:bh=-0.10,curves=master='0/0.03 0.2/0.14 0.5/0.5 0.85/0.88 1/0.95',noise=alls=6:allf=t,vignette=PI/4.5"
s=ort.InferenceSession("sr/esr.onnx",providers=["CPUExecutionProvider"])
rd=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",ss,"-t",dur,"-i",src,"-an","-vf",vf+",fps=30","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
wr=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-vf",CIN,"-c:v","libx264","-crf","14","-preset","fast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
n=0;N=iw*ih*3
while True:
    b=rd.stdout.read(N)
    if len(b)<N: break
    f=np.frombuffer(b,np.uint8).reshape(ih,iw,3)
    y=s.run(None,{"input":(f.astype(np.float32).transpose(2,0,1)[None]/255)})[0][0]
    up=cv2.resize((np.clip(y.transpose(1,2,0),0,1)*255).round().astype(np.uint8),(1080,1920),interpolation=cv2.INTER_AREA)
    up=cv2.addWeighted(up,0.85,cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4),0.15,0)
    wr.stdin.write(up.tobytes()); n+=1
wr.stdin.close(); wr.wait(); print(out,"frames",n,flush=True)
