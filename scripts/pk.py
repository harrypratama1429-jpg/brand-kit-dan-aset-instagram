import subprocess,sys
from PIL import Image,ImageDraw
S=sys.argv[1];P=[float(x) for x in sys.argv[2].split(',')];name=sys.argv[3]
offs=[-4,-2,0,2]
W,H=400,225
sh=Image.new('RGB',(len(offs)*W,len(P)*(H+16)),'white');d=ImageDraw.Draw(sh)
for i,t in enumerate(P):
  for j,o in enumerate(offs):
    fn=f'{S}/gd/pk/{t+o:.1f}.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t+o),'-i',S+'/gd/match.mp4','-frames:v','1','-vf',f'scale={W}:{H}',fn])
    sh.paste(Image.open(fn),(j*W,i*(H+16)+16))
  d.text((2,i*(H+16)+2),f'{int(t//60)}:{t%60:04.1f}  (-4,-2,0,+2)',fill='black')
sh.save(f'{S}/cs/{name}.jpg')
