"""Push Day opener v2: one animated illustration per exercise (x-ray line style), working muscle in lime."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
_g2 = open(os.path.join(_here, "greene2.py")).read()
exec(_g2[_g2.index("M38 = "):_g2.index("# ---- split-screen panels")])
D = BASE + "/pushop/"; os.makedirs(D, exist_ok=True)
GRAPHITE = (41, 41, 41)
SS = 2
OX, OY, SC = 40, 470, 1.0          # panel local 1000x900 -> canvas
def T(p): return ((OX + p[0] * SC) * SS, (OY + p[1] * SC) * SS)

# ---------- primitives ----------
def capsule(d, a, b, w, fill, outline, width):
    (x1, y1), (x2, y2) = a, b
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang) * w / 2, math.cos(ang) * w / 2
    d.polygon([T((x1 + nx, y1 + ny)), T((x2 + nx, y2 + ny)), T((x2 - nx, y2 - ny)), T((x1 - nx, y1 - ny))], fill=fill)
    for (x, y) in (a, b):
        X, Y = T((x, y)); r = w / 2 * SC * SS
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=fill)
    if outline:
        d.line([T((x1 + nx, y1 + ny)), T((x2 + nx, y2 + ny))], fill=outline, width=width)
        d.line([T((x1 - nx, y1 - ny)), T((x2 - nx, y2 - ny))], fill=outline, width=width)
        for (x, y), a0 in (((x1, y1), ang + math.pi / 2), ((x2, y2), ang - math.pi / 2)):
            X, Y = T((x, y)); r = w / 2 * SC * SS
            d.arc([X - r, Y - r, X + r, Y + r], math.degrees(a0), math.degrees(a0) + 180, fill=outline, width=width)

def circle(d, c, r, fill=None, outline=None, width=0):
    X, Y = T(c); r *= SC * SS
    d.ellipse([X - r, Y - r, X + r, Y + r], fill=fill, outline=outline, width=width)

def line(d, a, b, col, w): d.line([T(a), T(b)], fill=col, width=int(w * SS))
def poly(d, pts, **kw): d.polygon([T(p) for p in pts], **kw)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def add(a, b, k=1): return (a[0] + b[0] * k, a[1] + b[1] * k)

def ik(S, H, L1, L2, pick):
    dx, dy = H[0] - S[0], H[1] - S[1]; dd = max(min(math.hypot(dx, dy), L1 + L2 - 2), abs(L1 - L2) + 2)
    th = math.atan2(dy, dx); a = math.acos((L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd))
    E = [(S[0] + L1 * math.cos(th + s * a), S[1] + L1 * math.sin(th + s * a)) for s in (1, -1)]
    return max(E, key=pick)

UA, FA, TH, SH = 140, 130, 175, 170
BODY = dict(fill=(255, 255, 255, 18), outline=(235, 235, 235, 230), width=3 * SS)
DIM = dict(fill=(255, 255, 255, 8), outline=(150, 150, 150, 150), width=2 * SS)
EQ = (120, 120, 120, 255); EQ2 = (85, 85, 85, 255)
def limb(d, pts, ws, st): [capsule(d, pts[i], pts[i + 1], ws[i], **st) for i in range(len(pts) - 1)]

# ---------- exercises: each returns (body_draw, muscle_draw) on given phase p (0 = start, 1 = contracted) ----------
def ex_incline(d, m, p, lv):
    u = (-math.cos(math.radians(35)), -math.sin(math.radians(35))); n = (-u[1], u[0])  # n points down-left? fix below
    if n[1] < 0: n = (-n[0], -n[1])  # n = toward bench (down)
    Hp = (540, 590); S = add(Hp, u, 235)
    # bench
    capsule(d, add(add(S, u, 40), n, 68), add(add(Hp, u, -10), n, 68), 34, (90, 90, 90, 255), None, 0)
    capsule(d, (520, 668), (690, 668), 34, (90, 90, 90, 255), None, 0)
    line(d, (600, 685), (600, 800), EQ2, 10); line(d, (380, 610), (330, 800), EQ2, 10); line(d, (260, 805), (760, 805), EQ2, 8)
    # far leg/arm dim
    K = (700, 590); Fo = (730, 780)
    limb(d, [Hp, (690, 600), (715, 785)], [62, 48], DIM)
    capsule(d, add(S, u, -25), Hp, 112, **BODY)
    head = add(add(S, u, 78), n, -10); capsule(d, S, add(S, u, 40), 40, **BODY); circle(d, head, 44, **BODY)
    limb(d, [Hp, K, Fo], [64, 48], BODY)
    Hb, Ht = (415, 392), (372, 190); Hn = lerp(Hb, Ht, p)
    E = ik(S, Hn, UA, FA, lambda e: e[0] + e[1])
    limb(d, [S, E, Hn], [44, 36], BODY)
    # barbell plate (side view)
    circle(d, Hn, 60, fill=(60, 60, 60, 235), outline=(170, 170, 170, 255), width=4 * SS); circle(d, Hn, 18, fill=(150, 150, 150, 255))
    # muscles
    cA, cB = add(add(S, u, -18), n, -30), add(add(S, u, -95), n, -38)
    capsule(m, cA, cB, 46, LIME + (int(235 * lv),), None, 0)
    circle(m, S, 26, fill=LIME + (int(200 * lv),))
    capsule(m, lerp(S, E, .25), lerp(S, E, .85), 26, LIME + (int(150 * lv),), None, 0)

def front_body(d, cx=500, sh_y=330, hip_y=565, seated=False):
    Sl, Sr = (cx - 108, sh_y), (cx + 108, sh_y); Hl, Hr = (cx - 72, hip_y), (cx + 72, hip_y)
    if seated:
        limb(d, [Hl, (cx - 92, hip_y + 95), (cx - 100, hip_y + 270)], [70, 48], BODY)
        limb(d, [Hr, (cx + 92, hip_y + 95), (cx + 100, hip_y + 270)], [70, 48], BODY)
    else:
        limb(d, [Hl, (cx - 82, hip_y + TH), (cx - 88, hip_y + TH + SH)], [64, 48], BODY)
        limb(d, [Hr, (cx + 82, hip_y + TH), (cx + 88, hip_y + TH + SH)], [64, 48], BODY)
    poly(d, [(cx - 40, sh_y - 22), (cx + 40, sh_y - 22), (cx + 122, sh_y - 4), (cx + 112, sh_y + 110), (cx + 86, hip_y - 20), (cx + 92, hip_y + 30),
             (cx - 92, hip_y + 30), (cx - 86, hip_y - 20), (cx - 112, sh_y + 110), (cx - 122, sh_y - 4)], **BODY)
    capsule(d, (cx, sh_y - 30), (cx, sh_y - 60), 40, **BODY); circle(d, (cx, sh_y - 100), 46, **BODY)
    line(d, (cx, sh_y + 40), (cx, sh_y + 200), (200, 200, 200, 170), 2)
    return Sl, Sr

def pecs(m, cx, sh_y, a):
    for s in (-1, 1):
        poly(m, [(cx + s * 6, sh_y + 4), (cx + s * 100, sh_y + 8), (cx + s * 116, sh_y + 46), (cx + s * 92, sh_y + 104), (cx + s * 8, sh_y + 100)], fill=LIME + (a,))

def ex_fly(d, m, p, lv):
    for x in (60, 880):
        d.rectangle([T((x, 70)), T((x + 60, 880))], fill=(40, 40, 40, 255), outline=EQ)
    P_l, P_r = (150, 260), (850, 260)
    circle(d, P_l, 16, fill=EQ); circle(d, P_r, 16, fill=EQ)
    Sl, Sr = front_body(d)
    Hl = lerp((175, 330), (468, 500), p); Hr = (1000 - Hl[0], Hl[1])
    line(d, P_l, Hl, (200, 200, 200, 220), 3); line(d, P_r, Hr, (200, 200, 200, 220), 3)
    for S, H in ((Sl, Hl), (Sr, Hr)):
        E = ik(S, H, UA, FA, lambda e: e[1]); limb(d, [S, E, H], [44, 36], BODY); circle(d, H, 16, fill=EQ)
    pecs(m, 500, 330, int(235 * lv))

def ex_flymachine(d, m, p, lv):
    # pec deck: tall frame + backrest, two handle arms swing from out to front
    for x in (170, 830):
        line(d, (x, 60), (x, 880), EQ, 14)
    line(d, (170, 70), (830, 70), EQ, 14)
    d.rounded_rectangle([T((395, 230)), T((605, 600))], radius=30 * SS, fill=(55, 55, 55, 255))
    d.rectangle([T((380, 640)), T((620, 680))], fill=(90, 90, 90, 255)); line(d, (500, 680), (500, 880), EQ2, 12)
    Sl, Sr = front_body(d, sh_y=360, hip_y=600, seated=True)
    Hl = lerp((165, 360), (462, 400), p); Hr = (1000 - Hl[0], Hl[1])
    for S, H, pv in ((Sl, Hl, (300, 70)), (Sr, Hr, (700, 70))):
        line(d, pv, (H[0], H[1] - 30), EQ, 12)
        capsule(d, (H[0], H[1] - 32), (H[0], H[1] + 32), 22, (150, 150, 150, 255), None, 0)
        E = ik(S, H, UA, FA, lambda e: e[1]); limb(d, [S, E, H], [44, 36], BODY)
    pecs(m, 500, 360, int(235 * lv))

def ex_lateral(d, m, p, lv):
    P_l, P_r = (140, 860), (860, 860)
    for P in (P_l, P_r):
        d.rectangle([T((P[0] - 50, 70)), T((P[0] + 10, 880))], fill=(40, 40, 40, 255), outline=EQ) if P[0] < 500 else d.rectangle([T((P[0] - 10, 70)), T((P[0] + 50, 880))], fill=(40, 40, 40, 255), outline=EQ)
        circle(d, P, 16, fill=EQ)
    Sl, Sr = front_body(d)
    a = math.radians(lerp((95, 0), (175, 0), p)[0])  # angle from +x, 95 deg = arm down
    for S, s in ((Sl, -1), (Sr, 1)):
        H = (S[0] + s * 262 * math.cos(math.pi - a if s < 0 else a) * (-1 if s < 0 else 1), S[1] + 262 * math.sin(a))
        # arm sweeps out to the side: compute directly
        ang = math.radians(90 - 80 * p)  # 90 = down, 10 = near horizontal
        H = (S[0] + s * 262 * math.cos(ang), S[1] + 262 * math.sin(ang))
        E = ik(S, H, UA, FA, lambda e: e[1]); limb(d, [S, E, H], [44, 36], BODY); circle(d, H, 16, fill=EQ)
        line(d, P_l if s < 0 else P_r, H, (200, 200, 200, 200), 3)
        circle(m, (S[0] + s * 12, S[1] + 2), 34, fill=LIME + (int(240 * lv),))

def ex_spress(d, m, p, lv):
    for x in (210, 790):
        line(d, (x, 60), (x, 880), EQ, 14)
    d.rounded_rectangle([T((395, 230)), T((605, 600))], radius=30 * SS, fill=(55, 55, 55, 255))
    d.rectangle([T((380, 640)), T((620, 680))], fill=(90, 90, 90, 255)); line(d, (500, 680), (500, 880), EQ2, 12)
    Sl, Sr = front_body(d, sh_y=360, hip_y=600, seated=True)
    Hl = lerp((300, 360), (380, 125), p); Hr = (1000 - Hl[0], Hl[1])
    for S, H, X in ((Sl, Hl, 210), (Sr, Hr, 790)):
        line(d, (X, H[1]), H, EQ, 12); capsule(d, (H[0], H[1] - 26), (H[0], H[1] + 26), 22, (150, 150, 150, 255), None, 0)
        E = ik(S, H, UA, FA, lambda e: e[1]); limb(d, [S, E, H], [44, 36], BODY)
        circle(m, (S[0] + (-8 if S[0] < 500 else 8), S[1] + 4), 33, fill=LIME + (int(240 * lv),))
        capsule(m, lerp(S, E, .3), lerp(S, E, .9), 22, LIME + (int(120 * lv),), None, 0)

def ex_pushdown(d, m, p, lv):
    d.rectangle([T((820, 60)), T((900, 880))], fill=(40, 40, 40, 255), outline=EQ); P = (800, 110); circle(d, P, 18, fill=EQ)
    line(d, (200, 880), (950, 880), EQ2, 8)
    Hp, S = (470, 565), (505, 335)
    limb(d, [Hp, (455, 730), (430, 875)], [62, 48], DIM)
    capsule(d, (S[0] - 5, S[1] + 10), Hp, 118, **BODY)
    capsule(d, S, (520, 290), 40, **BODY); circle(d, (535, 240), 46, **BODY)
    limb(d, [Hp, (505, 725), (500, 875)], [64, 48], BODY)
    E = (520, 475); ang = math.radians(-40 + 120 * p); H = (E[0] + FA * math.cos(ang), E[1] + FA * math.sin(ang))
    line(d, P, H, (200, 200, 200, 220), 3)
    limb(d, [S, E, H], [44, 36], BODY)
    capsule(d, (H[0] - 6, H[1] - 14), (H[0] + 6, H[1] + 14), 16, (150, 150, 150, 255), None, 0)
    capsule(m, (S[0] - 20, S[1] + 25), (E[0] - 22, E[1] - 18), 30, LIME + (int(245 * lv),), None, 0)

EX = [
    ("INCLINE BENCH PRESS", "INCLINE", "DADA ATAS · BAHU DEPAN · TRISEP", ex_incline),
    ("FLY MACHINE", "FLY", "DADA", ex_flymachine),
    ("CABLE LATERAL RAISE", "LATERAL", "BAHU SAMPING", ex_lateral),
    ("MACHINE SHOULDER PRESS", "SHOULDER", "BAHU DEPAN · TRISEP", ex_spress),
    ("CABLE PUSHDOWN", "PUSHDOWN", "TRISEP", ex_pushdown),
]
INTRO, SEG = 45, 57
N = INTRO + SEG * len(EX) + 12

def illus(img, fn, g, alpha):
    p = 0.5 - 0.5 * math.cos(2 * math.pi * max(g - 6, 0) / 42)
    lv = 0.45 + 0.55 * p
    base = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); mus = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    fn(ImageDraw.Draw(base), ImageDraw.Draw(mus), p, lv)
    base = base.resize((W, H), Image.LANCZOS); mus = mus.resize((W, H), Image.LANCZOS)
    if alpha < 1:
        for L in (base, mus):
            a = L.getchannel("A").point(lambda v: int(v * alpha)); L.putalpha(a)
    img.alpha_composite(base.filter(ImageFilter.GaussianBlur(5))); img.alpha_composite(base)
    img.alpha_composite(mus.filter(ImageFilter.GaussianBlur(16))); img.alpha_composite(mus)

def fit(txt, size, maxw):
    while tw(txt, BEB(size)) > maxw: size -= 4
    return BEB(size)

def frame(f):
    img = BG.copy()
    put(img, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 30), 94, 130, f - 2, track=4, style="rise")
    if f < INTRO:
        put(img, [("PUSH", LIME), (" DAY.", OFF)], BEB(190), 86, 600, f - 3)
        put(img, [("5 gerakan. 3 otot.", OFF)], M38, 94, 810, f - 10, style="rise")
        put(img, [("Semua gerakan mendorong beban menjauh dari badan.", STEEL)], M34, 94, 870, f - 16, style="rise")
        for j, t in enumerate(["DADA", "BAHU", "TRISEP"]):
            g = f - 20 - j * 4
            if g >= 0:
                k = ease_out(g / 8); x = 94 + j * 230
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([x, 960, x + 200, 1030], radius=35, outline=LIME + (int(255 * k),), width=3, fill=GRAPHITE + (int(220 * k),))
                img.alpha_composite(lay); putc(img, [(t, LIME)], BEB(46), x + 100, 972, g)
    else:
        i = min((f - INTRO) // SEG, len(EX) - 1); g = f - INTRO - i * SEG
        name, hl, mus, fn = EX[i]
        put(img, [("PUSH", LIME), (" DAY", OFF), (f"  ·  {i + 1:02d}/05", STEEL)], BEB(54), 94, 180, f - INTRO + 99 if i else f - INTRO)
        F = fit(name, 128, 900); runs = []
        for wd in name.split(" "):
            runs += [(wd, LIME if wd == hl else OFF), (" ", OFF)]
        put(img, runs[:-1], F, 90, 245, g)
        put(img, [("OTOT: ", STEEL), (mus, OFF)], font("Mont700.ttf", 32) if os.path.exists(F_ := BASE + "/fonts/Mont700.ttf") else M34, 94, 385, g - 4, style="rise")
        illus(img, fn, g, ease_out(g / 7))
        # progress
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        for j in range(5):
            x0 = 94 + j * 182; col = LIME if j < i else (LIME if j == i else (70, 70, 70))
            dd.rounded_rectangle([x0, 1500, x0 + 166, 1508], radius=4, fill=(70, 70, 70, 255))
            if j <= i:
                w = 166 if j < i else int(166 * min(g / (SEG - 4), 1))
                dd.rounded_rectangle([x0, 1500, x0 + max(w, 8), 1508], radius=4, fill=LIME + (255,))
        img.alpha_composite(lay)
    WM(img)
    return img

if PREVIEW:
    for f in map(int, sys.argv[3].split(",")): finish(frame(f), f).save(f"{D}pv2_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(finish(frame(f), f).tobytes())
    p.stdin.close(); p.wait()
