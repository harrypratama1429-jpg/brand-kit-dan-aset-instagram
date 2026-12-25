"""MINI IZZI running evolution: pelan -> stabil -> kencang -> GAS (aura lime). usage: runevo.py BASE OUT [frames]"""
import sys, os, math, subprocess
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PV = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
R = BASE + "/run/"
FLOOR = 1330
# (start, end, pose, height, speed px/frame, cadence rad/frame, line, line2)
SC = [(0, 54, 1, 760, 10, 0.32, [("PELAN.", OFF)], None),
      (54, 102, 2, 760, 18, 0.42, [("STABIL.", OFF)], None),
      (102, 150, 3, 720, 34, 0.55, [("KENCANG.", LIME)], None),
      (150, 230, 4, 640, 70, 0.70, [("GAS!", LIME)], None),
      (230, 315, 4, 560, 90, 0.75, [("LATIHAN", OFF)], [("TETEP ", OFF), ("HARUS.", LIME)])]
N = 315
POSE = {}
def pose(j, h):
    if (j, h) not in POSE:
        im = Image.open(R + f"P{j}.png").convert("RGBA")
        POSE[(j, h)] = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return POSE[(j, h)]
AURA = {}
def aura(j, h):
    if (j, h) not in AURA:
        P = pose(j, h); pad = 80
        a = Image.new("L", (P.width + 2 * pad, P.height + 2 * pad), 0); a.paste(P.split()[3], (pad, pad))
        a = a.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(26))
        L = Image.new("RGBA", a.size, LIME + (0,)); L.putalpha(a.point(lambda v: min(255, int(v * 1.1))))
        AURA[(j, h)] = (L, pad)
    return AURA[(j, h)]

def mk_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.zeros((H, W, 3), np.float32) + np.array(CARBON, np.float32)
    glow = np.exp(-(((x - W / 2) / 520) ** 2 + ((y - 1050) / 420) ** 2))
    base += glow[..., None] * np.array([40, 48, 10], np.float32)
    base[FLOOR:] = base[FLOOR:] * 0.55
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
BG = mk_bg()
rng = np.random.default_rng(4)
STREAKS = [(rng.uniform(0, W), rng.uniform(720, 1620), rng.uniform(80, 420), rng.uniform(0.6, 1.6), rng.random() < 0.45) for _ in range(70)]

def scene_of(f):
    for k, s in enumerate(SC):
        if s[0] <= f < s[1]: return k, s
    return len(SC) - 1, SC[-1]

def frame(f):
    k, (st, en, j, h, v, cad, l1, l2) = scene_of(f); g = f - st
    img = BG.copy(); d = ImageDraw.Draw(img)
    # travelled distance (sum of speeds)
    dist = sum(min(max(f - s[0], 0), s[1] - s[0]) * s[4] for s in SC)
    # floor stripes
    for i in range(-2, 14):
        xx = (i * 110 - dist * 1.0) % (W + 220) - 110
        d.line([(xx, FLOOR + 4), (xx - 60, H)], fill=(45, 45, 45, 255), width=6)
    d.line([(0, FLOOR), (W, FLOOR)], fill=(80, 80, 80, 255), width=4)
    # speed streaks (more with speed)
    n = int(len(STREAKS) * min(1, (v - 8) / 70))
    for (sx, sy, sl, sp, lime) in STREAKS[:n]:
        xx = (sx - dist * sp * 1.4) % (W + 600) - 300
        col = (LIME if lime and v >= 60 else (200, 200, 200)) + (int(90 + 120 * min(1, v / 90)),)
        d.line([(xx, sy), (xx + sl * (v / 60), sy)], fill=col, width=4 if lime else 3)
    # character
    P = pose(j, h)
    s = back_out(g / 8) if g < 12 else 1.0
    bob = abs(math.sin(f * cad)) * (24 if j < 4 else 14)
    cx = W / 2 + (-260 * (1 - ease_out(g / 10)) if k == 3 else 0)
    shake = (rng.normal(0, 6) if j == 4 else 0)
    foot = FLOOR - (60 if j == 4 else 0)
    if j == 4:
        A, pad = aura(j, h)
        pulse = 0.65 + 0.35 * math.sin(f * 0.9)
        A2 = A.copy(); A2.putalpha(A.split()[3].point(lambda x: int(x * pulse)))
        img.alpha_composite(A2, (int(cx - P.width / 2 - pad + shake), int(foot - P.height - bob - pad)))
    P2 = P if s == 1 else P.resize((max(1, int(P.width * s)), max(1, int(P.height * s))), Image.LANCZOS)
    img.alpha_composite(P2, (int(cx - P2.width / 2 + shake), int(foot - P2.height - bob)))
    # dust puffs at feet when bob near 0
    if abs(math.sin(f * cad)) < 0.25 and j < 4:
        for q in range(3):
            r = 14 + q * 8
            d.ellipse([cx - 160 - q * 40 - r, FLOOR - r - 4, cx - 160 - q * 40 + r, FLOOR + r - 4], fill=(120, 120, 120, 90))
    # text
    put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 32), 86, 230, 99, track=4, style="fade")
    put(img, l1, BEB(240 if not l2 else 200), 80, 270, g)
    if l2: put(img, l2, BEB(200), 80, 470, g - 6)
    put(img, [(["01", "02", "03", "04", "04"][k], LIME)], font("Mont800.ttf", 34), 960, 236, 99, style="fade")
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 32), 80, 1500, 99, style="fade", alpha=0.75)
    # flash on scene change
    if k > 0 and g < 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int((140 if k >= 3 else 80) * (1 - g / 3)))))
    if k == 3 and g < 8: img.alpha_composite(Image.new("RGBA", (W, H), LIME + (int(60 * (1 - g / 8)),)))
    if f >= N - 12: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * (f - (N - 12)) / 12),)))
    return img

if PV:
    for f in PV: frame(f).convert("RGB").save(f"{BASE}/pv_{f:04d}.jpg", quality=88)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", OUT], stdin=subprocess.PIPE)
for f in range(N): p.stdin.write(frame(f).convert("RGB").tobytes())
p.stdin.close(); p.wait()
