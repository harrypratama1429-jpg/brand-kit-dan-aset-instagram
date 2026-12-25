"""AI TIPS: males baca buku tebel? (~40s). Screen recording in a card, brand kit V1.1."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
D = BASE + "/book/"
SW, SH = 384, 832
CX, CY, CWD, CHT = 90, 560, 900, 1000          # card on canvas
WIN_H = SW * CHT / CWD                          # source window height (427 px)

def seg(t0, t1, n):
    """n frames covering source t0..t1 (sped up)."""
    k = (t1 - t0) / (n / 30)
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0 + 0.2:.3f}", "-i", D + "b.mp4",
                                   "-vf", f"setpts=PTS/{k:.4f},fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
    return [Image.fromarray(fr[min(i, len(fr) - 1)]) for i in range(n)]

MASK = Image.new("L", (CWD, CHT), 0); ImageDraw.Draw(MASK).rounded_rectangle([0, 0, CWD - 1, CHT - 1], radius=36, fill=255)
def card(src, cy, zoom=1.0):
    h = WIN_H / zoom; w = SW / zoom
    y0 = min(max(cy - h / 2, 0), SH - h); x0 = (SW - w) / 2
    return src.resize((CWD, CHT), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=2))

BG = Image.new("RGBA", (W, H), CARBON + (255,))
_d = ImageDraw.Draw(BG)
_d.rounded_rectangle([CX - 4, CY - 4, CX + CWD + 3, CY + CHT + 3], radius=40, fill=GRAPHITE + (255,) if "GRAPHITE" in dir() else (41, 41, 41, 255))

def compose(src, cy, zoom, f):
    img = BG.copy()
    c = card(src, cy, zoom).convert("RGBA"); c.putalpha(MASK)
    img.alpha_composite(c, (CX, CY))
    return img

# (start, n, t0, t1, cy0, cy1, zoom)
SEQ = [
    (0,   90,  46.0, 46.0,  215, 215, 1.0),     # hook: freeze, cover + prompt
    (90,  180, 10.0, 44.0,  330, 330, 1.0),     # typing the prompt
    (270, 360, 46.0, 90.0,  330, 330, 1.0),     # response scroll
    (630, 240, 90.0, 172.0, 300, 300, 1.0),     # habit tracker
    (870, 120, 172.0, 180.0, 330, 330, 1.0),    # final
    (990, 120, 179.0, 179.0, 330, 330, 1.0),    # CTA (freeze)
]
END0, N = 1110, 1200

KICK = lambda img, txt, g: put(img, [(txt, LIME)], font("Mont800.ttf", 34), 94, 150, g, track=4, style="rise")
def text_for(f, img):
    if f < 90:
        KICK(img, "FIT AT 40 · AI TIPS", f - 2)
        put(img, [("MALES BACA", OFF)], BEB(150), 86, 195, f - 4)
        put(img, [("BUKU TEBEL?", LIME)], BEB(150), 86, 340, f - B)
        return
    steps = [(90, 270, "01 / 03", [("FOTO ", OFF), ("COVER", LIME), (" BUKUNYA", OFF)], ["Ketik: rangkum buku ini +", "urutan bacanya mulai dari mana."]),
             (270, 630, "02 / 03", [("DAPET ", OFF), ("STEP BY STEP", LIME)], ["Isi buku + baca mulai", "dari bab mana dulu."]),
             (630, 870, "03 / 03", [("BONUS: ", OFF), ("HABIT TRACKER", LIME)], ["30 hari, biar isi bukunya", "langsung dipraktikkan."])]
    for a, b, num, head, sub in steps:
        if a <= f < b:
            g = f - a
            KICK(img, num, g)
            put(img, head, BEB(120), 86, 195, g - 3)
            for j, line in enumerate(sub):
                put(img, [(line, OFF)], font("Mont600.ttf", 42), 94, 345 + j * 56, g - B - 4 * j, style="rise")
            return
    if f < 990:
        g = f - 870
        KICK(img, "HASILNYA", g)
        put(img, [("SEMUA CUMA", OFF)], BEB(120), 86, 195, g - 3)
        put(img, [("±3 MENIT.", LIME)], BEB(120), 86, 320, g - B)
    elif f < 1110:
        g = f - 990
        put(img, [("AI BANTU MULAI,", OFF)], BEB(120), 86, 150, g)
        put(img, [("BUKAN GANTI BACA.", LIME)], BEB(120), 86, 275, g - B)
        put(img, [("Buku apa yang mau lu coba? Komen.", OFF)], font("Mont600.ttf", 40), 94, 430, g - 3 * B, style="rise")

def frames():
    for (st, n, t0, t1, cy0, cy1, zm) in SEQ:
        srcs = seg(t0, t0 + 0.05, 1) if t1 == t0 else seg(t0, t1, n)
        for i in range(n):
            f = st + i
            img = compose(srcs[min(i, len(srcs) - 1)], cy0 + (cy1 - cy0) * i / n, zm, f)
            text_for(f, img)
            put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 28), 94, 1585, 99, alpha=0.7, style="fade")
            yield f, img
    for g in range(N - END0): yield END0 + g, end_card(g)

if PREVIEW:
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{D}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
