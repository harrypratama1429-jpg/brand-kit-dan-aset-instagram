"""AI TIPS #2: 48 Laws of Power — 1 hukum (Hukum 36). Brand kit V1.1."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
D = BASE + "/rg/"
GRAPHITE = (41, 41, 41)

# ---- source ----
raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", D + "v.mp4", "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
SRC = np.frombuffer(raw, np.uint8).reshape(-1, 1024, 576, 3)
NS = len(SRC)
_g = {}
def sf(i):
    i = int(min(max(i, 0), NS - 1))
    if i not in _g: _g[i] = grade(SRC[i])
    return _g[i]
COVER = grade(np.asarray(Image.open(D + "img.jpg").convert("RGB")))
FREEZE = sf(177)                                        # Hukum 36 page

def darkblur(im, r=18, dark=0.55):
    b = place(im, 1.0, 0.5, 0.5).filter(ImageFilter.GaussianBlur(r)).convert("RGBA")
    b.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * dark),)))
    return b
OV2 = grad(0.92, 1000, 0.85, 800)

# card with the Hukum 36 page
CW, CH = 900, 1036
CMASK = Image.new("L", (CW, CH), 0); ImageDraw.Draw(CMASK).rounded_rectangle([0, 0, CW - 1, CH - 1], radius=36, fill=255)
def page_card(z):
    x0, y0, w, h = 70, 240, 480, 552
    w2, h2 = w / z, h / z; cx, cy = 270, 420               # zoom towards title
    bx = min(max(cx - w2 / 2, x0), x0 + w - w2); by = min(max(cy - h2 / 2, y0), y0 + h - h2)
    c = FREEZE.resize((CW, CH), Image.LANCZOS, box=(bx, by, bx + w2, by + h2)).filter(ImageFilter.UnsharpMask(2, 70, 2)).convert("RGBA")
    c.putalpha(CMASK); return c
FREEZE_BG = darkblur(FREEZE, 22, 0.6)

def cover_full(z, cy=0.48):
    return place(COVER, z, 0.5, cy).convert("RGBA")

def wrap(text, f, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); out, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) > maxw and cur: out.append(cur); cur = w_
        else: cur = t
    return out + [cur]

KICK = lambda img, txt, g, y=150: put(img, [(txt, LIME)], font("Mont800.ttf", 34), 94, y, g, track=4, style="rise")
M42 = font("Mont600.ttf", 42)

S1, S2, S3, S4, S5, S6, S7, END0, N = 0, 75, 195, 435, 555, 735, 915, 1035, 1095

def scene(f):
    if f < S2:                                          # hook: page flip, full bleed
        g = f - S1
        img = place(sf(g), 1.0 + snapz(g, 0.25, 8), 0.5, 0.5).convert("RGBA"); img.alpha_composite(OV)
        KICK(img, "AI TIPS · BEDAH BUKU", g - 2)
        put(img, [("48 HUKUM.", OFF)], BEB(170), 86, 195, g - 3)
        put(img, [("GW AMBIL SATU.", LIME)], BEB(170), 86, 360, g - B)
        return img
    if f < S3:                                          # cover
        g = f - S2
        img = cover_full(1.0 + 0.10 * g / (S3 - S2) + snapz(g, 0.12, 6)); img.alpha_composite(OV2)
        KICK(img, "BUKU MINGGU INI", g)
        put(img, [("TEBEL. WAKTU", OFF)], BEB(130), 86, 195, g - 3)
        put(img, [("SEDIKIT.", LIME)], BEB(130), 86, 320, g - B)
        put(img, [("48 Laws of Power · Robert Greene", OFF)], M42, 94, 1290, g - 2 * B, style="rise")
        put(img, [("Biar AI yang bantu mulai dari mana.", STEEL)], font("Mont600.ttf", 38), 94, 1350, g - 3 * B, style="rise")
        return img
    if f < S4:                                          # AI steps
        g = f - S3
        img = darkblur(sf(75 + g * 0.45), 16, 0.6)
        steps = [(0, 60, "01 / 03", [("FOTO ", OFF), ("COVER", LIME)], ["Upload ke AI (gw pakai Claude)."], None),
                 (60, 180, "02 / 03", [("KETIK ", OFF), ("INI:", LIME)], [],
                  "Rangkum 48 hukum di buku ini jadi poin singkat. Pilih 3 yang paling relevan buat kehidupan sehari-hari, jelasin + kasih contohnya."),
                 (180, 240, "03 / 03", [("BACA ", OFF), ("BAB-NYA", LIME)], ["Langsung buka hukum yang", "dipilih. Gak harus dari halaman 1."], None)]
        for a, b, num, head, sub, prompt in steps:
            if a <= g < b:
                h = g - a
                KICK(img, num, h, 360)
                put(img, head, BEB(150), 86, 405, h - 3)
                for j, line in enumerate(sub):
                    put(img, [(line, OFF)], M42, 94, 600 + j * 58, h - B - 4 * j, style="rise")
                if prompt:
                    lines = wrap(prompt, font("Mont600.ttf", 44), 780)
                    bh = 60 + 66 * len(lines)
                    if h >= 8:
                        k = ease_out((h - 8) / 8)
                        box = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
                        bd.rounded_rectangle([86, 610, 994, 610 + bh], radius=28, fill=GRAPHITE + (int(235 * k),))
                        bd.rectangle([86, 640, 94, 580 + bh], fill=LIME + (int(255 * k),))
                        img.alpha_composite(box)
                    shown = int(max(0, h - 12) * 4.0)          # typewriter, ~66 chars/s
                    left = shown
                    for j, line in enumerate(lines):
                        if left <= 0: break
                        put(img, [(line[:left], OFF)], font("Mont600.ttf", 44), 130, 640 + j * 66, 99, style="fade")
                        left -= len(line) + 1
        return img
    if f < S5:                                          # Hukum 36 page
        g = f - S4
        img = FREEZE_BG.copy()
        img.alpha_composite(page_card(1.0 + 0.35 * ease_out(g / 110)), (90, 620))
        KICK(img, "YANG PALING NAMPAR GW", g, 360)
        put(img, [("HUKUM ", OFF), ("36", LIME)], BEB(170), 86, 400, g - 3)
        return img
    if f < S6:                                          # the quote
        g = f - S5
        img = FREEZE_BG.copy(); img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (150,)))
        KICK(img, "48 LAWS OF POWER · HUKUM 36", g, 520)
        qf = font("Playfair.ttf", 74)
        lines = [[("“Sepelekan hal-hal", OFF)], [("yang tidak dapat", OFF)], [("Anda miliki:", OFF)],
                 [("mengabaikannya", LIME)], [("adalah pembalasan", OFF)], [("terbaik.”", OFF)]]
        for j, ln in enumerate(lines):
            put(img, ln, qf, 86, 590 + j * 100, g - 6 - j * 9, style="rise")
        put(img, [("— Robert Greene", STEEL)], font("Mont600.ttf", 38), 94, 1230, g - 70, style="rise")
        return img
    if f < S7:                                          # versi gw
        g = f - S6
        img = darkblur(sf(200 + g * 0.4), 16, 0.62)
        KICK(img, "MAKSUDNYA", g, 360)
        put(img, [("MAKIN DIPERHATIIN,", OFF)], BEB(125), 86, 405, g - 3)
        put(img, [("MAKIN BESAR.", OFF)], BEB(125), 86, 525, g - 3 - B // 2)
        put(img, [("MAKIN DICUEKIN,", OFF)], BEB(125), 86, 690, g - 45)
        put(img, [("MAKIN KECIL.", LIME)], BEB(125), 86, 810, g - 45 - B // 2)
        put(img, [("Contoh: komentar nyinyir, gosip,", OFF)], M42, 94, 990, g - 95, style="rise")
        put(img, [("hal yang emang gak bisa lu dapet.", OFF)], M42, 94, 1048, g - 99, style="rise")
        put(img, [("Gak semua hal perlu ditanggepin.", STEEL)], M42, 94, 1150, g - 120, style="rise")
        return img
    g = f - S7                                          # CTA
    img = cover_full(1.18 - 0.06 * g / (END0 - S7), 0.55)
    img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (175,))); img.alpha_composite(OV2)
    put(img, [("BUKU APA YANG", OFF)], BEB(130), 86, 360, g)
    put(img, [("HARUS GW ", OFF), ("BEDAH", LIME)], BEB(130), 86, 485, g - 4)
    put(img, [("BERIKUTNYA?", OFF)], BEB(130), 86, 610, g - 8)
    put(img, [("Komen di bawah. Save buat nanti.", OFF)], M42, 94, 790, g - 2 * B, style="rise")
    return img

def frames():
    for f in range(END0):
        img = scene(f); WM(img)
        if f in (S2, S4, S5, S7):
            pass
        for cut in (S2, S3, S4, S5, S6, S7):
            if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - cut) / 3)))))
        yield f, img
    for g in range(N - END0): yield END0 + g, end_card(g)

def cover():
    img = cover_full(1.0, 0.62); img.alpha_composite(grad(0.96, 1100, 0.6, 500))
    put(img, [("AI TIPS · BEDAH BUKU", LIME)], font("Mont800.ttf", 34), 94, 150, 99, track=4)
    put(img, [("48 HUKUM.", OFF)], BEB(190), 86, 195, 99)
    put(img, [("GW AMBIL SATU.", LIME)], BEB(190), 86, 380, 99)
    WM(img); return img.convert("RGB")

if PREVIEW:
    if sys.argv[3] == "cover":
        cover().save(sys.argv[2], quality=92); sys.exit()
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{D}pv_{f:04d}.jpg", quality=85)
        if f > max(want): break
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
