import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, sys.argv[1] + "/tools")
from opp import green_bodies
S = sys.argv[1]; fs = [int(x) for x in sys.argv[3].split(",")]; out = sys.argv[2]
ims = []
for f in fs:
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{0.9 + f / 30:.4f}", "-i", S + "/futsal/f.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    rgb = np.frombuffer(raw, np.uint8).reshape(1024, 576, 3).copy(); im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    for k, gb in enumerate(green_bodies(rgb)):
        x, y, w, h = gb["box"]; d.rectangle([x, y, x + w, y + h], outline=(255, 0, 255), width=2)
        d.rectangle([x, y - 22, x + 22, y - 2], fill="black"); d.text((x + 5, y - 20), str(k), fill="yellow")
    d.rectangle([0, 0, 80, 20], fill="black"); d.text((4, 4), f"f{f}", fill="cyan")
    ims.append(im.crop((0, 300, 576, 1024)))
cols = 6; sh = Image.new("RGB", (cols * 384, ((len(ims) + cols - 1) // cols) * 484), "white")
for i, im in enumerate(ims): sh.paste(im.resize((380, 480)), ((i % cols) * 384, (i // cols) * 484))
sh.save(out, quality=88)
