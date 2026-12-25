"""DAILY GRIND: Jumat, balik latihan (push day) ~41s, brand kit V1.1."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
from PIL import ImageOps
D = BASE + "/fri/"

def soft_grade(arr):
    a = arr.astype(np.float32) / 255.
    L = lum(a); a = L + (a - L) * 0.9
    a = np.clip(a, 0, 1); a = a + 0.14 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    sh = (1 - lum(a)) ** 3; a[..., 2:3] += 0.012 * sh
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.4 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def pixelate(im, boxes):
    for (x0, y0, x1, y1) in boxes:
        reg = im.crop((x0, y0, x1, y1))
        reg = reg.resize((max(1, reg.width // 12), max(1, reg.height // 12)), Image.BILINEAR).resize(reg.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(4))
        im.paste(reg, (x0, y0))
    return im

GOJEK_PRIV = [(15, 262, 205, 308), (0, 688, 384, 745), (0, 778, 384, 832)]   # saldo, last-trip card (driver/address), last place

def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                                   "-of", "csv=p=0", path]).decode().replace("\n", ",").split(",")
    out = [x for x in out if x.strip()]
    w, h = int(out[0]), int(out[1]); rot = out[2] if len(out) > 2 else "0"
    if rot.strip().lstrip("-") in ("90", "270"): w, h = h, w
    return w, h

def seg(clip, t0, t1, n, grade=True, priv=None):
    w, h = probe(D + clip)
    if t1 - t0 < 0.05: vf = "fps=30"; dur = 0.2
    else: vf = f"setpts=PTS/{(t1 - t0) / (n / 30):.4f},fps=30"; dur = t1 - t0 + 0.2
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", D + clip,
                                   "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    out = []
    for i in range(n):
        im = Image.fromarray(fr[min(i, len(fr) - 1)])
        if priv: im = pixelate(im, priv)
        out.append(soft_grade(np.asarray(im)) if grade else im)
    return out

def photo(n): return [soft_grade(np.asarray(ImageOps.exif_transpose(Image.open(D + n)).convert("RGB")))]

# (start, n, kind, clip, t0, t1, z0, z1, cx, cy, grade, priv)
SEQ = [
    (0,    90,  "photo", "p1.jpg", 0, 0,       1.04, 1.12, 0.50, 0.55, True, None),
    (90,   60,  "video", "v1.mp4", 4.0, 4.6,   1.00, 1.04, 0.50, 0.30, False, None),   # lock screen 05.40
    (150,  30,  "video", "v1.mp4", 7.0, 7.6,   1.00, 1.03, 0.50, 0.50, False, None),   # gojek splash
    (180,  90,  "video", "v1.mp4", 9.8, 13.4,  1.00, 1.04, 0.50, 0.45, False, GOJEK_PRIV),
    (270,  210, "video", "v5.mp4", 0.5, 40.0,  1.05, 1.10, 0.50, 0.50, True, None),   # journey
    (480,  90,  "video", "v5.mp4", 40.5, 46.0, 1.05, 1.12, 0.50, 0.45, True, None),   # arrive
    (570,  180, "video", "v2.mp4", 1.0, 50.0,  1.05, 1.10, 0.50, 0.50, True, None),   # creatine + isotonic
    (750, 90, "video", "v3.mp4", 3.0, 6.0, 1.05, 1.10, 0.50, 0.50, True, None),
    (840, 90, "video", "v3.mp4", 10.0, 13.0, 1.05, 1.10, 0.50, 0.50, True, None),
    (930, 90, "video", "v3.mp4", 18.0, 21.0, 1.05, 1.10, 0.50, 0.50, True, None),
    (1020, 90, "video", "v4.mp4", 10.0, 13.0, 1.07, 1.12, 0.5, 0.5, True, None),
    (1110, 90, "video", "v4.mp4", 16.0, 19.0, 1.07, 1.12, 0.5, 0.5, True, None),
    (1200, 90, "video", "v4.mp4", 28.0, 31.0, 1.07, 1.12, 0.5, 0.5, True, None),
    (1290, 90, "video", "r2.mp4", 9.5, 12.5, 1.05, 1.10, 0.5, 0.55, True, None),
    (1380, 90, "video", "r2.mp4", 13.0, 16.0, 1.15, 1.20, 0.5, 0.55, True, None),
    (1470, 90, "video", "r2.mp4", 21.0, 24.0, 1.10, 1.15, 0.5, 0.55, True, None),
    (1560, 90, "video", "r3.mp4", 14.0, 17.0, 1.05, 1.10, 0.55, 0.55, True, None),
    (1650, 90, "video", "r3.mp4", 21.0, 24.0, 1.15, 1.20, 0.55, 0.55, True, None),
    (1740, 90, "video", "r3.mp4", 28.0, 31.0, 1.10, 1.15, 0.55, 0.55, True, None),
    (1830, 90, "video", "v4.mp4", 40.5, 43.5, 1.05, 1.10, 0.5, 0.5, True, None),
    (1920, 90, "photo", "p3.jpg", 0, 0,       1.04, 1.10, 0.40, 0.55, True, None),
]
END0, N = 2010, 2100

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")
def line1(img, parts, g): panel(img, 280, 380, g); sub(img, parts, 296, g - 2)
def line2(img, p1, p2, g): panel(img, 280, 440, g); sub(img, p1, 296, g - 2); sub(img, p2, 364, g - 2 * B)

def text_for(f, img):
    if f < 90:
        put(img, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("JUMAT.", OFF)], BEB(200), 64, 345, f - 4)
        put(img, [("BALIK LATIHAN.", LIME)], BEB(150), 64, 530, f - B)
    elif f < 150:
        g = f - 90; panel(img, 1000, 1300, g)
        put(img, [("JUMAT, 4 DES", LIME)], font("Mont800.ttf", 36), 74, 1025, g, track=4, style="rise")
        put(img, [("05.40", OFF)], BEB(190), 64, 1065, g - 3)
    elif f < 270:
        g = f - 150; panel(img, 1100, 1260, g)
        sub(img, [("05.40 ", LIME), ("pesen Gojek,", OFF)], 1116, g - 2)
        sub(img, [("berangkat.", OFF)], 1184, g - B)
    elif f < 480: line1(img, [("Perjalanan ke ", OFF), ("gym.", LIME)], f - 270)
    elif f < 570: line1(img, [("Sampai.", LIME)], f - 480)
    elif f < 750: line2(img, [("Siapin minum dulu:", OFF)], [("creatine + isotonik.", LIME)], f - 570)
    elif f < 1020: line1(img, [("Pemanasan ", OFF), ("dulu.", LIME)], f - 750)
    elif f < 1110:
        g = f - 1020
        put(img, [("PUSH", OFF)], BEB(210), 64, 300, g)
        put(img, [("DAY.", LIME)], BEB(210), 64, 475, g - B)
    elif f < 1200: line1(img, [("Pelan. ", OFF), ("Kontrol.", LIME)], f - 1110)
    elif f < 1830: pass
    elif f < 1920: line1(img, [("Selesai. ", OFF), ("Tetap datang.", LIME)], f - 1830)
    elif f < 2010:
        g = f - 1920; panel(img, 270, 640, g)
        put(img, [("JUMAT LU", OFF)], BEB(150), 64, 300, g)
        put(img, [("LATIHAN APA?", LIME)], BEB(150), 64, 440, g - B)
        sub(img, [("Komen di bawah.", OFF)], 580, g - 3 * B)


def frames():
    for (st, n, kind, clip, t0, t1, z0, z1, cx, cy, gr, priv) in SEQ:
        srcs = photo(clip) if kind == "photo" else seg(clip, t0, t1, n, gr, priv)
        for i in range(n):
            f = st + i
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.22 if st == 0 else 0.08, 8 if st == 0 else 5)
            img = place(srcs[min(i, len(srcs) - 1)], z, cx, cy).convert("RGBA")
            if kind == "photo" or gr: img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if (st in (270, 570, 750, 1020) or 750 <= st < 1830) and i < 2:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - i / 3)))))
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
