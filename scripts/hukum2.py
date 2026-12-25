"""Bedah Buku Hukum 2 — text-only + MINI IZZI mascot. Brand kit V1.2."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_g = open(os.path.join(_here, "greene3.py")).read()
exec(_g[:_g.index("CHIPS = ")])
MS = BASE + "/masc/"
SEC = [0, 120, 240, 450, 690, 900, 1260, 1470, 1620]
END0 = 1620; N = 1680
CUTS = tuple(SEC[1:])

_mc = {}
def mascot(img, k, h, cx, by, g, tilt=0.0):
    if g < 0: return
    sym = None
    if os.environ.get("MASCOT") == "tee":
        sym = {"wow": "!", "yes": "!", "sleep": "Zz", "main": "?", "laptop": "...", "cool": None, "wink": None}.get(k)
        k = "tee"; h = h * 1.25
    if k not in _mc: _mc[k] = Image.open(MS + f"m_{k}.png").convert("RGBA")
    src = _mc[k]
    s = back_out(min(g / 12, 1)); bob = 7 * math.sin(g / 11)
    hh = max(4, int(h * (0.6 + 0.4 * s))); ww = int(src.width * hh / src.height)
    m = src.resize((ww, hh), Image.LANCZOS)
    rot = tilt + 2.2 * math.sin(g / 17)
    m = m.rotate(rot, Image.BICUBIC, expand=True)
    a = ease_out(min(g / 6, 1))
    if a < 1: m.putalpha(m.split()[3].point(lambda v: int(v * a)))
    # soft shadow
    sh = Image.new("RGBA", (int(ww * 0.8), 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, 39], fill=(0, 0, 0, int(120 * a)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (int(cx - sh.width / 2), int(by - 22)))
    img.alpha_composite(m, (int(cx - m.width / 2), int(by - m.height + bob)))
    if sym and g > 10:
        put(img, [(sym, LIME)], BEB(120), int(cx + m.width * 0.28), int(by - m.height + bob - 30), g - 10)

P2 = grade(np.asarray(Image.open(BASE + "/g2in/p3.jpg").convert("RGB")))
def page2(z):
    x0, y0, w, h = 120, 30, 980, 1128
    w2, h2 = w / z, h / z; cx, cy = 600, 520
    bx = min(max(cx - w2 / 2, x0), x0 + w - w2); by = min(max(cy - h2 / 2, y0), y0 + h - h2)
    c = P2.resize((CW, CH), Image.LANCZOS, box=(bx, by, bx + w2, by + h2)).convert("RGBA")
    c.putalpha(CMASK); return c

def link(img, g):
    """Talleyrand — Fouché: two nodes, lime line draws between them."""
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = 1120 * 2; xa, xb = 250 * 2, 830 * 2
    k = ease_out(min(max(g / 30, 0), 1))
    d.line([(xa, y), (xa + (xb - xa) * k, y)], fill=LIME + (255,), width=8)
    for x, col in ((xa, OFF), (xb, LIME)):
        d.ellipse([x - 60, y - 60, x + 60, y + 60], fill=col + (255,))
    img.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    putc(img, [("TALLEYRAND", OFF)], M800(30), 250, 1170, 99, track=3, style="fade")
    putc(img, [("FOUCHÉ", LIME)], M800(30), 830, 1170, 99, track=3, style="fade")

def scene(f):
    img = BG.copy()
    if f < SEC[1]:                                       # A hook
        g = f
        KICK(img, "BEDAH BUKU · 48 LAWS OF POWER", g - 2)
        put(img, [("YANG PALING BISA", OFF)], BEB(130), 86, 205, g - 2)
        put(img, [("NUSUK LU...", OFF)], BEB(130), 86, 325, g - 12)
        put(img, [("BUKAN MUSUH.", STEEL)], BEB(130), 86, 470, g - 38)
        put(img, [("TAPI TEMEN.", LIME)], BEB(170), 86, 590, g - 64)
        mascot(img, "wow", 560, 780, 1400, g - 64)
        return img
    if f < SEC[2]:                                       # B page
        g = f - SEC[1]
        pc = page2(1.0 + 0.12 * ease_out(g / 100)); pc = pc.resize((int(CW * 0.78), int(CH * 0.78)), Image.LANCZOS)
        img.alpha_composite(pc, ((W - pc.width) // 2, 510 + int(40 * (1 - ease_out(min(g / 14, 1))))))
        KICK(img, "ROBERT GREENE", g, 300)
        put(img, [("48 LAWS · HUKUM ", OFF), ("2", LIME)], BEB(130), 86, 340, g - 3)
        return img
    if f < SEC[3]:                                       # C quote
        g = f - SEC[2]
        book_at(img, 300, 860, 330 + 6 * math.sin(g / 14), rot=-6, alpha=ease_out(g / 10))
        KICK(img, "HUKUM 2", g, 520)
        qf = font("Playfair.ttf", 74)
        lines = [[("“Jangan pernah terlalu", OFF)], [("memercayai teman,", OFF)], [("tetapi pelajarilah", OFF)],
                 [("cara untuk", OFF)], [("memanfaatkan ", OFF), ("musuh.”", LIME)]]
        for j, ln in enumerate(lines):
            put(img, ln, qf, 86, 590 + j * 100, g - 6 - j * 12 - (25 if j >= 2 else 0), style="rise")
        put(img, [("— Robert Greene", STEEL)], font("Mont600.ttf", 36), 94, 1120, g - 110, style="rise")
        return img
    if f < SEC[4]:                                       # D temen
        g = f - SEC[3]
        KICK(img, "KENAPA TEMEN?", g, 170)
        put(img, [("TEMEN", OFF)], BEB(170), 86, 215, g - 3)
        put(img, [("GAMPANG ", OFF), ("IRI.", LIME)], BEB(170), 86, 375, g - 14)
        for j, t in enumerate(["Dikasih kerjaan, dia ngerasa", "dapet karena temen.", "Bukan karena layak."]):
            put(img, [(t, LIME if j == 2 else OFF)], M42, 94, 600 + j * 62, g - 60 - j * 22 - (20 if j == 2 else 0), style="rise")
        mascot(img, "laptop", 430, 760, 1400, g - 30)
        return img
    if f < SEC[5]:                                       # E musuh
        g = f - SEC[4]
        KICK(img, "KENAPA MUSUH?", g, 170)
        put(img, [("MANTAN MUSUH", OFF)], BEB(150), 86, 215, g - 3)
        put(img, [("LEBIH ", OFF), ("SETIA.", LIME)], BEB(170), 86, 355, g - 16)
        put(img, [("Karena dia perlu", OFF)], M42, 94, 580, g - 60, style="rise")
        put(img, [("ngebuktiin diri.", LIME)], M42, 94, 642, g - 80, style="rise")
        mascot(img, "wink", 450, 760, 1400, g - 30)
        return img
    if f < SEC[6]:                                       # F kisah
        g = f - SEC[5]
        KICK(img, "KISAH DI BUKU · 1807", g, 170)
        if g < 120:
            put(img, [("TALLEYRAND", OFF)], BEB(150), 86, 215, g - 3)
            put(img, [("Menteri luar negeri Napoleon,", OFF)], M42, 94, 400, g - 20, style="rise")
            put(img, [("butuh sekutu buat", OFF)], M42, 94, 462, g - 40, style="rise")
            put(img, [("ngelawan kaisarnya sendiri.", LIME)], M42, 94, 524, g - 55, style="rise")
            mascot(img, "wow", 420, 780, 1400, g - 30)
        elif g < 240:
            h = g - 120
            put(img, [("DIA GAK MILIH ", OFF), ("TEMEN.", STEEL)], BEB(120), 86, 215, h)
            put(img, [("DIA MILIH ", OFF), ("FOUCHÉ.", LIME)], BEB(150), 86, 335, h - 25)
            put(img, [("Kepala polisi rahasia.", OFF)], M42, 94, 520, h - 50, style="rise")
            put(img, [("Musuh yang paling dia benci.", LIME)], M42, 94, 582, h - 68, style="rise")
            if h > 40: link(img, h - 40)
        else:
            h = g - 240
            for j, (t, c) in enumerate([("MURNI KEPENTINGAN.", OFF), ("GAK ADA BAPER.", OFF), ("BERHASIL.", LIME)]):
                put(img, [(t, c)], BEB(140 if j < 2 else 190), 86, 215 + j * 140, h - j * 22)
            link(img, 99)
        return img
    if f < SEC[7]:                                       # G intinya
        g = f - SEC[6]
        KICK(img, "INTINYA", g, 170)
        put(img, [("SKILL", LIME)], BEB(220), 86, 205, g - 3)
        put(img, [("LEBIH PENTING DARI", OFF)], M800(44), 94, 440, g - 14, track=2, style="rise")
        put(img, [("PERSAHABATAN.", OFF)], BEB(150), 86, 500, g - 24)
        put(img, [("Pisahin urusan kerja", OFF)], M42, 94, 700, g - 75, style="rise")
        put(img, [("sama urusan perasaan.", LIME)], M42, 94, 762, g - 95, style="rise")
        mascot(img, "cool", 430, 780, 1400, g - 40)
        return img
    g = f - SEC[7]                                       # H CTA
    put(img, [("PERNAH DIKECEWAIN", OFF)], BEB(120), 86, 205, g)
    put(img, [("TEMEN SENDIRI", OFF)], BEB(120), 86, 315, g - 6)
    put(img, [("DI URUSAN ", OFF), ("KERJA?", LIME)], BEB(120), 86, 425, g - 12)
    put(img, [("Cerita di komen.", OFF)], M42, 94, 600, g - 35, style="rise")
    put(img, [("Save buat pengingat.", STEEL)], M42, 94, 662, g - 48, style="rise")
    mascot(img, "main", 640, 760, 1420, g - 20)
    return img

def chip(img, g, dur):
    a = ease_out(g / 8) * (1 - ease_out((g - (dur - 15)) / 12) if g > dur - 15 else 1)
    if a <= 0: return
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30)
    t1 = "MY SOUND"; t2 = "  Sahabat Bukan Sahabat · @izzi_zean"
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(t1, font=f1) + 4 * len(t1) + d.textlength(t2, font=f2) + 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    y0 = 1428
    dd.rounded_rectangle([60, y0, 60 + w, y0 + 60], radius=30, fill=(41, 41, 41, int(230 * a)))
    x = 90
    for ch in t1: dd.text((x, y0 + 12), ch, font=f1, fill=LIME + (int(255 * a),)); x += d.textlength(ch, font=f1) + 4
    dd.text((x, y0 + 12), t2, font=f2, fill=OFF + (int(255 * a),))
    img.alpha_composite(lay)

def frame(f):
    if f >= END0: return end_card(f - END0)
    img = scene(f)
    if f >= 150: WM(img)
    if f < 150: chip(img, f, 150)
    for cut in CUTS:
        if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - cut) / 3)))))
    return img

if PREVIEW:
    for f in map(int, sys.argv[3].split(",")): finish(frame(f), f).save(f"{BASE}/pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(finish(frame(f), f).tobytes())
    p.stdin.close(); p.wait()
