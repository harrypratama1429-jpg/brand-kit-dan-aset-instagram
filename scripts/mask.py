import sys
from rembg import remove, new_session
from PIL import Image
s=new_session("u2net_human_seg")
for n in sys.argv[1:]:
    im=Image.open(n).convert("RGB")
    m=remove(im,session=s,only_mask=True)
    m.save(n.replace(".png","_mask.png")); print(n,im.size)
