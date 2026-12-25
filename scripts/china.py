"""LIFE IN FRAMES: China photo recap Reels, brand kit V1.1."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = sys.argv[1]; OUT = sys.argv[2]; PREVIEW = len(sys.argv) > 3
P = BASE + "/china/"
W, H, FPS = 1080, 1920, 30
LIME = (212, 255, 0); OFF = (245, 245, 245); STEEL = (150, 150, 150); CARBON = (18, 18, 18)
F = BASE + "/fonts/"
def font(n, s): return ImageFont.truetype(F + n, s)
BEB = lambda s: font("Bebas.ttf", s)
B = 15

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back_out(t, s=1.6):
    t = min(max(t, 0), 1); t -= 1; return t * t * ((s + 1) * t + s) + 1

# privacy: strangers' faces (source px, radius)
BLUR = {
    "c01": [(27, 1044, 38), (436, 1037, 38), (1220, 1119, 32), (1653, 1071, 42), (1811, 1030, 44), (1626, 1037, 32),
            (1580, 1092, 30), (1900, 1058, 32)],
    "c07": [(1193, 693, 60), (1242, 434, 75), (243, 293, 38), (150, 330, 32), (1404, 336, 32)],
    "c10": [(605, 1224, 30), (796, 1264, 28), (861, 1305, 32), (961, 1327, 28), (999, 1181, 35), (1274, 1143, 38),
            (1458, 1267, 32), (1166, 1235, 28), (405, 1186, 32), (70, 1208, 32), (173, 1213, 32), (1382, 1143, 22), (1415, 1149, 22)],
}
lum = lambda x: (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
def load(name, mono=False):
    im = Image.open(P + name + ".jpg").convert("RGB")
    if name in BLUR:
        mask = Image.new("L", im.size, 0); d = ImageDraw.Draw(mask)
        for x, y, r in BLUR[name]: d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(6))
        small = im.resize((im.width // 24, im.height // 24), Image.BILINEAR).resize(im.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(6))
        im = Image.composite(small, im, mask)
    a = np.asarray(im, np.float32) / 255.
    if mono: a = lum(a).repeat(3, 2)
    else:
        L = lum(a); a = L + (a - L) * 0.92
    a = np.clip(a, 0, 1); a = a + 0.16 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    if not mono:
        sh = (1 - lum(a)) ** 3; a[..., 2:3] += 0.012 * sh; a[..., 0:1] -= 0.006 * sh
        hi = lum(a) ** 3; a[..., 0:1] += 0.01 * hi
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.4 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def place(im, zoom, cx, cy):
    sw, sh = im.size; h = sh / zoom; w = h * W / H
    if w > sw: w = sw; h = w * H / W
    x0 = min(max(cx * sw - w / 2, 0), sw - w); y0 = min(max(cy * sh - h / 2, 0), sh - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def grad(ta, tl, ba, bl):
    y = np.arange(H, dtype=np.float32)[:, None]
    a = np.maximum(ta * np.clip(1 - y / tl, 0, 1) ** 1.3, ba * np.clip((y - (H - bl)) / bl, 0, 1) ** 1.3)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = CARBON; arr[..., 3] = (np.repeat(a, W, 1) * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")
OV_TXT = grad(0.7, 950, 0.55, 600); OV = grad(0.25, 500, 0.5, 600)
rng = np.random.default_rng(9)
GRAIN = [Image.fromarray(np.clip(128 + rng.normal(0, 8, (H // 2, W // 2)), 0, 255).astype(np.uint8)).resize((W, H)) for _ in range(4)]

_cache = {}
def text_layer(parts, f, track=0):
    key = (tuple(parts), f.path, f.size, track)
    if key in _cache: return _cache[key]
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    wsum = sum(d.textlength(t, font=f) + track * len(t) for t, _ in parts)
    asc, desc = f.getmetrics()
    lay = Image.new("RGBA", (int(wsum) + 20, asc + desc + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay); x = 4
    for t, c in parts:
        for ch in t: dd.text((x, 6), ch, font=f, fill=c + (255,)); x += dd.textlength(ch, font=f) + track
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(8))
    shadow = Image.new("RGBA", lay.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.7)))
    out = Image.alpha_composite(shadow, lay); _cache[key] = out; return out

def put(frame, parts, f, x, y, t, track=0, style="pop", alpha=1.0):
    if t < 0: return
    base = text_layer(parts, f, track); lay = base
    if style == "pop": s = 1.35 - 0.35 * back_out(t / 6); a = ease_out(t / 3); dy = 0
    elif style == "rise": s = 1.0; a = ease_out(t / 6); dy = 40 * (1 - ease_out(t / 8))
    else: s = 1.0; a = ease_out(t / 8); dy = 0
    a *= alpha
    if s != 1.0: lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))), Image.BICUBIC)
    if a < 1: al = lay.split()[3].point(lambda v: int(v * a)); lay = lay.copy(); lay.putalpha(al)
    frame.alpha_composite(lay, (int(x), int(y + dy - (lay.height - base.height) / 2)))

WM = lambda fr: put(fr, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 72, 1405, 99, alpha=0.7, style="fade")
def snapz(t, amt=0.08, dur=5): return amt * (1 - ease_out(t / dur)) if 0 <= t < dur else 0

# (start, n, photo, mono, z0, z1, cx0, cx1, cy, text?)
SEQ = [
    (0,   60, "c01", False, 1.05, 1.12, 0.44, 0.44, 0.45, True),
    (60,  45, "c02", False, 1.04, 1.10, 0.48, 0.50, 0.45, False),
    (105, 45, "c03", False, 1.04, 1.10, 0.60, 0.58, 0.55, False),
    (150, 45, "c04", False, 1.04, 1.10, 0.50, 0.52, 0.55, False),
    (195, 45, "c06", False, 1.04, 1.10, 0.45, 0.45, 0.50, False),
    (240, 90, "c05", True,  1.00, 1.08, 0.50, 0.50, 0.55, True),    # B&W + text (2 photo-slots)
    (330, 45, "c07", False, 1.04, 1.10, 0.42, 0.44, 0.45, False),
    (375, 45, "c08", False, 1.04, 1.10, 0.46, 0.46, 0.55, False),
    (420, 45, "c10", False, 1.02, 1.08, 0.50, 0.50, 0.55, False),
    (465, 45, "c09", False, 1.02, 1.08, 0.50, 0.50, 0.60, False),
    (510, 75, "c11", False, 1.04, 1.10, 0.50, 0.50, 0.55, True),    # gym 1: LIBURAN?
    (585, 75, "c12", False, 1.04, 1.10, 0.45, 0.45, 0.50, True),    # gym 2: TETAP LATIHAN.
]
END0, N = 660, 750

def text_for(f, st, img):
    g = f - st
    if st == 0:
        put(img, [("LIFE IN FRAMES", LIME)], font("Mont800.ttf", 34), 74, 300, g - 2, track=4, style="rise")
        put(img, [("BUSINESS TRIP", OFF)], BEB(150), 64, 335, g - 4)
        put(img, [("RECAP.", LIME)], BEB(150), 64, 470, g - B)
    elif st == 240:
        put(img, [("KOTA BARU.", OFF)], BEB(170), 64, 300, g)
        put(img, [("KEBIASAAN ", OFF), ("LAMA.", LIME)], BEB(170), 64, 455, g - 2 * B)
    elif st == 510:
        put(img, [("JADWAL PADAT?", OFF)], BEB(170), 64, 300, g)
    elif st == 585:
        put(img, [("TETAP", OFF)], BEB(230), 64, 300, g)
        put(img, [("LATIHAN.", LIME)], BEB(230), 64, 500, g - B)

def end_card(g):
    img = Image.new("RGBA", (W, H), CARBON + (255,))
    put(img, [("IZZI ZEAN", OFF)], BEB(250), 64, 600, g, style="rise")
    if g >= 3:
        bw = int(330 * ease_out((g - 3) / 7)); ImageDraw.Draw(img).rectangle([72, 860, 72 + bw, 920], fill=LIME + (255,))
        if g >= 8: put(img, [("FIT AT 40", CARBON)], font("Mont800.ttf", 40), 86, 862, g - 8, track=5, style="fade")
    put(img, [("STRONGER EVERY DAY.", OFF)], BEB(92), 66, 960, g - 12, style="rise")
    put(img, [("Follow buat ikutin perjalanannya.", OFF)], font("Mont600.ttf", 42), 74, 1120, g - 22, style="rise")
    put(img, [("@izzi_zean", STEEL)], font("Mont600.ttf", 34), 74, 1190, g - 22, style="fade")
    if g > 75: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * min(1, (g - 75) / 15)),)))
    return img

def frames():
    for (st, n, name, mono, z0, z1, cx0, cx1, cy, txt) in SEQ:
        src = load(name, mono)
        for i in range(n):
            f = st + i; t = i / n
            z = z0 + (z1 - z0) * t + snapz(i, 0.2 if st == 0 else 0.08, 8 if st == 0 else 5)
            img = place(src, z, cx0 + (cx1 - cx0) * t, cy).convert("RGBA")
            img.alpha_composite(OV_TXT if txt else OV)
            text_for(f, st, img); WM(img)
            if st in (240, 510) and i < 3:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - i / 3)))))
            yield f, img
    for g in range(N - END0): yield END0 + g, end_card(g)

def finish(img, f): return Image.blend(img.convert("RGB"), Image.merge("RGB", [GRAIN[f % 4]] * 3), 0.025)

if PREVIEW:
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{P}pv_{f:03d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
