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
SEG = [(0, 30, 0.5), (30, 55, 1.0), (55, 80, 0.5), (80, 91, 0.35), (91, NS - 1, 0.6)]
TL = []
for a_, b_, sp in SEG:
    n = int(round((b_ - a_) / 24 / sp * 30))
    TL += [a_ + (b_ - a_) * k / n for k in range(n)]
SRCN = len(TL); B = [0]
for a_, b_, sp in SEG: B.append(B[-1] + int(round((b_ - a_) / 24 / sp * 30)))
FREEZE = 105; CTA = 75; N = SRCN + FREEZE + CTA
print("frames", N, B)
SC = [(0, B[1], [[("LAGI MALES", OFF)], [("LATIHAN?", LIME)]], ""), (B[1], B[2], [[("KENCANG.", OFF)]], "01"),
      (B[2], B[3], [[("TERBANG.", OFF)]], "02"), (B[3], B[4], [[("TEMBUS.", OFF)]], "03"), (B[4], SRCN, [[("GAS!", LIME)]], "04"),
      (SRCN, N, [[("LATIHAN", OFF)], [("TETEP ", OFF), ("HARUS.", LIME)]], "")]
_fc = {}
def sframe(i):
    if i not in _fc: _fc[i] = np.asarray(Image.open(f"{D}/fr/{i + 1:04d}.png").convert("RGB"), np.float32)
    if len(_fc) > 6: _fc.pop(next(iter(_fc)))
    return _fc[i]
ry = np.arange(RH, dtype=np.float32)[:, None]
FE = (np.clip(ry / 120, 0, 1) * np.clip((RH - 1 - ry) / 160, 0, 1))[..., None]
if not PV:
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in (PV or range(N)):
    sf = TL[min(f, SRCN - 1)] if f < SRCN else NS - 1
    i0 = int(sf); i1 = min(i0 + 1, NS - 1); w = sf - i0
    src = Image.fromarray((sframe(i0) * (1 - w) + sframe(i1) * w).astype(np.uint8)) if False else Image.fromarray(sframe(i0).astype(np.uint8))
    si = i0
    cx = float(np.clip(xs[si], CWD / 2 + 35, 1280 - 165 - CWD / 2))   # keep KlingAI mark (x>1120) & AI mark out
    x0 = int(cx - CWD / 2)
    crop = src.crop((x0, 0, x0 + CWD, 720)).resize((RW, RH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    if f >= SRCN:
        z = 1 + 0.07 * ease_out(min(1, (f - SRCN) / (FREEZE + CTA)))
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
    if B[4] <= f < B[4] + 10: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), LIME + (int(120 * (1 - (f - B[4]) / 10)),)))
    if B[3] <= f < B[3] + 6: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - B[3]) / 6)))))
    if f < B[1]: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    if f >= SRCN + FREEZE:
        gc = f - (SRCN + FREEZE)
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (10, 8, 14, int(200 * min(1, gc / 8)))))
        put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 32), 86, 120, 99, track=4, style="fade")
        put(img, [("LU DI FASE", OFF)], BEB(170), 80, 560, gc); put(img, [("MANA?", LIME)], BEB(170), 80, 710, gc - 4)
        for k, (n_, t_) in enumerate([("1", "KENCANG"), ("2", "TERBANG"), ("3", "TEMBUS"), ("4", "GAS!")]):
            put(img, [(n_ + "  ", LIME), (t_, OFF)], BEB(90), 80, 920 + k * 105, gc - 8 - 3 * k)
        put(img, [("Komen angkanya di bawah.", OFF)], font("Mont600.ttf", 40), 80, 1380, gc - 22, style="fade")
        put(img, [("Follow ", OFF), ("@izzi_zean", LIME)], font("Mont800.ttf", 44), 80, 1450, gc - 26, style="fade")
        if f >= N - 10: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (f - (N - 10)) / 10))))
        if PV: img.convert("RGB").resize((360, 640)).save(f"{D}/pv_{f}.jpg")
        else: o.stdin.write(img.convert("RGB").tobytes())
        continue
    put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 32), 86, 120, 99, track=4, style="fade")
    if num: put(img, [(num, LIME)], font("Mont800.ttf", 34), 960, 124, 99, style="fade")
    if len(lines) == 1: put(img, lines[0], BEB(220), 80, 165, g)
    else: put(img, lines[0], BEB(150), 80, 158, g); put(img, lines[1], BEB(150), 80, 290, g - 6)
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 32), 80, 1500, 99, style="fade", alpha=0.75)
    if False: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (f - (N - 12)) / 12))))
    if PV: img.convert("RGB").resize((360, 640)).save(f"{D}/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
