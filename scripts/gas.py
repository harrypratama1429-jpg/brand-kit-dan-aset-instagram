"""Gas terus: 4 foto -> klip latihan -> latihan tetep harus."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "real3x.py")).read()
exec(_s[:_s.index("# (start, n, src")])
CL = BASE + "/"
CHIPT = "Ku Kan Terus Maju"
from PIL import ImageOps
_ph2 = {}
def photo(name):
    if name not in _ph2:
        im = ImageOps.exif_transpose(Image.open(CL + name)).convert("RGB")
        _ph2[name] = grade(np.asarray(im))
    return _ph2[name]

# (start, n, src, ss, z0, z1, cx, cy, kind, blur)
EDL = [
    (0,   42, "up/f4.jpg",        0,    1.00, 1.05, 0.5, 0.5, "p1",  False),
    (42,  40, "up/f2.jpg",        0,    1.00, 1.05, 0.5, 0.5, "p2",  False),
    (82,  40, "up/f1.jpg",        0,    1.00, 1.05, 0.5, 0.5, "p3",  False),
    (122, 45, "up/f3.jpg",        0,    1.00, 1.05, 0.5, 0.5, "p4",  False),
    (167, 40, "real/v3.mp4",      44.0, 1.12, 1.18, 0.45, 0.6, "g1",  False),
    (207, 40, "clips_raw/c3.mp4", 13.0, 1.10, 1.16, 0.62, 0.5, "g2",  False),
    (247, 40, "leg/l4.mp4",       28.0, 1.10, 1.16, 0.45, 0.62, "g3", False),
    (287, 40, "push/p2.mp4",      60.0, 1.10, 1.16, 0.5, 0.55, "g4",  False),
    (327, 90, "up/f3.jpg",        0,    1.06, 1.12, 0.5, 0.5, "cta", False),
]
END0 = 417; N = END0 + 60
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)
GS = {}
for e in EDL: GS.setdefault(e[8], e[0])

def text(img, kind, g, f):
    big = lambda parts, y, d=0, s=170: put(img, parts, BEB(s), 86, y, g - d)
    small = lambda parts, y, d, s=40: put(img, parts, font("Mont800.ttf", s), 92, y, g - d, style="rise")
    KICK(img, "FIT AT 40 · GAS TERUS", f, 170)
    if kind == "p1":   big([("KERJA", OFF)], 215, 0); big([("BERES.", LIME)], 385, 4)
    elif kind == "p2": big([("LANGSUNG", OFF)], 215, 0); big([("GAS.", LIME)], 385, 4)
    elif kind == "p3": big([("NIAT", OFF)], 215, 0); big([("UDAH BULAT.", LIME)], 385, 4)
    elif kind == "p4": big([("SAMPE", OFF)], 215, 0); big([("JUGA.", LIME)], 385, 4)
    elif kind == "g1": big([("GAS.", LIME)], 215, 0, 230)
    elif kind == "g2": big([("GAS ", OFF), ("LAGI.", LIME)], 215, 0, 200)
    elif kind == "g3": big([("SET ", OFF), ("TERAKHIR.", LIME)], 215, 0, 170)
    elif kind == "g4": big([("BERES.", LIME)], 215, 0, 220)
    elif kind == "cta":
        big([("LATIHAN", OFF)], 215, 0, 170); big([("TETEP ", OFF), ("HARUS.", LIME)], 385, 6, 170)
        small([("Hari ini lu latihan apa? Tulis di komen.", OFF)], 565, 20, 36)
        small([("Follow buat bareng gas terus.", OFF)], 615, 26, 36)

CROP = {"real/p3.jpg": (143, 450, 943, 1448), "up/f1.jpg": (0, 320, 1932, 2576), "up/f2.jpg": (0, 300, 1086, 1448), "up/f3.jpg": (0, 0, 1086, 1448), "up/f4.jpg": (60, 280, 1086, 1448)}
def photoframe(ph, z, name=""):
    """3:4 photo full-width under the headline zone, blurred fill behind."""
    if isinstance(ph, np.ndarray): ph = Image.fromarray(ph)
    if name in CROP: ph = ph.crop(CROP[name])
    bg = place(ph, 1.0, 0.5, 0.5).convert("RGBA"); bg = blurbg(bg)
    w = int(W * z); h = int(w * ph.height / ph.width)
    im = ph.resize((w, h), Image.LANCZOS).convert("RGBA")
    y = 600 - (h - int(W * ph.height / ph.width)) // 3
    bg.alpha_composite(im, ((W - w) // 2, y))
    fade = Image.new("L", (1, 160)); [fade.putpixel((0, k), int(255 * (1 - k / 159))) for k in range(160)]
    top = Image.new("RGBA", (W, 160), CARBON + (255,)); top.putalpha(fade.resize((W, 160)))
    bg.alpha_composite(top, (0, max(0, y)))
    return bg

def frames():
    for (st, n, src, ss, z0, z1, cx, cy, kind, blur) in EDL:
        if src.endswith((".png", ".jpg")): seg = None; ph = photo(src)
        else: seg = read_seg(src, ss, n)
        for i in range(n):
            f = st + i; t = i / n
            im = ph if seg is None else seg[i]
            if seg is None: img = photoframe(ph, z0 + (z1 - z0) * t + snapz(i, 0.06, 6), src)
            else: img = place(im, z0 + (z1 - z0) * t + snapz(i, 0.06, 6), cx, cy).convert("RGBA")
            if blur: img = blurbg(img)
            img.alpha_composite(OV_TOP)
            text(img, kind, f - GS[kind], f)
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
