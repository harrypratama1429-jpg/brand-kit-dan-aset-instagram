"""Bedah Buku Hukum 36 — VO version, timed to user's voice-over. Brand kit V1.1 template."""
import sys, os, math, json
_here = os.path.dirname(os.path.abspath(__file__))
_g = open(os.path.join(_here, "greene3.py")).read()
exec(_g[:_g.index("CHIPS = ")])

T = json.load(open(BASE + "/vo36/tl.json"))
fs = lambda i: int(T[i][0] * FPS)          # frame where VO segment i starts
fe = lambda i: int(T[i][1] * FPS)
SEC = [0, fs(1) - 4, fs(2) - 4, fs(4) - 6, fs(12) - 6, fs(17) - 6, fs(20) - 6, fs(25) - 6, fs(28) - 6]
END0 = fe(29) + 18; N = END0 + 60
CUTS = tuple(SEC[1:])
CRIMSON = (229, 57, 53)

def at(i, g0): return g0 - (fs(i) - g0_base[0])   # unused helper placeholder
g0_base = [0]

def rel(f, i, lead=2): return f - fs(i) + lead   # time since VO seg i started (frames)

def head(img, kick, a, b, f0, f, ya=195, size=140):
    KICK(img, kick, f - f0, ya - 45)
    if a: put(img, a, BEB(size), 86, ya, f - f0 - 3)
    if b: put(img, b, BEB(size), 86, ya + size - 10, f - f0 - 10)

def chase(img, g, dur):
    """'makin dikejar, makin menjauh': you-dot chases lime target that drifts away."""
    t = min(max(g / dur, 0), 1)
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = 1000 * 2
    d.line([(120 * 2, y), (960 * 2, y)], fill=(60, 60, 60, 255), width=4)
    you = 160 + 380 * ease_out(t); tgt = 480 + 470 * ease_out(min(t * 1.15, 1))
    for k in range(6):                                   # motion trail
        xx = you - k * 22
        d.ellipse([(xx - 26) * 2, y - 52, (xx + 26) * 2, y + 52], fill=OFF + (int(70 * (1 - k / 6)) if k else 255,))
    d.ellipse([(tgt - 30) * 2, y - 60, (tgt + 30) * 2, y + 60], fill=LIME + (255,))
    gap = tgt - you
    d.line([((you + 40) * 2, y - 140), ((tgt - 40) * 2, y - 140)], fill=STEEL + (255,), width=4)
    img.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    putc(img, [("LU", OFF)], M800(30), you, 1050, 99, track=3, style="fade")
    putc(img, [("YANG LU MAU", LIME)], M800(30), tgt, 1050, 99, track=3, style="fade")

