import onnxruntime as o, numpy as np, glob, os
from PIL import Image
s=o.InferenceSession('esr/m.onnx')
def up(rgb):
    x=np.asarray(rgb).astype(np.float32).transpose(2,0,1)[None]/255
    y=s.run(None,{'input':x})[0][0].transpose(1,2,0)
    return Image.fromarray((np.clip(y,0,1)*255).round().astype(np.uint8))
for f in sorted(glob.glob('masc/e_*.png'))+['masc/m_wow.png','masc/m_yes.png','masc/m_wink.png','masc/m_cool.png']:
    im=Image.open(f).convert('RGBA'); a=im.split()[3]
    bg=Image.new('RGB',im.size,(255,255,255)); bg.paste(im,mask=a)
    u=up(bg); A=a.resize(u.size,Image.LANCZOS)
    u.putalpha(A); u.save('mascX/'+os.path.basename(f)); print(f,u.size)
