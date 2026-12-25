import sys, subprocess, numpy as np, onnxruntime as ort, cv2
src,out,ss,dur=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
CIN="eq=contrast=1.18:brightness=-0.05:saturation=0.9,colorbalance=rs=-0.12:gs=-0.02:bs=0.14:rm=0.04:bm=-0.02:rh=0.10:gh=0.03:bh=-0.10,curves=master='0/0.03 0.2/0.14 0.5/0.5 0.85/0.88 1/0.95',noise=alls=6:allf=t,vignette=PI/4.5"
so=ort.SessionOptions(); so.intra_op_num_threads=0
s=ort.InferenceSession("sr/esr.onnx",so,providers=["CPUExecutionProvider"])
rd=subprocess.Popen(["ffmpeg","-v","error","-ss",ss,"-t",dur,"-i",src,"-an","-vf","crop=405:720:308:0,fps=30","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
wr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-vf",CIN,"-c:v","libx264","-crf","14","-preset","fast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
n=0
while True:
    b=rd.stdout.read(405*720*3)
    if len(b)<405*720*3: break
    f=np.frombuffer(b,np.uint8).reshape(720,405,3)
    y=s.run(None,{"input":(f.astype(np.float32).transpose(2,0,1)[None]/255)})[0][0]
    up=(np.clip(y.transpose(1,2,0),0,1)*255).round().astype(np.uint8)
    up=cv2.resize(up,(1080,1920),interpolation=cv2.INTER_AREA)
    lan=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    up=cv2.addWeighted(up,0.85,lan,0.15,0)
    wr.stdin.write(up.tobytes()); n+=1
    if n%60==0: print(n,flush=True)
wr.stdin.close(); wr.wait(); print("done",n)
