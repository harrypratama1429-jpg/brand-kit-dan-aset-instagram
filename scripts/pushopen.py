"""Push Day opener: x-ray style anatomy (front + back), muscles light up. Brand kit V1.1."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
_g2 = open(os.path.join(_here, "greene2.py")).read()
exec(_g2[_g2.index("M38 = "):_g2.index("# ---- split-screen panels")])   # tw, putc, BG, fonts
D = BASE + "/pushop/"; os.makedirs(D, exist_ok=True)
GRAPHITE = (41, 41, 41)
KICK = lambda img, txt, g, y=150: put(img, [(txt, LIME)], font("Mont800.ttf", 34), 94, y, g, track=4, style="rise")
SS = 2  # supersample

def P(pts, cx, cy, s, mirror=False):
    return [((cx + (-x if mirror else x) * s) * SS, (cy + y * s) * SS) for x, y in pts]

TORSO = [(-40, 135), (40, 135), (118, 158), (132, 200), (108, 330), (82, 430), (94, 520), (-94, 520), (-82, 430), (-108, 330), (-132, 200), (-118, 158)]
LIMBS = [((136, 182), (152, 330), 46), ((152, 336), (164, 470), 36), ((52, 532), (60, 740), 66), ((60, 748), (62, 930), 48)]
PEC = [(-6, 172), (-100, 178), (-118, 214), (-96, 266), (-8, 262)]

def capsule(d, a, b, w, cx, cy, s, mirror, **kw):
    (x1, y1), (x2, y2) = a, b
    if mirror: x1, x2 = -x1, -x2
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang) * w / 2, math.cos(ang) * w / 2
    pts = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]
    d.polygon(P(pts, cx, cy, s), **kw)
    for (x, y) in ((x1, y1), (x2, y2)):
        r = w / 2 * s * SS; X, Y = (cx + x * s) * SS, (cy + y * s) * SS
        d.ellipse([X - r, Y - r, X + r, Y + r], **kw)

def body(d, cx, cy, s, back, fill, outline, width):
    kw = dict(fill=fill, outline=outline, width=width)
    for m in (False, True):
        for a, b, w in LIMBS: capsule(d, a, b, w, cx, cy, s, m, **kw)
    d.polygon(P(TORSO, cx, cy, s), **kw)
    d.rectangle([(cx - 18 * s) * SS, (cy + 100 * s) * SS, (cx + 18 * s) * SS, (cy + 140 * s) * SS], **kw)
    r = 46 * s * SS; d.ellipse([cx * SS - r, (cy + 58 * s) * SS - r, cx * SS + r, (cy + 58 * s) * SS + r], **kw)
    ln = outline
    if back:
        d.line([(cx * SS, (cy + 140 * s) * SS), (cx * SS, (cy + 500 * s) * SS)], fill=ln, width=width)
        for m in (-1, 1):
            d.line([((cx + m * 30 * s) * SS, (cy + 190 * s) * SS), ((cx + m * 80 * s) * SS, (cy + 300 * s) * SS)], fill=ln, width=width)
    else:
        d.line([(cx * SS, (cy + 170 * s) * SS), (cx * SS, (cy + 400 * s) * SS)], fill=ln, width=width)
        for k in range(3):
            yy = cy + (300 + k * 45) * s
            d.line([((cx - 40 * s) * SS, yy * SS), ((cx + 40 * s) * SS, yy * SS)], fill=ln, width=width)

def muscles(d, cx, cy, s, back, which, col):
    if which == "dada" and not back:
        for m in (False, True): d.polygon(P(PEC, cx, cy, s, m), fill=col)
    if which == "bahu":
        for m in (-1, 1):
            X, Y = (cx + m * 128 * s) * SS, (cy + 192 * s) * SS
            d.ellipse([X - 34 * s * SS, Y - 42 * s * SS, X + 34 * s * SS, Y + 42 * s * SS], fill=col)
    if which == "trisep" and back:
        for m in (-1, 1):
            X, Y = (cx + m * 146 * s) * SS, (cy + 262 * s) * SS
            d.ellipse([X - 22 * s * SS, Y - 62 * s * SS, X + 22 * s * SS, Y + 62 * s * SS], fill=col)

FIG = [(345, 640, False, "DEPAN"), (735, 640, True, "BELAKANG")]
S_ = 0.86
def figures(img, g, levels):
    """levels: dict muscle -> 0..1 intensity."""
    draw_k = ease_out(g / 18)
    base = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
    for cx, cy, back, _ in FIG:
        body(d, cx, cy, S_, back, (255, 255, 255, int(16 * draw_k)), (235, 235, 235, int(220 * draw_k)), 3 * SS)
    mus = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); dm = ImageDraw.Draw(mus)
    for name, lv in levels.items():
        if lv <= 0: continue
        for cx, cy, back, _ in FIG:
            muscles(dm, cx, cy, S_, back, name, LIME + (int(235 * lv),))
    base = base.resize((W, H), Image.LANCZOS); mus = mus.resize((W, H), Image.LANCZOS)
    glow = base.filter(ImageFilter.GaussianBlur(6)); img.alpha_composite(glow); img.alpha_composite(base)
    img.alpha_composite(mus.filter(ImageFilter.GaussianBlur(14))); img.alpha_composite(mus)
    # floor reflection line + labels
    ImageDraw.Draw(img).line([(80, 1480), (1000, 1480)], fill=(60, 60, 60, int(255 * draw_k)), width=2)
    for cx, cy, back, lab in FIG:
        putc(img, [(lab, STEEL)], M800(24), cx, 1495, g - 10, track=5, style="fade")

ROWS = [("dada", "DADA", "Incline Bench Press · Cable Fly", 45),
        ("bahu", "BAHU", "Lateral Raise · Shoulder Press", 100),
        ("trisep", "TRISEP", "Cable Pushdown", 155)]
N = 240

def frame(f):
    img = BG.copy()
    levels = {}
    for key, _, _, st in ROWS:
        if f >= st:
            on = ease_out((f - st) / 8)
            pulse = 1.0 if f >= 205 else (0.85 + 0.15 * math.sin((f - st) / 3)) if f < st + 50 else 0.55
            levels[key] = on * (pulse if f < 205 else 1.0)
    figures(img, f, levels)
    KICK(img, "FIT AT 40 · DAILY GRIND", f - 2, 140)
    put(img, [("PUSH", LIME), (" DAY.", OFF)], BEB(150), 86, 180, f - 3)
    if f < 205:
        put(img, [("5 gerakan. 3 otot. Semua gerakan mendorong.", STEEL)], M34, 94, 335, f - 12, style="rise")
    else:
        put(img, [("Dorong beban menjauh dari badan.", OFF)], M38, 94, 335, f - 205, style="rise")
    for j, (key, lab, ex, st) in enumerate(ROWS):
        y = 410 + j * 72; g = f - st
        if g < 0: continue
        k = ease_out(g / 8)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([86, y, 994, y + 60], radius=30, fill=GRAPHITE + (int(235 * k),), outline=(LIME if g < 50 and f < 205 else (70, 70, 70)) + (int(255 * k),), width=2)
        d.ellipse([108, y + 22, 124, y + 38], fill=LIME + (int(255 * k),))
        img.alpha_composite(lay)
        put(img, [(lab, LIME)], BEB(44), 140, y + 8, g)
        put(img, [(ex, OFF)], font("Mont600.ttf", 32), 300, y + 14, g - 2, style="fade")
    WM(img)
    return img

if PREVIEW:
    for f in map(int, sys.argv[3].split(",")): finish(frame(f), f).save(f"{D}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(finish(frame(f), f).tobytes())
    p.stdin.close(); p.wait()
