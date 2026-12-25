"""Minggu: "Kenapa gw latihan" — VO user + foto/footage + subtitle brand kit. ~35s."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "real3x.py")).read()
exec(_s[:_s.index("# (start, n, src")])
END0 = 1000; N = END0 + 60
CHIPT = "Original Instrumental"
T = lambda s: int(round(s * 30))

# subtitles in VIDEO time (audio - 1.6s); (start, end, [(text, colour)...])
SUBS = [
    (0.45, 3.9,  [("Gw mulai latihan gym itu umur ", OFF), ("23.", LIME)]),
    (4.45, 6.3,  [("Ada beberapa alasan.", OFF)]),
    (6.8,  9.7,  [("Yang pertama, karena gw ", OFF), ("pernah sakit.", LIME)]),
    (10.25, 13.3, [("Yang kedua, gw liat ", OFF), ("Om Deddy Corbuzier.", LIME)]),
    (13.7, 17.2, [("Yang ketiga, ya karena gw ", OFF), ("pengen badan bagus.", LIME)]),
    (17.8, 21.2, [("Tapi itu dulu. Sekarang gw cuma mau satu.", OFF)]),
    (21.3, 22.3, [("Yang penting, ", OFF), ("sehat.", LIME)]),
    (22.3, 26.8, [("Dan sampai sekarang, gw ", OFF), ("gak pernah berhenti", LIME), (" lho.", OFF)]),
    (27.1, 30.2, [("Karena buat gw, olahraga itu ", OFF), ("mood booster.", LIME)]),
    (30.45, 33.2, [("Lo sendiri, latihan untuk apa?", OFF)]),
]

# (start, n, src, ss, z0, z1, cx, cy, kind)
EDL = [
    (0,   130, "p3.jpg", 0,    1.22, 1.32, 0.5, 0.6,  "hook"),
    (130,  70, "v1.mp4", 5.8,  1.00, 1.05, 0.5, 0.55, "alasan"),
    (200, 100, "p1.jpg", 0,    1.00, 1.08, 0.35, 0.6, "sakit"),
    (300, 105, "v3.mp4", 44.0, 1.15, 1.22, 0.45, 0.6, "deddy"),
    (405, 115, "v4.mp4", 22.0, 1.10, 1.16, 0.35, 0.5, "bagus"),
    (520, 120, "p2.jpg", 0,    1.00, 1.08, 0.55, 0.45, "dulu"),
    (640, 170, "v5.mp4", 17.0, 1.08, 1.16, 0.5, 0.55, "sehat"),
    (810,  90, "v1.mp4", 14.5, 1.00, 1.10, 0.5, 0.5,  "mood"),
    (900, 100, "p3.jpg", 0,    1.14, 1.20, 0.5, 0.66, "cta"),
]
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)

def wrap(parts, f, maxw):
    """split coloured parts into lines of words."""
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    words = [(w, c) for t, c in parts for w in t.split(" ") if w]
    lines, cur, cw = [], [], 0
    for w, c in words:
        ww = d.textlength(w + " ", font=f)
        if cur and cw + ww > maxw: lines.append(cur); cur, cw = [], 0
        cur.append((w, c)); cw += ww
    if cur: lines.append(cur)
    out = []
    for ln in lines:                     # merge same-colour neighbours
        m = []
        for w, c in ln:
            if m and m[-1][1] == c: m[-1] = (m[-1][0] + " " + w, c)
            else: m.append((w if not m else " " + w, c) if m else (w, c))
        out.append(m)
    return out

SUBF = font("Mont800.ttf", 46)
def subtitle(img, f):
    t = f / 30
    for a, b, parts in SUBS:
        if a <= t < b:
            g = f - T(a)
            lines = wrap(parts, SUBF, 900)
            y0 = 1170
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            k = ease_out(min(g / 5, 1))
            d.rounded_rectangle([60, y0 - 18, W - 60, y0 + 70 * len(lines) + 8], radius=26, fill=CARBON + (int(190 * k),))
            img.alpha_composite(lay)
            for i, ln in enumerate(lines):
                put(img, ln, SUBF, 86, y0 + i * 70, g, style="fade")
            return

def head(img, kind, g, f):
    KICK(img, "FIT AT 40 · CERITA GW", f, 170)
    big = lambda parts, y, d=0, s=150: put(img, parts, BEB(s), 86, y, g - d)
    if kind == "hook":   big([("UMUR ", OFF), ("23.", LIME)], 220, 0, 200)
    elif kind == "alasan": big([("ALASANNYA?", OFF)], 220)
    elif kind == "sakit": big([("01", LIME)], 220); big([("PERNAH SAKIT.", OFF)], 370, 6, 130)
    elif kind == "deddy": big([("02", LIME)], 220); big([("LIAT DEDDY", OFF)], 370, 6, 130); big([("CORBUZIER.", OFF)], 490, 10, 130)
    elif kind == "bagus": big([("03", LIME)], 220); big([("PENGEN BADAN", OFF)], 370, 6, 130); big([("BAGUS.", OFF)], 490, 10, 130)
    elif kind == "dulu": big([("ITU ", OFF), ("DULU.", LIME)], 220)
    elif kind == "sehat":
        if f < T(22.3): big([("SEKARANG:", OFF)], 220); put(img, [("SEHAT.", LIME)], BEB(200), 86, 370, f - T(21.3))
        else:
            h = f - T(22.3)
            put(img, [("GAK PERNAH", OFF)], BEB(150), 86, 220, h); put(img, [("BERHENTI.", LIME)], BEB(150), 86, 370, h - 6)
    elif kind == "mood": big([("MOOD", OFF)], 220); big([("BOOSTER.", LIME)], 370, 6)
    elif kind == "cta":
        big([("LU LATIHAN", OFF)], 220, 0, 130); big([("BUAT ", OFF), ("APA?", LIME)], 345, 6, 130)
        put(img, [("Jawab di komen. Follow buat cerita FIT AT 40 berikutnya.", OFF)], font("Mont600.ttf", 30), 94, 480, g - 20, style="rise")
        emo(img, "tanya", 330, 880, 1620, g - 10)

def frames():
    for (st, n, src, ss, z0, z1, cx, cy, kind) in EDL:
        if src.endswith(".jpg"): seg = None; ph = photo(src)
        else: seg = read_seg(src, ss, n)
        for i in range(n):
            f = st + i; t = i / n
            im = ph if seg is None else seg[i]
            img = place(im, z0 + (z1 - z0) * t + snapz(i, 0.08, 6), cx, cy).convert("RGBA")
            if kind == "sakit":   # muted, darker memory
                gray = img.convert("L").convert("RGBA"); img = Image.blend(img, gray, 0.6)
            img.alpha_composite(OV_TOP)
            head(img, kind, i, f)
            subtitle(img, f)
            if f < 120: chip2(img, f, 120, CHIPT)
            else: WM(img)
            for cut in CUTS:
                if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - (f - cut) / 3)))))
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
