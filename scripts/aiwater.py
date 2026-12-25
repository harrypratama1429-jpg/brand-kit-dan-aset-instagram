"""Vertical tracking edit of landscape AI MINI IZZI water-run clip. usage: aiwater.py BASE DIR OUT [preview]"""
import sys, os, subprocess, json
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LIME = (178, 90, 255)
D, OUT = sys.argv[2], sys.argv[3]
PV = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
tr = json.load(open(f"{D}/track.json")); NS = len(tr)
xs = np.array([t[0] if t else np.nan for t in tr]); idx = np.arange(NS)
xs = np.interp(idx, idx[~np.isnan(xs)], xs[~np.isnan(xs)])
from scipy.ndimage import median_filter, gaussian_filter1d
xs = gaussian_filter1d(median_filter(xs, 15, mode="nearest"), 10, mode="nearest") - 10
RW, RH, RY = 1080, 960, 450
CWD = int(720 * RW / RH)
SRCN = int(NS / 24 * 30); FREEZE = 55; N = SRCN + FREEZE
SC = [(0, 69, [[("KENCANG.", OFF)]], "01"), (69, 114, [[("TERBANG.", OFF)]], "02"), (114, SRCN, [[("GAS!", LIME)]], "03"),
      (SRCN, N, [[("LATIHAN", OFF)], [("TETEP ", OFF), ("HARUS.", LIME)]], "")]
ry = np.arange(RH, dtype=np.float32)[:, None]
FE = (np.clip(ry / 120, 0, 1) * np.clip((RH - 1 - ry) / 160, 0, 1))[..., None]
if not PV:
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in (PV or range(N)):
    si = min(int(min(f, SRCN - 1) * 24 / 30), NS - 1)
    src = Image.open(f"{D}/fr/{si + 1:04d}.png").convert("RGB")
    cx = float(np.clip(xs[si], CWD / 2 + 35, 1280 - 165 - CWD / 2))   # keep KlingAI mark (x>1120) & AI mark out
    x0 = int(cx - CWD / 2)
    crop = src.crop((x0, 0, x0 + CWD, 720)).resize((RW, RH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    if f >= SRCN:
        z = 1 + 0.05 * ease_out((f - SRCN) / FREEZE)
        cc = crop.resize((int(RW * z), int(RH * z)), Image.LANCZOS)
        crop = cc.crop(((cc.width - RW) // 2, (cc.height - RH) // 2, (cc.width - RW) // 2 + RW, (cc.height - RH) // 2 + RH))
    bg = src.crop((200, 0, 1100, 720)).resize((W, int(W * 720 / 900))).resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    b = np.asarray(bg, np.float32) * 0.25 + np.array(CARBON, np.float32) * 0.75
    reg = b[RY:RY + RH]; c = np.asarray(crop, np.float32)
    b[RY:RY + RH] = reg * (1 - FE) + c * FE
    img = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert("RGBA")
    for st, en, lines, num in SC:
        if st <= f < en: break
    g = f - st
    if 114 <= f < 124: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), LIME + (int(120 * (1 - (f - 114) / 10)),)))
    put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 32), 86, 120, 99, track=4, style="fade")
    if num: put(img, [(num, LIME)], font("Mont800.ttf", 34), 960, 124, 99, style="fade")
    if len(lines) == 1: put(img, lines[0], BEB(220), 80, 165, g)
    else: put(img, lines[0], BEB(150), 80, 158, g); put(img, lines[1], BEB(150), 80, 290, g - 6)
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 32), 80, 1500, 99, style="fade", alpha=0.75)
    if f >= N - 12: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (f - (N - 12)) / 12))))
    if PV: img.convert("RGB").resize((360, 640)).save(f"{D}/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
