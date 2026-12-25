import os
"""Edu: Template latihan 3x seminggu — text + MINI IZZI mascot. Brand kit V1.2."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_h = open(os.path.join(_here, "hukum2.py")).read()
exec(_h[:_h.index("P2 = grade")])
SEC = [0, 120, 210, 420, 600, 810, 930, 1350, 1500]
END0 = 1650; N = 1710
CUTS = tuple(SEC[1:])


_ec = {}
def emo(img, k, h, cx, by, g):
    """sticker pose k; g = frames since this pose appeared (pop-in each change)."""
    if g < 0: return
    if k not in _ec: _ec[k] = Image.open(MS + f"e_{k}.png").convert("RGBA")
    src = _ec[k]
    s = back_out(min(g / 9, 1)); bob = 6 * math.sin(g / 10)
    hh = max(4, int(h * (0.55 + 0.45 * s))); ww = int(src.width * hh / src.height)
    m = src.resize((ww, hh), Image.LANCZOS).rotate(1.8 * math.sin(g / 15), Image.BICUBIC, expand=True)
    a = ease_out(min(g / 5, 1))
    if a < 1: m.putalpha(m.split()[3].point(lambda v: int(v * a)))
    img.alpha_composite(m, (int(cx - m.width / 2), int(by - m.height + bob)))

def seq(img, f0, f, steps, h, cx, by):
    """steps: list of (start_frame_rel, pose). Shows latest pose, re-popping on change."""
    g = f - f0; cur = None
    for st, k in steps:
        if g >= st: cur = (st, k)
    if cur: emo(img, cur[1], h, cx, by, g - cur[0])

def rows(img, items, g, y0=560, step=150, x0=380, wd=614):
    for i, (main, sub) in enumerate(items):
        t = g - 18 - i * 40
        if t < 0: continue
        k = ease_out(min(t / 10, 1)); x = x0 + int(60 * (1 - k)); y = y0 + i * step
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        act = (i == min(len(items) - 1, max(0, (g - 18) // 40)))
        d.rounded_rectangle([x, y, x + wd, y + 120], radius=24, fill=GRAPHITE + (int(255 * k),),
                            outline=(LIME if act else GRAPHITE) + (int(255 * k),), width=4)
        d.ellipse([x + 22, y + 28, x + 86, y + 92], fill=LIME + (int(255 * k),))
        img.alpha_composite(lay)
        putc(img, [(str(i + 1), CARBON)], BEB(56), x + 54, y + 32, 99, style="fade", alpha=k)
        put(img, [(main, OFF)], BEB(64), x + 108, y + (14 if sub else 30), 99, style="fade", alpha=k)
        if sub: put(img, [(sub, STEEL)], font("Mont600.ttf", 28), x + 110, y + 76, 99, style="fade", alpha=k)

def day(img, g, n, title, items):
    KICK(img, "TEMPLATE 3X SEMINGGU", g, 170)
    put(img, [(f"HARI {n}", LIME)], BEB(190), 86, 210, g - 2)
    put(img, [(title, OFF)], M800(44), 94, 430, g - 8, track=3, style="rise")
    rows(img, items, g)
    j = min(len(items) - 1, max(0, (g - 18) // 40))
    pose = ["n1", "n2", "n3", "jempol"][j]
    # mascot glides to the active row
    tj = g - 18 - j * 40; prev = max(0, j - 1)
    yy = 560 + (prev + (j - prev) * ease_out(min(max(tj, 0) / 10, 1))) * 150
    emo(img, pose, 320, 195, int(yy + 175), max(0, tj) if g >= 18 else -1)

RULES = [("2-3", "SET PER GERAKAN", "Waktu mepet? 2-3 set udah cukup."),
         ("6-10", "REPS GERAKAN COMPOUND", "Gerakan kecil: 10-15 reps."),
         ("CARDIO", "SETELAHNYA / HARI LAIN", "Kalau ada waktu."),
         ("60-90", "MENIT PER SESI", "Mau lebih cepet? Pake superset.")]

def scene(f):
    img = BG.copy()
    if f < SEC[1]:                                       # hook
        g = f
        KICK(img, "FIT AT 40 · TIPS", g - 2)
        put(img, [("SIBUK?", OFF)], BEB(170), 86, 205, g - 2)
        put(img, [("LATIHAN ", OFF), ("3X", LIME)], BEB(170), 86, 365, g - 16)
        put(img, [("SEMINGGU CUKUP.", OFF)], BEB(130), 86, 525, g - 30)
        seq(img, 0, g, [(10, "sibuk"), (40, "telp")], 420, 780, 1400)
        return img
    if f < SEC[2]:                                       # intro
        g = f - SEC[1]
        put(img, [("3 HARI.", OFF)], BEB(170), 86, 260, g)
        put(img, [("SEMUA OTOT ", OFF), ("KENA.", LIME)], BEB(130), 86, 420, g - 14)
        put(img, [("Contek template-nya", STEEL)], M42, 94, 590, g - 30, style="rise")
        emo(img, "jempol", 420, 780, 1400, g - 10)
        return img
    if f < SEC[3]:
        day(img, f - SEC[2], 1, "FULL BODY", [("SQUAT", ""), ("BENCH PRESS", ""), ("PULL-UP", "atau lat pulldown"), ("LEG CURL", "")]); return img
    if f < SEC[4]:
        day(img, f - SEC[3], 2, "KAKI & CORE", [("DEADLIFT", ""), ("SINGLE-LEG SQUAT", ""), ("CORE", "latihan perut")]); return img
    if f < SEC[5]:
        day(img, f - SEC[4], 3, "UPPER BODY", [("LAT PULLDOWN", "atau row"), ("BENCH PRESS", ""), ("SHOULDER", "bahu"), ("ARMS", "lengan")]); return img
    if f < SEC[6]:                                       # week strip
        g = f - SEC[5]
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
        emo(img, "santai", 400, 800, 1420, g - 30)
        return img
    if f < SEC[7]:                                       # rules
        g = f - SEC[6]; j = min(3, g // 105); h = g - j * 105
        big, mid, sub = RULES[j]
        KICK(img, f"ATURAN MAIN · {j + 1}/4", h, 170)
        put(img, [(big, LIME)], BEB(260), 86, 200, h - 2)
        put(img, [(mid, OFF)], BEB(100), 86, 470, h - 8)
        put(img, [(sub, OFF)], M42, 94, 600, h - 22, style="rise")
        emo(img, ["jempol", "tanya", "semangat", "sibuk"][j], 400, 790, 1400, h - 10)
        return img
    if f < SEC[8]:                                       # honest
        g = f - SEC[7]
        KICK(img, "INTINYA", g, 170)
        put(img, [("JUJUR SAMA", OFF)], BEB(150), 86, 215, g - 2)
        put(img, [("DIRI SENDIRI.", LIME)], BEB(150), 86, 355, g - 10)
        put(img, [("3x seminggu yang konsisten,", OFF)], M42, 94, 560, g - 35, style="rise")
        put(img, [("lebih baik dari rencana 6x", OFF)], M42, 94, 622, g - 50, style="rise")
        put(img, [("yang sering bolong.", LIME)], M42, 94, 684, g - 65, style="rise")
        seq(img, 0, g, [(20, "tanya"), (70, "love")], 420, 790, 1420)
        return img
    g = f - SEC[8]                                       # CTA
    put(img, [("LU LATIHAN", OFF)], BEB(140), 86, 215, g)
    put(img, [("BERAPA KALI", OFF)], BEB(140), 86, 345, g - 6)
    put(img, [("SEMINGGU?", LIME)], BEB(140), 86, 475, g - 12)
    put(img, [("Jawab di komen.", OFF)], M42, 94, 650, g - 30, style="rise")
    put(img, [("Save buat program minggu depan.", STEEL)], M42, 94, 712, g - 42, style="rise")
    emo(img, "semangat", 430, 790, 1400, g - 20)
    return img

CHIPT = os.environ.get("CHIP")
def chip2(img, g, dur, t2):
    a = ease_out(g / 8) * (1 - ease_out((g - (dur - 15)) / 12) if g > dur - 15 else 1)
    if a <= 0: return
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30)
    t1 = "MY SOUND"; t2 = "  " + t2 + " · @izzi_zean"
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
    if CHIPT and f < 150: chip2(img, f, 150, CHIPT)
    else: WM(img)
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
