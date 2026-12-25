"""Latihan 3x Seminggu — versi footage asli user + grafik brand kit + maskot. 60s."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_e = open(os.path.join(_here, "edu3x.py")).read()
exec(_e[:_e.index("def frame(f):")])
CL = BASE + "/real/"
N = 1800; END0 = 1740
CHIPT = "Ku Kan Terus Maju"

OV_TOP = grad(0.88, 1050, 0.55, 650)
OV_BOT = grad(0.45, 520, 0.92, 1150)
DARK = Image.new("RGBA", (W, H), CARBON + (150,))

_ph = {}
def photo(name):
    if name not in _ph: _ph[name] = grade(np.asarray(Image.open(CL + name).convert("RGB")))
    return _ph[name]

def blurbg(im):
    b = im.convert("RGB").filter(ImageFilter.GaussianBlur(22)).convert("RGBA")
    b.alpha_composite(DARK); return b

# (start, n, src, ss, z0, z1, cx, cy, kind)
EDL = [
    (0,    135, "v1.mp4", 12.9, 1.00, 1.10, 0.5, 0.5,  "hook"),
    (135,   90, "p4.jpg", 0,    1.00, 1.07, 0.55, 0.4, "intro"),
    (225,  105, "v3.mp4", 43.0, 1.15, 1.22, 0.45, 0.6, "squat"),
    (330,  105, "v4.mp4", 21.0, 1.10, 1.16, 0.35, 0.5, "bench"),
    (435,  105, "v5.mp4", 17.0, 1.08, 1.14, 0.5, 0.55, "latpd"),
    (540,  180, "v3.mp4", 3.0,  1.00, 1.04, 0.5, 0.5,  "h2"),
    (720,  210, "v5.mp4", 24.0, 1.00, 1.04, 0.5, 0.5,  "h3"),
    (930,  120, "p1.jpg", 0,    1.00, 1.05, 0.4, 0.5,  "week"),
    (1050, 105, "v3.mp4", 56.0, 1.12, 1.18, 0.45, 0.6, "r0"),
    (1155, 105, "v4.mp4", 30.0, 1.08, 1.14, 0.35, 0.5, "r1"),
    (1260, 105, "v1.mp4", 5.6,  1.00, 1.06, 0.5, 0.55, "r2"),
    (1365, 105, "p1.jpg", 0,    1.04, 1.10, 0.4, 0.5,  "r3"),
    (1470, 150, "p2.jpg", 0,    1.00, 1.07, 0.55, 0.45, "honest"),
    (1620, 120, "p3.jpg", 0,    1.14, 1.20, 0.5, 0.66, "cta"),
]
CUTS = tuple(s for s, *_ in EDL[1:]) + (END0,)

def small(img, pose, g, cx=900, by=1580, h=330):
    emo(img, pose, h, cx, by, g)

def movecard(img, g, n, name, sub=""):
    """lower card: lime number + move name (Hari 1 footage)."""
    if g < 0: return
    k = ease_out(g / 8); x = 60 - int(80 * (1 - k)); y = 1150
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x, y, x + 640, y + 126], radius=26, fill=GRAPHITE + (int(235 * k),), outline=LIME + (int(255 * k),), width=4)
    d.ellipse([x + 22, y + 28, x + 92, y + 98], fill=LIME + (int(255 * k),))
    img.alpha_composite(lay)
    putc(img, [(str(n), CARBON)], BEB(60), x + 57, y + 30, 99, style="fade", alpha=k)
    put(img, [(name, OFF)], BEB(70), x + 116, y + (12 if sub else 26), 99, style="fade", alpha=k)
    if sub: put(img, [(sub, STEEL)], font("Mont600.ttf", 28), x + 118, y + 82, 99, style="fade", alpha=k)
    put(img, [(f"{n}/3", LIME)], M800(30), x + 560, y + 44, 99, style="fade", alpha=k)

def h1head(img, f):
    g = f - 225
    KICK(img, "TEMPLATE 3X SEMINGGU", g, 170)
    put(img, [("HARI 1", LIME)], BEB(190), 86, 210, g - 2)
    put(img, [("FULL BODY", OFF)], M800(44), 94, 430, g - 8, track=3, style="rise")

def overlay(img, f, kind, g):
    if kind == "hook":
        KICK(img, "FIT AT 40 · TIPS", g - 2)
        put(img, [("SIBUK?", OFF)], BEB(170), 86, 205, g - 2)
        put(img, [("LATIHAN ", OFF), ("3X", LIME)], BEB(170), 86, 365, g - 16)
        put(img, [("SEMINGGU CUKUP.", OFF)], BEB(130), 86, 525, g - 30)
        seq(img, 0, g, [(24, "sibuk"), (70, "telp")], 330, 890, 1400)
    elif kind == "intro":
        put(img, [("3 HARI.", OFF)], BEB(170), 86, 1010, g)
        put(img, [("SEMUA OTOT ", OFF), ("KENA.", LIME)], BEB(130), 86, 1170, g - 12)
        put(img, [("Contek template-nya", OFF)], M42, 94, 1320, g - 26, style="rise")
    elif kind == "squat":
        h1head(img, f); movecard(img, g - 6, 1, "SQUAT"); small(img, "n1", g - 14)
    elif kind == "bench":
        h1head(img, f); movecard(img, g - 4, 2, "BENCH PRESS", "versi dumbbell juga boleh"); small(img, "n2", g - 10)
    elif kind == "latpd":
        h1head(img, f); movecard(img, g - 4, 3, "LAT PULLDOWN", "atau pull-up"); small(img, "n3", g - 10)
    elif kind == "h2":
        day(img, g, 2, "KAKI & CORE", [("DEADLIFT", ""), ("SINGLE-LEG SQUAT", ""), ("CORE", "latihan perut")])
    elif kind == "h3":
        day(img, g, 3, "UPPER BODY", [("LAT PULLDOWN", "atau row"), ("BENCH PRESS", ""), ("SHOULDER", "bahu"), ("ARMS", "lengan")])
    elif kind == "week":
        KICK(img, "CONTOH JADWAL", g, 170)
        put(img, [("SELANG-", OFF)], BEB(150), 86, 215, g - 2)
        put(img, [("SELING.", LIME)], BEB(150), 86, 355, g - 10)
        days = ["SEN", "SEL", "RAB", "KAM", "JUM", "SAB", "MIN"]; on = {0: 1, 2: 2, 4: 3}
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, dn in enumerate(days):
            k = ease_out(min(max((g - 14 - i * 4) / 8, 0), 1))
            x = 70 + i * 136; y = 600
            d.rounded_rectangle([x, y + int(30 * (1 - k)), x + 120, y + 190 + int(30 * (1 - k))], radius=20,
                                fill=(LIME if i in on else GRAPHITE) + (int(255 * k),))
        img.alpha_composite(lay)
        for i, dn in enumerate(days):
            if g - 14 - i * 4 < 0: continue
            c = CARBON if i in on else STEEL
            putc(img, [(dn, c)], M800(30), 130 + i * 136, 630, 99, style="fade")
            putc(img, [(f"H{on[i]}" if i in on else "-", c)], BEB(70), 130 + i * 136, 690, 99, style="fade")
        put(img, [("Hari kosong buat istirahat.", OFF)], M42, 94, 860, g - 40, style="rise")
        emo(img, "santai", 380, 800, 1420, g - 30)
    elif kind.startswith("r"):
        j = int(kind[1]); big, mid, sub = RULES[j]
        KICK(img, f"ATURAN MAIN · {j + 1}/4", g, 170)
        put(img, [(big, LIME)], BEB(260), 86, 200, g - 2)
        put(img, [(mid, OFF)], BEB(100), 86, 470, g - 8)
        put(img, [(sub, OFF)], M42, 94, 600, g - 22, style="rise")
        small(img, ["jempol", "tanya", "semangat", "sibuk"][j], g - 10)
    elif kind == "honest":
        KICK(img, "INTINYA", g, 930)
        put(img, [("JUJUR SAMA", OFF)], BEB(150), 86, 975, g - 2)
        put(img, [("DIRI SENDIRI.", LIME)], BEB(150), 86, 1115, g - 10)
        put(img, [("3x seminggu yang konsisten, lebih baik", OFF)], M42, 94, 1290, g - 35, style="rise")
        put(img, [("dari rencana 6x yang sering ", OFF), ("bolong.", LIME)], M42, 94, 1345, g - 50, style="rise")
    elif kind == "cta":
        put(img, [("LU LATIHAN", OFF)], BEB(130), 86, 930, g)
        put(img, [("BERAPA KALI", OFF)], BEB(130), 86, 1050, g - 6)
        put(img, [("SEMINGGU?", LIME)], BEB(130), 86, 1170, g - 12)
        put(img, [("Jawab di komen.", OFF)], M42, 94, 1330, g - 24, style="rise")
        put(img, [("Follow buat tips FIT AT 40 berikutnya.", LIME)], M42, 94, 1388, g - 36, style="rise")
        small(img, "semangat", g - 20, cx=900, by=1760, h=290)

BOTTOM = {"intro", "honest", "cta"}
BLUR = {"h2", "h3", "week"}

def frames():
    for (st, n, src, ss, z0, z1, cx, cy, kind) in EDL:
        if src.endswith(".jpg"): seg = None; ph = photo(src)
        else: seg = read_seg(src, ss, n)
        for i in range(n):
            f = st + i; t = i / n
            im = ph if seg is None else seg[i]
            img = place(im, z0 + (z1 - z0) * ease_out(t * 0.9 + 0.1) + snapz(i, 0.12, 6), cx, cy).convert("RGBA")
            if kind in BLUR: img = blurbg(img)
            else: img.alpha_composite(OV_BOT if kind in BOTTOM else OV_TOP)
            overlay(img, f, kind, i)
            if f < 150: chip2(img, f, 150, CHIPT)
            elif kind not in BOTTOM: WM(img)
            for cut in CUTS:
                if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - cut) / 3)))))
            yield f, img
    for g in range(N - END0):
        yield END0 + g, end_card(g)

if PREVIEW:
    want = set(map(int, sys.argv[3].split(",")))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{BASE}/pv_{f:04d}.jpg", quality=85)
        if f >= max(want): break
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
