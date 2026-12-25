"""Edukasi punggung: kerja duduk seharian -> latihan tarik."""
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
    (0,   60, "up/f1.jpg",          0,    1.00, 1.06, 0.58, 0.30, "hook",  False),
    (60,  70, "clips_raw/c1.mp4",   2.5,  1.10, 1.16, 0.50, 0.62, "tanya", False),
    (130, 70, "clips_raw/c3.mp4",   10.0, 1.10, 1.16, 0.62, 0.50, "skip",  False),
    (200, 80, "clips_raw/c2.mp4",   22.0, 1.30, 1.36, 0.45, 0.55, "w1",    False),
    (280, 80, "push/p1.mp4",        27.0, 1.10, 1.16, 0.50, 0.58, "w2",    False),
    (360, 80, "real/v5.mp4",        19.0, 1.10, 1.16, 0.50, 0.50, "w3",    False),
    (440, 80, "clips_raw/c1.mp4",   7.0,  1.12, 1.18, 0.50, 0.60, "pelan", False),
    (520, 90, "real/p4.jpg",        0,    1.00, 1.05, 0.62, 0.40, "cta",   False),
]
END0 = 610; N = END0 + 60
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)
GS = {}
for e in EDL: GS.setdefault(e[8], e[0])

def text(img, kind, g, f):
    big = lambda parts, y, d=0, s=150: put(img, parts, BEB(s), 86, y, g - d)
    small = lambda parts, y, d, s=40: put(img, parts, font("Mont800.ttf", s), 92, y, g - d, style="rise")
    KICK(img, "FIT AT 40 · EDUKASI", f, 170)
    if kind == "hook":
        big([("KERJA SEHARIAN", OFF)], 220, 0, 135); big([("DI DEPAN ", OFF), ("LAPTOP?", LIME)], 355, 5, 135)
        small([("Bahu maju. Punggung makin bungkuk.", OFF)], 500, 18, 36)
    elif kind == "tanya":
        big([("TAPI LATIHANNYA", OFF)], 220, 0, 130); big([("CUMA ", OFF), ("DADA?", LIME)], 350, 6, 150)
        small([("Dorong terus. Tarik jarang.", OFF)], 510, 18, 36)
    elif kind == "skip":
        big([("YANG SERING", OFF)], 220, 0, 140); big([("DI-SKIP: ", OFF), ("PUNGGUNG.", LIME)], 355, 6, 125)
    elif kind == "w1":
        big([("01", LIME)], 220, 0, 120); big([("PUNGGUNG KUAT", OFF)], 340, 6, 120)
        big([("= BADAN ", OFF), ("LEBIH TEGAK.", LIME)], 460, 12, 100)
    elif kind == "w2":
        big([("02", LIME)], 220, 0, 120); big([("DORONG & TARIK", OFF)], 340, 6, 118)
        big([("HARUS ", OFF), ("SEIMBANG.", LIME)], 460, 12, 118)
    elif kind == "w3":
        big([("03", LIME)], 220, 0, 120); big([("KEPAKE TIAP HARI.", OFF)], 340, 6, 112)
        small([("Angkat galon. Tarik koper. Gendong anak.", OFF)], 480, 16, 34)
    elif kind == "pelan":
        big([("GAK USAH BERAT.", OFF)], 220, 0, 125); big([("RASAIN ", OFF), ("PUNGGUNGNYA.", LIME)], 345, 8, 100)
    elif kind == "cta":
        big([("LU KERJA", OFF)], 220, 0, 140); big([("DUDUK ", OFF), ("JUGA?", LIME)], 355, 6, 140)
        small([("Komen berapa jam lu duduk sehari.", OFF)], 500, 20, 34)
        small([("Follow buat tips latihan simpel.", OFF)], 550, 26, 34)
        emo(img, "sibuk", 330, 880, 1620, g - 10)

CROP = {"real/p3.jpg": (143, 450, 943, 1448), "up/f1.jpg": (0, 320, 1932, 2576)}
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
