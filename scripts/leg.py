"""DAILY GRIND: Jangan skip leg day — benefits Reels (~40s), brand kit V1.1. Reuses push.py helpers."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
from PIL import ImageOps
CL = BASE + "/leg/"

# privacy: background person in l3 (source px, 464x832) — fixed region, she stays on the treadmill
BLUR_L3 = []  # she is always seen from behind (treadmill); no face visible
_read_seg = read_seg
def read_seg2(clip, start, nframes, slow=False):
    if clip == "photo":
        im = ImageOps.exif_transpose(Image.open(CL + "photo.jpg")).convert("RGB")
        return [grade(np.asarray(im))]
    out = _read_seg(clip, start, nframes, slow)
    if clip == "l3.mp4" and BLUR_L3:
        res = []
        for im in out:
            m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
            for x, y, r in BLUR_L3: d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=255)
            m = m.filter(ImageFilter.GaussianBlur(3))
            px = im.resize((im.width // 12, im.height // 12), Image.BILINEAR).resize(im.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(3))
            res.append(Image.composite(px, im, m))
        out = res
    return out

# (start, n, clip, src, slow, z0, z1, cx, cy)
EDL = [
    (0,    90,  "l4.mp4", 21.0, False, 1.10, 1.18, 0.55, 0.50),   # HOOK leg press
    (90,   150, "l1.mp4", 41.0, False, 1.15, 1.22, 0.50, 0.55),   # CONTEXT quad stretch
    (240,  135, "l4.mp4", 26.0, False, 1.05, 1.12, 0.55, 0.50),   # 01
    (375,  135, "l2.mp4", 42.0, False, 1.05, 1.12, 0.50, 0.55),   # 02
    (510,  135, "l3.mp4", 24.0, False, 1.15, 1.22, 0.42, 0.55),   # 03
    (645,  135, "l4.mp4", 40.0, False, 1.10, 1.17, 0.55, 0.50),   # 04
    (780,  135, "l3.mp4", 36.0, False, 1.20, 1.28, 0.42, 0.55),   # 05
    (915,  120, "photo",  0.0,  False, 1.02, 1.10, 0.50, 0.50),   # tired photo
    (1035, 75,  "l1.mp4", 64.2, False, 1.15, 1.20, 0.55, 0.55),   # CTA
]
END0, N = 1110, 1200

BEN = [
    ("01", [("OTOT ", OFF), ("TERBESAR", LIME)], ["Paha & bokong itu kelompok", "otot terbesar di tubuh."]),
    ("02", [("KESEIMBANGAN", LIME)], ["Kaki kuat bantu jaga", "keseimbangan & stabilitas."]),
    ("03", [("AKTIVITAS ", OFF), ("HARIAN", LIME)], ["Naik tangga, angkat barang,", "main sama anak."]),
    ("04", [("MASSA ", OFF), ("OTOT", LIME)], ["Massa otot cenderung turun", "seiring usia. Latihan beban", "bantu menjaganya."]),
    ("05", [("TULANG ", OFF), ("KUAT", LIME)], ["Latihan beban bantu jaga", "kepadatan tulang."]),
]

def text_for(f, img):
    if f < 90:
        put(img, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("JANGAN SKIP", OFF)], BEB(170), 64, 345, f - 4)
        put(img, [("LEG DAY.", LIME)], BEB(170), 64, 500, f - B)
    elif f < 240:
        g = f - 90
        put(img, [("Minimal ", OFF), ("sekali seminggu.", LIME)], font("Mont600.ttf", 52), 72, 330, g - 4, style="rise")
        put(img, [("Ini alasannya.", OFF)], font("Mont600.ttf", 52), 72, 405, g - 4 * B, style="rise")
    elif f < 915:
        k = (f - 240) // 135; g = (f - 240) % 135
        num, head, sub = BEN[k]
        put(img, [(num + " / 05", LIME)], font("Mont800.ttf", 40), 74, 300, g, track=5, style="rise")
        put(img, head, BEB(150), 64, 350, g - 3)
        for j, line in enumerate(sub):
            put(img, [(line, OFF)], font("Mont600.ttf", 46), 72, 530 + j * 62, g - B - 4 * j, style="rise")
    elif f < 1035:
        g = f - 915
        put(img, [("CAPEK? IYA.", OFF)], BEB(170), 64, 320, g)
        put(img, [("SKIP? ", OFF), ("JANGAN.", LIME)], BEB(170), 64, 475, g - 4 * B)
    elif f < 1110:
        g = f - 1035
        put(img, [("Leg day lu", OFF)], BEB(150), 64, 320, g)
        put(img, [("hari ", OFF), ("apa?", LIME)], BEB(150), 64, 455, g - B)

def frames():
    for (st, n, clip, ss, slow, z0, z1, cx, cy) in EDL:
        src = read_seg2(clip, ss, n, slow)
        for i in range(n):
            f = st + i; im = src[min(i, len(src) - 1)]
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.28 if st == 0 else 0.15, 8 if st == 0 else 6)
            img = place(im, z, cx, cy).convert("RGBA")
            img.alpha_composite(OV)
            if 240 <= st < 915: img.alpha_composite(OV)   # extra darkening for reading cards
            text_for(f, img); WM(img)
            if st in (240, 915) and i < 3:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - i / 3)))))
            yield f, img
    for g in range(N - END0): yield END0 + g, end_card(g)

if PREVIEW:
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{CL}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
