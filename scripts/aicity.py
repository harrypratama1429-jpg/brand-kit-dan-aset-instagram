"""MINI IZZI AI run clip on parallax anime city. usage: aicity.py BASE FRAMESDIR OUT [preview frames]"""
import sys, os, subprocess, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
sys.path.insert(0, _here); from recolor import recolor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LIME = (178, 90, 255)
D, OUT = sys.argv[2], sys.argv[3]
PV = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
SRC, FREEZE = 300, 45; N = SRC + FREEZE
GROUND = 1560
rng = np.random.default_rng(7)
# ---- sky
yy = np.arange(H, dtype=np.float32)[:, None]
def lerp(a, b, t): return np.array(a, np.float32) * (1 - t) + np.array(b, np.float32) * t
stops = [(0, (22, 12, 44)), (700, (70, 30, 100)), (1150, (170, 70, 140)), (1420, (255, 140, 90)), (H, (255, 170, 110))]
sky = np.zeros((H, W, 3), np.float32)
for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
    m = (yy >= y0) & (yy < y1); t = np.clip((yy - y0) / (y1 - y0), 0, 1)
    sky = np.where(m[..., None], lerp(c0, c1, t[..., None])[:, :, :] * np.ones((1, W, 1)), sky)
xg = np.arange(W, dtype=np.float32)[None, :]
sun = np.exp(-(((xg - 700) ** 2 + (yy - 1250) ** 2) / (2 * 170 ** 2)))
sky += sun[..., None] * np.array([90, 60, 30])
disc = ((xg - 700) ** 2 + (yy - 1250) ** 2) < 150 ** 2
sky[disc] = sky[disc] * 0.3 + np.array([255, 210, 150]) * 0.7
SKY = Image.fromarray(sky.clip(0, 255).astype(np.uint8)).convert("RGBA")
cl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
for _ in range(9):
    cx, cy = rng.uniform(-100, W + 100), rng.uniform(450, 1000); w = rng.uniform(220, 480)
    for k in range(5):
        cd.ellipse([cx + k * w / 5 - w / 4, cy - rng.uniform(20, 50), cx + k * w / 5 + w / 4, cy + 30], fill=(255, 170, 200, 60))
