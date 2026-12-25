"""DAILY GRIND: Jumat, balik latihan (push day) ~41s, brand kit V1.1."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
from PIL import ImageOps
D = BASE + "/x/"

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
    (0,   90,  "video", "x2.mp4", 21.0, 24.0, 1.05, 1.12, 0.55, 0.55, True, None),
    (90,  150, "video", "x1.mp4", 9.0, 14.0,  1.05, 1.10, 0.50, 0.55, True, None),
    (240, 90,  "video", "x3.mp4", 16.0, 19.0, 1.05, 1.10, 0.55, 0.55, True, None),
    (330, 90,  "video", "x1.mp4", 20.0, 23.0, 1.10, 1.15, 0.50, 0.55, True, None),
    (420, 90,  "video", "x4.mp4", 6.0, 9.0,   1.05, 1.10, 0.55, 0.55, True, None),
    (510, 90,  "video", "x2.mp4", 26.0, 27.5, 1.15, 1.22, 0.55, 0.50, True, None),
    (600, 60,  "video", "x3.mp4", 24.0, 26.0, 1.10, 1.15, 0.55, 0.55, True, None),
    (660, 60,  "video", "x4.mp4", 27.0, 29.0, 1.05, 1.10, 0.50, 0.55, True, None),
    (720, 30,  "video", "x1.mp4", 30.0, 31.0, 1.10, 1.15, 0.50, 0.55, True, None),
    (750, 90,  "video", "x4.mp4", 40.0, 43.0, 1.05, 1.10, 0.50, 0.50, True, None),
]
END0, N = 840, 930

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")

def text_for(f, img):
    if f < 90:
        put(img, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("BAHU &", OFF)], BEB(210), 64, 345, f - 4)
        put(img, [("TRISEP.", LIME)], BEB(210), 64, 520, f - B)
    elif f < 240:
        g = f - 90; panel(img, 280, 440, g)
        sub(img, [("Lanjut sesi ", OFF), ("Jumat.", LIME)], 296, g - 2)
        sub(img, [("Bahu dan trisep.", OFF)], 364, g - 2 * B)
    elif 510 <= f < 600:
        g = f - 510
        put(img, [("PELAN. KONTROL.", OFF)], BEB(150), 64, 320, g)
        put(img, [("ULANGI.", LIME)], BEB(150), 64, 460, g - 2 * B)
    elif f >= 750:
        g = f - 750
        put(img, [("DONE FOR ", OFF), ("TODAY.", LIME)], BEB(170), 64, 320, g)
        put(img, [("Bahu & trisep lu hari apa?", OFF)], font("Mont600.ttf", 46), 72, 520, g - 2 * B, style="rise")

def music_chip(img, g):
    a = ease_out(g / 8) * (1 - ease_out((g - 135) / 12) if g > 135 else 1)
    if a <= 0: return
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30)
    t1 = "MY SOUND"; t2 = "  Original song by @izzi_zean"
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(t1, font=f1) + 4 * len(t1) + d.textlength(t2, font=f2) + 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([60, 1320, 60 + w, 1380], radius=30, fill=(18, 18, 18, int(200 * a)))
    x = 90
    for ch in t1: dd.text((x, 1332), ch, font=f1, fill=LIME + (int(255 * a),)); x += d.textlength(ch, font=f1) + 4
    dd.text((x, 1332), t2, font=f2, fill=OFF + (int(255 * a),))
    img.alpha_composite(lay)

def frames():
    for (st, n, kind, clip, t0, t1, z0, z1, cx, cy, gr, priv) in SEQ:
        srcs = seg(clip, t0, t1, n, gr, priv)
        for i in range(n):
            f = st + i
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.25 if st == 0 else 0.12, 8 if st == 0 else 6)
            img = place(srcs[min(i, len(srcs) - 1)], z, cx, cy).convert("RGBA")
            img.alpha_composite(OV); text_for(f, img); WM(img)
            if 15 <= f < 165 or 600 <= f < 750: music_chip(img, f - (15 if f < 165 else 600))
            if st in (240, 510, 750) and i < 3:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - i / 3)))))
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
