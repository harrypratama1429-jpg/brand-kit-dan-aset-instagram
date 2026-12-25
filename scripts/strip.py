import subprocess,sys
from PIL import Image,ImageDraw
S=sys.argv[1];P=[float(x) for x in sys.argv[2].split(',')];name=sys.argv[3]
n=8;step=1.0;W,H=320,180
sh=Image.new('RGB',(n*W,len(P)*(H+14)),'white');d=ImageDraw.Draw(sh)
for i,t in enumerate(P):
  raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',S+'/gd/match.mp4','-t',str(n*step),'-vf',f'fps={1/step},scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'])
  for j in range(min(n,len(raw)//(W*H*3))):
    sh.paste(Image.frombuffer('RGB',(W,H),raw[j*W*H*3:(j+1)*W*H*3]),(j*W,i*(H+14)+14))
  d.text((2,i*(H+14)),f'{int(t//60)}:{t%60:04.1f} +1s/frame',fill='black')
sh.save(f'{S}/cs/{name}.jpg')