SKY = Image.alpha_composite(SKY, cl.filter(ImageFilter.GaussianBlur(14)))
STARS = [(rng.uniform(0, W), rng.uniform(0, 600), rng.uniform(1, 3)) for _ in range(60)]
for x, y, r in STARS: ImageDraw.Draw(SKY).ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 255, 140))
# ---- building strips (tile width TW)
TW = 2400
def strip(base_y, hmin, hmax, wmin, wmax, col, win, wprob, roof, seed):
    r = np.random.default_rng(seed)
    im = Image.new("RGBA", (TW, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0
    while x < TW:
        w = int(r.uniform(wmin, wmax)); h = int(r.uniform(hmin, hmax)); top = base_y - h
        if r.random() < 0.3:   # pagoda-ish curved roof house
            d.rectangle([x, top + 40, x + w, base_y], fill=col)
            d.polygon([(x - 25, top + 50), (x + w / 2, top - 10), (x + w + 25, top + 50)], fill=col)
            d.line([(x - 25, top + 50), (x + w + 25, top + 50)], fill=tuple(min(255, c + 25) for c in col[:3]) + (255,), width=4)
        else:
            d.rectangle([x, top, x + w, base_y], fill=col)
            if roof and r.random() < 0.5:
                tx = x + r.uniform(10, w - 50); d.rectangle([tx, top - 40, tx + 36, top], fill=col); d.ellipse([tx - 4, top - 52, tx + 40, top - 30], fill=col)
            if roof and r.random() < 0.3:
                ax = x + r.uniform(10, w - 10); d.line([(ax, top), (ax, top - 90)], fill=col, width=4)
        if win:
            for wy in range(top + 60, base_y - 30, 46):
                for wx in range(x + 16, x + w - 26, 34):
                    if r.random() < wprob: d.rectangle([wx, wy, wx + 14, wy + 20], fill=win)
        x += w + int(r.uniform(4, 30))
    return im
FAR = strip(1400, 250, 650, 90, 200, (110, 55, 125, 255), (230, 150, 170, 255), 0.12, True, 1)
MID = strip(1480, 200, 520, 140, 260, (62, 32, 82, 255), (255, 200, 110, 255), 0.3, True, 2)
NEAR = strip(GROUND, 120, 340, 220, 380, (34, 20, 48, 255), (255, 190, 90, 255), 0.22, True, 3)
haze = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(haze)
for y in range(1150, 1450): hd.line([(0, y), (W, y)], fill=(255, 150, 160, int(70 * math.sin((y - 1150) / 300 * math.pi))))
def ground(off):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rectangle([0, GROUND, W, H], fill=(28, 18, 38, 255)); d.line([(0, GROUND), (W, GROUND)], fill=(120, 70, 140, 255), width=5)
    for i in range(-1, 8):
        x = (i * 180 - off) % (W + 180) - 180; d.polygon([(x, GROUND + 70), (x + 100, GROUND + 70), (x + 80, GROUND + 90), (x - 20, GROUND + 90)], fill=(80, 50, 100, 255))
    return g
def tile(im, off):
    off = int(off) % TW; out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im.crop((off, 0, min(off + W, TW), H)), (0, 0))
    if off + W > TW: out.paste(im.crop((0, 0, off + W - TW, H)), (TW - off, 0))
    return out
# speed per source frame (px/frame for near layer)
def spd(f):
    if f < 60: return 6
    if f < 145: return 6 + (f - 60) / 85 * 12
    if f < 195: return 18 + (f - 145) / 50 * 20
    if f < SRC: return 48
    return 48 * max(0, 1 - (f - SRC) / 20)
DIST = np.cumsum([spd(f) for f in range(N)])
# ---- character placement
CH = 1060; CW = int(720 * CH / 1280); CX = (W - CW) // 2; CY = int(GROUND + 12 - 0.855 * CH)  # shadow ~0.87*CH
ex = np.arange(CW, dtype=np.float32)[None, :]; ey = np.arange(CH, dtype=np.float32)[:, None]
EDGE = np.clip(ex / 120, 0, 1) * np.clip((CW - 1 - ex) / 120, 0, 1) * np.clip(ey / 150, 0, 1) * np.clip((CH - 1 - ey) / 150, 0, 1)
BASE_BG = np.array([26, 28, 33], np.float32)
def char_layers(i):
    fr = recolor(Image.open(f"{D}/fr/{i:04d}.png").convert("RGB")).resize((CW, CH), Image.LANCZOS)
    m = Image.open(f"{D}/mk/{i:04d}.png").convert("L").resize((CW, CH), Image.LANCZOS)
    a = np.asarray(fr, np.float32); mk = (np.asarray(m, np.float32) / 255)
    mk = np.clip((mk - 0.15) / 0.6, 0, 1)
    eff = np.clip(a - BASE_BG - 30, 0, 255) * 1.25 * ((1 - mk) * EDGE)[..., None]
    return a, mk, eff
SC = [(0, 60, [[("PELAN.", OFF)]], "01"), (60, 145, [[("STABIL.", OFF)]], "02"), (145, 195, [[("KENCANG.", LIME)]], "03"),
      (195, 250, [[("GAS!", LIME)]], "04"), (250, N, [[("LATIHAN", OFF)], [("TETEP ", OFF), ("HARUS.", LIME)]], "")]
TOPG = np.clip(1 - yy / 620, 0, 1)[..., None] * 0.55
if not PV:
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
cache = {}
for f in (PV or range(N)):
    dist = DIST[f]
    bg = SKY.copy()
    bg = Image.alpha_composite(bg, tile(FAR, dist * 0.15)); bg = Image.alpha_composite(bg, haze)
    mid = tile(MID, dist * 0.4)
    if spd(f) > 30: mid = mid.filter(ImageFilter.BoxBlur(3))
    bg = Image.alpha_composite(bg, mid)
    near = tile(NEAR, dist * 1.0)
    if spd(f) > 30: near = near.filter(ImageFilter.BoxBlur(5))
    bg = Image.alpha_composite(bg, near); bg = Image.alpha_composite(bg, ground(dist * 1.6))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([W / 2 - 190, GROUND - 6, W / 2 + 190, GROUND + 34], fill=(0, 0, 0, 150))
    bg = Image.alpha_composite(bg, sh.filter(ImageFilter.GaussianBlur(10)))
    b = np.asarray(bg.convert("RGB"), np.float32)
    b = b * (1 - TOPG) + np.array(CARBON, np.float32) * TOPG
    i = min(f, SRC - 1) + 1
    a, mk, eff = char_layers(i)
    z = 1 + (0.04 * ease_out((f - SRC) / FREEZE) if f >= SRC else 0)
    reg = b[CY:CY + CH, CX:CX + CW]
    reg = 255 - (255 - reg) * (1 - eff / 255)          # screen effects
    # contact shadow
    reg = reg * (1 - mk[..., None]) + a * mk[..., None]
    b[CY:CY + CH, CX:CX + CW] = reg
    img = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert("RGBA")
    if z > 1:
        zz = img.resize((int(W * z), int(H * z)), Image.LANCZOS); img = zz.crop(((zz.width - W) // 2, (zz.height - H) // 2, (zz.width - W) // 2 + W, (zz.height - H) // 2 + H))
    for k, (st, en, lines, num) in enumerate(SC):
        if st <= f < en: break
    g = f - st
    if 195 <= f < 205: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), LIME + (int(110 * (1 - (f - 195) / 10)),)))
    put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 32), 86, 120, 99, track=4, style="fade")
    if num: put(img, [(num, LIME)], font("Mont800.ttf", 34), 960, 124, 99, style="fade")
    if len(lines) == 1: put(img, lines[0], BEB(220), 80, 165, g)
    else: put(img, lines[0], BEB(170), 80, 160, g); put(img, lines[1], BEB(170), 80, 320, g - 6)
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 32), 80, 1765, 99, style="fade", alpha=0.75)
    if f >= N - 12: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (f - (N - 12)) / 12))))
    if PV: img.convert("RGB").resize((360, 640)).save(f"{os.path.dirname(OUT)}/pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