def wound(img, g, phase_t):
    """luka kecil: 0..1 grows (digaruk), 1..2 heals."""
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = W, 1000 * 2
    if phase_t <= 1:
        r = (40 + 130 * ease_out(phase_t)) * 2; col = OFF
        rng_ = np.random.default_rng(int(g / 3))
        pts = [(cx + (r + rng_.uniform(-14, 14) * 2 * phase_t) * math.cos(a), cy + (r + rng_.uniform(-14, 14) * 2 * phase_t) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        d.polygon(pts, fill=(200, 200, 200, 255))
        for k in range(int(6 * phase_t)):                # scratch marks
            ox = (k - 3) * 36 * 2
            d.line([(cx + ox - 50, cy - r - 60), (cx + ox + 50, cy - r - 160)], fill=STEEL + (255,), width=6)
    else:
        h = min(phase_t - 1, 1); r = (170 - 150 * ease_out(h)) * 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LIME + (int(255 * (1 - 0.6 * h)),))
    img.alpha_composite(lay.resize((W, H), Image.LANCZOS))

PAGE36 = grade(np.asarray(Image.open(D + "up/page36_up.jpg").convert("RGB")))
def page_card(z):
    x0, y0, w, h = 300, 180, 1200, 1380
    w2, h2 = w / z, h / z; cx, cy = 860, 700
    bx = min(max(cx - w2 / 2, x0), x0 + w - w2); by = min(max(cy - h2 / 2, y0), y0 + h - h2)
    c = PAGE36.resize((CW, CH), Image.LANCZOS, box=(bx, by, bx + w2, by + h2)).convert("RGBA")
    c.putalpha(CMASK); return c

def scene(f):
    img = BG.copy()
    if f < SEC[1]:                                   # A hook: book right away
        g = f
        k = back_out(min(g / 10, 1)); bob = 8 * math.sin(g / 12)
        book_at(img, 900 * (0.75 + 0.25 * k), W / 2, 1110 + bob, rot=4 - 3 * g / SEC[1])
        KICK(img, "BEDAH BUKU · 48 LAWS OF POWER", g - 2)
        put(img, [("MAKIN LU BALES,", OFF)], BEB(165), 86, 195, g - 2)
        put(img, [("MAKIN LU KALAH.", LIME)], BEB(165), 86, 355, rel(f, 0, 0) - 25)
        return img
    if f < SEC[2]:                                   # B Hukum 36 page
        g = f - SEC[1]
        img.alpha_composite(page_card(1.0 + 0.15 * ease_out(g / 80)), (90, 620))
        KICK(img, "ROBERT GREENE", g, 360)
        put(img, [("48 LAWS · HUKUM ", OFF), ("36", LIME)], BEB(130), 86, 400, g - 3)
        return img
    if f < SEC[3]:                                   # C kutipan
        g = f - SEC[2]
        book_at(img, 300, 860, 330 + 6 * math.sin(g / 14), rot=-6, alpha=ease_out(g / 10))
        KICK(img, "HUKUM 36", g, 520)
        qf = font("Playfair.ttf", 74)
        lines = [[("“Sepelekan hal-hal", OFF)], [("yang tidak dapat", OFF)], [("Anda miliki:", OFF)],
                 [("mengabaikannya", LIME)], [("adalah pembalasan", OFF)], [("terbaik.”", OFF)]]
        for j, ln in enumerate(lines):
            st = 4 + j * 9 if j < 3 else rel(f, 3, 0) * -1 * 0 + (fs(3) - SEC[2]) + (j - 3) * 9
            put(img, ln, qf, 86, 590 + j * 100, g - st, style="rise")
        put(img, [("— Robert Greene", STEEL)], font("Mont600.ttf", 36), 94, 1230, rel(f, 3) - 40, style="rise")
        return img
    if f < SEC[4]:                                   # D sisi 1
        g = f - SEC[3]
        KICK(img, "SISI 1", g, 170)
        put(img, [("YANG LU MAU,", OFF)], BEB(120), 86, 215, g - 3)
        put(img, [("TAPI GAK BISA ", OFF), ("LU DAPET.", LIME)], BEB(120), 86, 325, rel(f, 5) )
        if f >= fs(6) - 4 and f < fs(8):
            chase(img, f - fs(6) + 4, fe(7) - fs(6) + 8)
            putc(img, [("MAKIN DIKEJAR, MAKIN MENJAUH.", OFF)], M800(40), W / 2, 1180, f - fs(6) + 4, style="rise")
        elif f >= fs(8) and f < fs(11):
            put(img, [("JANGAN NGELUH.", OFF)], BEB(130), 86, 640, rel(f, 8))
            put(img, [("ANGGAP DARI AWAL", OFF)], BEB(130), 86, 780, rel(f, 9))
            put(img, [("GAK TERTARIK.", LIME)], BEB(130), 86, 900, rel(f, 10))
        elif f >= fs(11):
            put(img, [("ISTILAH GREENE:", STEEL)], M800(36), 94, 660, rel(f, 11), track=3, style="rise")
            put(img, [("PENDEKATAN", OFF)], BEB(170), 86, 715, rel(f, 11) - 6)
            put(img, [("ANGGUR ASAM.", LIME)], BEB(170), 86, 880, rel(f, 11) - 30)
        return img
    if f < SEC[5]:                                   # E sisi 2 — A vs B
        g = f - SEC[4]
        span = SEC[5] - SEC[4]
        lay, t = panels(int(40 + 200 * g / span) if g > 14 else g)
        img.alpha_composite(lay)
        KICK(img, "SISI 2", g, 170)
        put(img, [("MASALAH ", OFF), ("SEPELE.", LIME)], BEB(130), 86, 215, g - 3)
        day = 1 + int(round(6 * t))
        if g >= 30: putc(img, [(f"HARI {day}", OFF)], BEB(70), W / 2, 365, 99, style="fade")
        putc(img, [("DITANGGEPIN", OFF)], M800(40), 294, 505, g - 12, track=3, style="fade")
        putc(img, [("DICUEKIN", LIME)], M800(40), 786, 505, g - 12, track=3, style="fade")
        putc(img, [("PERHATIAN", STEEL)], M800(26), 294, 1100, g - 30, track=4, style="fade")
        putc(img, [("PERHATIAN", STEEL)], M800(26), 786, 1100, g - 30, track=4, style="fade")
        if f < fs(16):
            putc(img, [("Komentar nyinyir · gosip · serangan kecil", STEEL)], M34, W / 2, 1335, rel(f, 13), style="rise")
        else:
            putc(img, [("Perhatian lu = kredibilitas buat dia.", OFF)], M38, W / 2, 1335, rel(f, 16), style="rise")
        L = ["Dibales.", "Dibahas.", "Makin rame."]; R = ["Didiemin.", "Gak ada bahan.", "Hilang sendiri."]
        j = min(2, int(3 * g / span))
        putc(img, [(L[j], OFF)], M38, 294, 1190, 99, style="fade")
        putc(img, [(R[j], LIME)], M38, 786, 1190, 99, style="fade")
        return img
    if f < SEC[6]:                                   # F luka kecil
        g = f - SEC[5]
        KICK(img, "GAMBARAN DARI GREENE", g, 170)
        put(img, [("LUKA ", OFF), ("KECIL.", LIME)], BEB(150), 86, 215, g - 3)
        if f < fs(19):
            pt = 0.15 if f < fs(18) else 0.15 + 0.85 * min((f - fs(18)) / max(1, fe(18) - fs(18)), 1)
            wound(img, g, pt)
            if f >= fs(18): putc(img, [("DIGARUK → MAKIN PARAH", OFF)], M800(42), W / 2, 1290, rel(f, 18), track=2, style="rise")
        else:
            pt = 1 + min((f - fs(19)) / max(1, fe(19) - fs(19)), 1)
            wound(img, g, pt)
            putc(img, [("DIBIARIN → SEMBUH SENDIRI", LIME)], M800(42), W / 2, 1290, rel(f, 19), track=2, style="rise")
        return img
    if f < SEC[7]:                                   # G kisah Chesterton
        g = f - SEC[6]
        KICK(img, "KISAH DI BUKU", g, 170)
        if f < fs(21):
            put(img, [("G.K. CHESTERTON", OFF)], BEB(120), 86, 215, g - 3)
            put(img, [("VS ", STEEL), ("GEORGE BERNARD SHAW", OFF)], BEB(90), 86, 335, g - 14)
            # Shaw's critiques piling up vs Chesterton silent
            for k in range(min(7, max(0, (g - 20) // 8))):
                yy = 560 + k * 92
                ImageDraw.Draw(img).rounded_rectangle([86, yy, 86 + 560 - (k % 3) * 90, yy + 64], radius=14, fill=(50, 50, 50, 255))
                put(img, [("KRITIK", STEEL)], M800(28), 110, yy + 14, 99, track=4, style="fade")
            putc(img, [("· · ·", LIME)], BEB(140), 870, 760, g - 30, style="fade")
            putc(img, [("DIEM AJA", LIME)], M800(32), 870, 920, g - 40, track=3, style="fade")
        elif f < fs(23):
            put(img, [("TEMENNYA ", OFF), ("PROTES.", LIME)], BEB(130), 86, 215, rel(f, 21))
            put(img, [("“Kok diem aja?”", STEEL)], font("Playfair.ttf", 70), 86, 420, rel(f, 21) - 4, style="rise")
        elif f < fs(24):
            put(img, [("CHESTERTON:", OFF)], BEB(130), 86, 215, rel(f, 22))
            qf = font("Playfair.ttf", 86)
            put(img, [("“Aku sudah", OFF)], qf, 86, 600, rel(f, 23), style="rise")
            put(img, [("menanggapinya.”", LIME)], qf, 86, 710, rel(f, 23) - 6, style="rise")
        else:
            put(img, [("CHESTERTON:", OFF)], BEB(130), 86, 215, 99)
            qf = font("Playfair.ttf", 86)
            put(img, [("“Aku sudah", OFF)], qf, 86, 600, 99)
            put(img, [("menanggapinya.”", LIME)], qf, 86, 710, 99)
            put(img, [("BUAT ORANG KAYAK SHAW,", OFF)], BEB(100), 86, 900, rel(f, 24))
            put(img, [("DIAM ", LIME), ("= JAWABAN PALING", OFF)], BEB(100), 86, 995, rel(f, 24) - 25)
            put(img, [("NYAKITIN.", OFF)], BEB(100), 86, 1090, rel(f, 24) - 45)
        return img
    if f < SEC[8]:                                   # H catatan
        g = f - SEC[7]
        KICK(img, "TAPI INGET", g, 380)
        put(img, [("INI BUAT", OFF)], BEB(160), 86, 425, rel(f, 26))
        put(img, [("HAL ", OFF), ("SEPELE.", LIME)], BEB(160), 86, 575, rel(f, 26) - 6)
        put(img, [("Bukan buat semua masalah.", OFF)], M42, 94, 790, rel(f, 27), style="rise")
        return img
    g = f - SEC[8]                                   # I CTA
    book_at(img, 560, W / 2, 1090 + 8 * math.sin(g / 14), rot=2 - g / 60)
    put(img, [("PERNAH NYESEL", OFF)], BEB(140), 86, 230, g)
    put(img, [("UDAH ", OFF), ("NGEBALES?", LIME)], BEB(140), 86, 365, g - 5)
    put(img, [("Cerita di komen. Save buat pengingat.", OFF)], M42, 94, 540, rel(f, 29), style="rise")
    return img

def frame(f):
    if f >= END0: return end_card(f - END0)
    img = scene(f); WM(img)
    for cut in CUTS:
        if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - cut) / 3)))))
    return img

if PREVIEW:
    if sys.argv[3] == "sec":
        print(SEC, END0, N); sys.exit()
    for f in map(int, sys.argv[3].split(",")): finish(frame(f), f).save(f"{D}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(finish(frame(f), f).tobytes())
    p.stdin.close(); p.wait()
