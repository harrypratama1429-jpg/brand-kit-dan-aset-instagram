"""Edit AI MINI IZZI run clip with brand overlays. usage: aivid.py IN OUT"""
import sys, os, subprocess
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
IN, OUT = sys.argv[2], sys.argv[3]
sys.path.insert(0, _here); from recolor import recolor
LIME = (178, 90, 255)
VW, VH, VY = 918, 1632, 288
SRC = 300; FREEZE = 45; N = SRC + FREEZE
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-vf", f"fps=30,scale={VW}:{VH}:flags=lanczos,unsharp=5:5:0.6",
                      "-frames:v", str(SRC), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
# (start, end, lines, number)
SC = [(0, 60, [[("PELAN.", OFF)]], "01"),
      (60, 145, [[("STABIL.", OFF)]], "02"),
      (145, 195, [[("KENCANG.", LIME)]], "03"),
      (195, 250, [[("GAS!", LIME)]], "04"),
      (250, N, [[("LATIHAN", OFF)], [("TETEP ", OFF), ("HARUS.", LIME)]], "")]
top = np.zeros((H, 1), np.float32); top[:VY + 260] = 1; 
yy = np.arange(H, dtype=np.float32)[:, None]
TOPF = np.clip(1 - (yy - VY) / 260, 0, 1) * (yy >= VY)   # fade video top into bg
xx = np.arange(VW, dtype=np.float32)[None, :]; yv = np.arange(VH, dtype=np.float32)[:, None]
MK = np.clip(yv / 300, 0, 1) * np.clip(xx / 90, 0, 1) * np.clip((VW - 1 - xx) / 90, 0, 1)
MASK = Image.fromarray((MK ** 1.3 * 255).astype(np.uint8))
last = None
for f in range(N):
    if f < SRC:
        raw = p.stdout.read(VW * VH * 3)
        if len(raw) < VW * VH * 3: raw = None
        if raw: last = recolor(Image.frombytes("RGB", (VW, VH), raw))
    v = last
    if f >= SRC:   # slow push-in on freeze
        z = 1 + 0.04 * ease_out((f - SRC) / FREEZE)
        vv = v.resize((int(VW * z), int(VH * z)), Image.LANCZOS)
        v = vv.crop(((vv.width - VW) // 2, (vv.height - VH) // 2, (vv.width - VW) // 2 + VW, (vv.height - VH) // 2 + VH))
    img = Image.new("RGB", (W, H), CARBON); 
    img.paste(Image.composite(v, Image.new("RGB", (VW, VH), CARBON), MASK), ((W - VW) // 2, VY))
    img = img.convert("RGBA")
    for k, (st, en, lines, num) in enumerate(SC):
        if st <= f < en: break
    g = f - st
    if 195 <= f < 205:   # lime flash on aura burst
        fl = Image.new("RGBA", (W, H), LIME + (int(110 * (1 - (f - 195) / 10)),)); img = Image.alpha_composite(img, fl)
    put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 32), 86, 120, 99, track=4, style="fade")
    if num: put(img, [(num, LIME)], font("Mont800.ttf", 34), 960, 124, 99, style="fade")
    if len(lines) == 1:
        put(img, lines[0], BEB(220), 80, 165, g)
    else:
        put(img, lines[0], BEB(160), 80, 150, g); put(img, lines[1], BEB(160), 80, 300, g - 6)
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 32), 80, 1765, 99, style="fade", alpha=0.75)
    if f >= N - 12:
        k2 = (f - (N - 12)) / 12
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * k2))))
    o.stdin.write(img.convert("RGB").tobytes())
o.stdin.close(); o.wait(); p.wait()
