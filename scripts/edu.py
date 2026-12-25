"""FIT AT 40 · EDUKASI: Manfaat latihan beban. 55s motion-graphic explainer, brand kit V1.1, timed to music_edu.wav."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_op = open(os.path.join(_here, "pushopen2.py")).read()
exec(_op[:_op.rindex("if PREVIEW:")])            # push.py + greene2 helpers, x-ray figure primitives, illus()
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
D = BASE + "/edu/"; os.makedirs(D, exist_ok=True)
M = lambda s: font("Mont600.ttf", s)
KICKER = "FIT AT 40 · EDUKASI"

# ---------------- exercise illustrations (panel-local 1000x900) ----------------
def ex_squat(d, m, p, lv):
    line(d, (230, 880), (820, 880), EQ2, 8)
    A = (520, 858)
    hip = (505 - 110 * p, 520 + 170 * p)
    lean = math.radians(8 + 34 * p); u = (math.sin(lean), -math.cos(lean)); n = (-math.cos(lean), -math.sin(lean))
    S = add(hip, u, 235)
    # far leg (dim)
    K2 = ik(add(hip, (-12, 0)), (498, 858), TH, SH, lambda e: e[0]); limb(d, [add(hip, (-12, 0)), K2, (498, 858)], [60, 46], DIM)
    capsule(d, S, hip, 116, **BODY)
    capsule(d, S, add(S, u, 45), 40, **BODY); circle(d, add(add(S, u, 88), (14, 0)), 44, **BODY)
    K = ik(hip, A, TH, SH, lambda e: e[0])
    limb(d, [hip, K, A], [64, 48], BODY); capsule(d, A, (578, 866), 24, **BODY)
    bar = add(add(S, n, 42), u, -14)
    E = ik(S, add(bar, (20, 6)), UA, FA, lambda e: e[1]); limb(d, [S, E, add(bar, (20, 6))], [42, 34], BODY)
    circle(d, bar, 74, fill=(60, 60, 60, 235), outline=(170, 170, 170, 255), width=4 * SS); circle(d, bar, 20, fill=(150, 150, 150, 255))
    # muscles: quads (front of thigh) + glutes
    v = ((K[0] - hip[0]) / TH, (K[1] - hip[1]) / TH); cand = [(-v[1], v[0]), (v[1], -v[0])]
    nf = max(cand, key=lambda c: c[0] - c[1])
    capsule(m, add(lerp(hip, K, .22), nf, 14), add(lerp(hip, K, .88), nf, 14), 40, LIME + (int(240 * lv),), None, 0)
    circle(m, add(hip, n, 34), 36, fill=LIME + (int(220 * lv),))
    capsule(m, add(lerp(S, hip, .45), u, 0), add(lerp(S, hip, .85), u, 0), 30, LIME + (int(110 * lv),), None, 0)

def ex_bench(d, m, p, lv):
    line(d, (200, 880), (820, 880), EQ2, 8)
    capsule(d, (250, 660), (650, 660), 34, (90, 90, 90, 255), None, 0)
    for x in (300, 600): line(d, (x, 676), (x, 875), EQ2, 10)
    S, Hp = (345, 606), (585, 606)
    limb(d, [Hp, (705, 600), (715, 860)], [60, 46], DIM)
    capsule(d, (320, 606), Hp, 110, **BODY)
    capsule(d, S, (300, 600), 40, **BODY); circle(d, (258, 598), 44, **BODY)
    limb(d, [Hp, (730, 615), (748, 862)], [64, 48], BODY); capsule(d, (748, 862), (800, 866), 24, **BODY)
    H = lerp((392, 498), (362, 300), p)
    E = ik(S, H, UA, FA, lambda e: e[1] + 0.4 * e[0])
    limb(d, [S, E, H], [44, 36], BODY)
    circle(d, H, 62, fill=(60, 60, 60, 235), outline=(170, 170, 170, 255), width=4 * SS); circle(d, H, 18, fill=(150, 150, 150, 255))
    capsule(m, (372, 566), (470, 568), 42, LIME + (int(240 * lv),), None, 0)
    circle(m, S, 24, fill=LIME + (int(190 * lv),))
    capsule(m, lerp(S, E, .25), lerp(S, E, .85), 24, LIME + (int(150 * lv),), None, 0)

def ex_pullup(d, m, p, lv):
    for x in (215, 785): line(d, (x, 50), (x, 880), EQ, 14)
    line(d, (195, 118), (805, 118), (170, 170, 170, 255), 12)
    sh_y = 398 - 165 * p
    Sl, Sr = front_body(d, cx=500, sh_y=sh_y, hip_y=sh_y + 235)
    for S, H in ((Sl, (330, 120)), (Sr, (670, 120))):
        E = ik(S, H, UA, FA, lambda e: abs(e[0] - 500))
        limb(d, [S, E, H], [44, 36], BODY); circle(d, H, 18, fill=EQ)
        capsule(m, lerp(S, E, .2), lerp(S, E, .85), 26, LIME + (int(150 * lv),), None, 0)
    for s in (-1, 1):
        poly(m, [(500 + s * 112, sh_y + 30), (500 + s * 104, sh_y + 150), (500 + s * 76, sh_y + 215), (500 + s * 58, sh_y + 120), (500 + s * 70, sh_y + 40)],
             fill=LIME + (int(240 * lv),))

EXS = [("SQUAT", "SQUAT", "PAHA · BOKONG · CORE", "Kuat buat jongkok-berdiri sehari-hari.", ex_squat),
       ("BENCH PRESS", "BENCH", "DADA · BAHU DEPAN · TRISEP", "Dorongan dasar buat badan atas.", ex_bench),
       ("PULL UP", "PULL", "PUNGGUNG (LATS) · BISEP", "Tarik badan sendiri. Punggung & genggaman.", ex_pullup)]

# ---------------- UI helpers ----------------
def layer(): L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def kicker(img, txt, g, y=150): put(img, [(txt, LIME)], font("Mont800.ttf", 30), 94, y, g, track=4, style="rise")
def source(img, txt, g, y=1348):
    put(img, [("Sumber: ", STEEL), (txt, STEEL)], font("Mont500.ttf", 26), 94, y, g, style="fade")
def panel(img, g, y0, y1):
    k = ease_out(g / 8); L, d = layer()
    d.rounded_rectangle([70, y0, 1010, y1], radius=36, fill=GRAPHITE + (int(225 * k),), outline=(70, 70, 70, int(255 * k)), width=2)
    img.alpha_composite(L)

# ---------------- scenes ----------------
def sc_hook(img, g):
    kicker(img, KICKER, g)
    put(img, [("UMUR 30+,", OFF)], BEB(150), 86, 200, g - 2)
    put(img, [("OTOT LU ", OFF), ("NYUSUT.", LIME)], BEB(150), 86, 345, g - 8)
    put(img, [("3–8% tiap 10 tahun kalau gak dilatih.", OFF)], M(40), 94, 520, g - 18, style="rise")
    # schematic chart
    x0, x1, yt, yb = 130, 950, 700, 1180
    k = ease_out((g - 24) / 50)
    L, d = layer()
    a = int(255 * ease_out((g - 20) / 10))
    d.line([(x0, yb), (x1, yb)], fill=(90, 90, 90, a), width=3); d.line([(x0, yt - 20), (x0, yb)], fill=(90, 90, 90, a), width=3)
    pts_dn = [(x0 + (x1 - x0) * t, yt + 40 + (yb - yt - 90) * (t ** 1.25)) for t in [i / 60 for i in range(61)]]
    pts_up = [(x0 + (x1 - x0) * t, yt + 40 + 70 * t) for t in [i / 60 for i in range(61)]]
    nn = max(2, int(61 * k))
    if g > 24:
        d.line(pts_dn[:nn], fill=STEEL + (255,), width=8, joint="curve")
        if g > 60: d.line(pts_up[:max(2, int(61 * ease_out((g - 60) / 40)))], fill=LIME + (255,), width=8, joint="curve")
    img.alpha_composite(L)
    for i, age in enumerate((30, 40, 50, 60)):
        putc(img, [(str(age), STEEL)], BEB(44), x0 + (x1 - x0) * i / 3, yb + 18, g - 20 - i * 2)
    put(img, [("massa otot", STEEL)], M(26), x0 + 12, yt - 40, g - 22, style="fade")
    put(img, [("ILUSTRASI", (110, 110, 110))], font("Mont800.ttf", 22), x1 - 130, yt - 40, g - 22, track=3, style="fade")
    if g > 70: put(img, [("tanpa latihan", STEEL)], M(30), 640, yb - 120, g - 70, style="fade")
    if g > 100: put(img, [("dengan latihan beban", LIME)], M(30), 600, yt + 2, g - 100, style="fade")
    putc(img, [("UMUR", STEEL)], font("Mont800.ttf", 22), (x0 + x1) / 2, yb + 75, g - 30, track=4, style="fade")
    source(img, "Westcott 2012 · Volpi dkk., NIH", g - 30, 1330)

def sc_solusi(img, g):
    kicker(img, KICKER, g + 99)
    put(img, [("SOLUSINYA?", OFF)], BEB(170), 86, 560, g)
    put(img, [("LATIHAN ", OFF), ("BEBAN.", LIME)], BEB(170), 86, 730, g - 8)
    put(img, [("Mulai dari 3 gerakan dasar ini.", OFF)], M(42), 94, 930, g - 20, style="rise")

def sc_ex(img, i, g):
    name, hl, mus, line1, fn = EXS[i]
    kicker(img, KICKER, g + 99)
    put(img, [("3 GERAKAN DASAR", OFF), (f"  ·  {i + 1:02d}/03", STEEL)], BEB(54), 94, 190, g + 99 if i else g)
    runs = []
    for wd in name.split(" "): runs += [(wd, LIME if wd == hl else OFF), (" ", OFF)]
    put(img, runs[:-1], BEB(150), 88, 250, g)
    put(img, [("OTOT: ", STEEL), (mus, OFF)], M(32), 94, 405, g - 4, style="rise")
    illus(img, fn, g, ease_out(g / 7))
    put(img, [(line1, OFF)], M(36), 94, 1460, g - 10, style="rise")

BEN = [
    ("MANFAAT 01 · KOMPOSISI TUBUH", "10 MINGGU", "latihan beban bisa ngasih:",
     [("+1,4 kg", "massa tanpa lemak"), ("+7%", "metabolisme istirahat"), ("−1,8 kg", "lemak")], None, "Westcott 2012 · Current Sports Medicine Reports"),
    ("MANFAAT 02 · UMUR PANJANG", "10–17%", "risiko lebih rendah untuk:",
     [("•", "kematian dini"), ("•", "penyakit jantung"), ("•", "kanker & diabetes")], "*studi observasi: dikaitkan, bukan dijamin", "Momma dkk. 2022 · Br J Sports Med (16 studi)"),
    ("MANFAAT 03 · TULANG", "+1–3%", "kepadatan tulang naik",
     [("•", "tulang lebih kuat"), ("•", "makin penting seiring umur")], "*hasil dari beberapa studi", "Westcott 2012 · Current Sports Medicine Reports"),
    ("MANFAAT 04 · JANTUNG & GULA DARAH", "JANTUNG", "latihan beban bisa bantu:",
     [("TURUN", "tekanan darah istirahat"), ("TURUN", "kolesterol jahat (LDL)"), ("NAIK", "sensitivitas insulin")], None, "Westcott 2012 · Current Sports Medicine Reports"),
    ("MANFAAT 05 · MENTAL", "33 UJI KLINIS", "latihan beban dikaitkan dengan:",
     [("TURUN", "gejala depresi (signifikan)"), ("2025", "80 uji klinis lain: hasilnya sejalan")], None, "Gordon dkk. 2018 · JAMA Psychiatry · JAMA Netw Open 2025"),
]

def sc_benefit(img, j, g):
    kick, big, sub, rows, note, src = BEN[j]
    kicker(img, kick, g, 170)
    panel(img, g, 250, 1330)
    put(img, [(big, LIME)], BEB(200 if len(big) < 10 else 150), 120, 300, g - 3)
    put(img, [(sub, OFF)], M(42), 124, 540 if len(big) < 10 else 490, g - 10, style="rise")
    y = 660
    for r, (a, b) in enumerate(rows):
        gg = g - 18 - r * 8
        if gg < 0: continue
        k = ease_out(gg / 8)
        L, d = layer(); d.line([(124, y + 118), (956, y + 118)], fill=(70, 70, 70, int(255 * k)), width=2); img.alpha_composite(L)
        if a: put(img, [(a, LIME)], BEB(96), 124, y, gg)
        put(img, [(b, OFF)], M(40), 124 + (250 if len(a) > 2 else 90 if a else 0), y + 32, gg - 2, style="rise")
        y += 140
    if note: put(img, [(note, STEEL)], M(26), 124, 1260, g - 40, style="fade")
    source(img, src, g - 30)
    # progress dots
    L, d = layer()
    for q in range(5):
        x = 94 + q * 40; d.ellipse([x, 1460, x + 18, 1478], fill=(LIME if q <= j else (70, 70, 70)) + (255,))
    img.alpha_composite(L)

def sc_dose(img, g):
    kicker(img, "BERAPA BANYAK?", g, 170)
    put(img, [("2X", LIME), (" SEMINGGU.", OFF)], BEB(190), 86, 240, g - 2)
    put(img, [("Latih semua otot besar.", OFF)], M(44), 94, 470, g - 10, style="rise")
    put(img, [("Squat, bench press, pull up udah nutup banyak.", STEEL)], M(34), 94, 535, g - 14, style="rise")
    panel(img, g - 20, 680, 1100)
    put(img, [("30–60", LIME)], BEB(200), 120, 720, g - 24)
    put(img, [("menit / minggu", OFF)], M(44), 124, 940, g - 30, style="rise")
    put(img, [("= manfaat terbesar di studi BJSM 2022", STEEL)], M(30), 124, 1010, g - 34, style="rise")
    source(img, "WHO 2020 Guidelines · Momma dkk. 2022", g - 30, 1160)

def sc_cta(img, g):
    kicker(img, KICKER, g + 99)
    put(img, [("SIMPAN", LIME), (" VIDEO INI.", OFF)], BEB(150), 86, 560, g)
    put(img, [("Kirim ke temen yang masih bilang", OFF)], M(42), 94, 740, g - 10, style="rise")
    put(img, [("\"nanti aja\".", LIME)], M(42), 94, 800, g - 14, style="rise")
    put(img, [("Bukan saran medis. Punya kondisi kesehatan? Konsultasi dokter dulu.", STEEL)], M(24), 94, 1330, g - 20, style="fade")

TL = [(0, 150, "hook"), (150, 225, "solusi")] + [(225 + 150 * i, 375 + 150 * i, ("ex", i)) for i in range(3)] + \
     [(675 + 135 * j, 810 + 135 * j, ("ben", j)) for j in range(5)] + [(1350, 1500, "dose"), (1500, 1590, "cta")]
END0, N = 1590, 1650

def frame(f):
    if f >= END0: return end_card(f - END0)
    for a, b, sc in TL:
        if a <= f < b: break
    g = f - a; img = BG.copy()
    if sc == "hook": sc_hook(img, g)
    elif sc == "solusi": sc_solusi(img, g)
    elif sc == "dose": sc_dose(img, g)
    elif sc == "cta": sc_cta(img, g)
    elif sc[0] == "ex": sc_ex(img, sc[1], g)
    else: sc_benefit(img, sc[1], g)
    WM(img)
    if g < 3 and f > 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - g / 3)))))
    return img

if PREVIEW:
    for f in map(int, sys.argv[3].split(",")): finish(frame(f), f).save(f"{D}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(finish(frame(f), f).tobytes())
    p.stdin.close(); p.wait()
