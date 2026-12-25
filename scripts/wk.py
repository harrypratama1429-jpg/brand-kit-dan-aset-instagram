"""WEEKEND: tetap latihan, backsound original song (reff) ~33s. Reuses push.py helpers."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
from PIL import ImageOps
D = BASE + "/wk/"
BLUR = {"k03": [(890, 480, 30)], "k05": [(892, 532, 24)]}

def soft_grade(a):
    a = a.astype(np.float32) / 255.
    L = lum(a); a = L + (a - L) * 0.92
    a = np.clip(a, 0, 1); a = a + 0.14 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    sh = (1 - lum(a)) ** 3; a[..., 2:3] += 0.012 * sh
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.4 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def photo(n):
    im = ImageOps.exif_transpose(Image.open(D + n + ".jpeg")).convert("RGB")
    if n in BLUR:
        m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
        for x, y, r in BLUR[n]: d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(5))
        px = im.resize((im.width // 20, im.height // 20), Image.BILINEAR).resize(im.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(4))
        im = Image.composite(px, im, m)
    return soft_grade(np.asarray(im))

# (start, n, photo, z0, z1, cx0, cx1, cy)
SEQ = [
    (0,   150, "k03", 1.04, 1.14, 0.50, 0.48, 0.45),
    (150, 180, "k02", 1.04, 1.12, 0.50, 0.50, 0.40),
    (330, 180, "k01", 1.06, 1.14, 0.45, 0.50, 0.50),
    (510, 180, "k04", 1.04, 1.12, 0.40, 0.45, 0.55),
    (690, 180, "k05", 1.04, 1.12, 0.45, 0.42, 0.45),
]
END0, N = 870, 990

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")

def music_chip(img, g, dur=150):
    a = ease_out(g / 8) * (1 - ease_out((g - (dur - 15)) / 12) if g > dur - 15 else 1)
    if a <= 0: return
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30)
    t1 = "MY SOUND"; t2 = "  Tetaplah Tersenyum · @izzi_zean"
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(t1, font=f1) + 4 * len(t1) + d.textlength(t2, font=f2) + 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([60, 1320, 60 + w, 1380], radius=30, fill=(18, 18, 18, int(200 * a)))
    x = 90
    for ch in t1: dd.text((x, 1332), ch, font=f1, fill=LIME + (int(255 * a),)); x += d.textlength(ch, font=f1) + 4
    dd.text((x, 1332), t2, font=f2, fill=OFF + (int(255 * a),))
    img.alpha_composite(lay)

def text_for(f, img):
    if f < 150:
        put(img, [("FIT AT 40 · WEEKEND", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("WEEKEND?", OFF)], BEB(190), 64, 345, f - 4)
        put(img, [("TETAP LATIHAN.", LIME)], BEB(150), 64, 520, f - B)
    elif f < 330:
        g = f - 150; panel(img, 280, 440, g)
        sub(img, [("Sabtu pagi.", OFF)], 296, g - 2)
        sub(img, [("Gym tetap ", OFF), ("jalan.", LIME)], 364, g - 2 * B)
    elif f < 510:
        g = f - 330; panel(img, 280, 440, g)
        sub(img, [("Gak harus lama,", OFF)], 296, g - 2)
        sub(img, [("yang penting ", OFF), ("datang.", LIME)], 364, g - 2 * B)
    elif f < 690:
        g = f - 510; panel(img, 270, 470, g)
        put(img, [("“Tetaplah tersenyum", OFF)], font("Playfair.ttf", 62), 72, 290, g - 4, style="fade")
        put(img, [("padaku.”", LIME)], font("Playfair.ttf", 62), 72, 370, g - B, style="fade")
    elif f < 870:
        g = f - 690; panel(img, 270, 650, g)
        put(img, [("WEEKEND LU", OFF)], BEB(150), 64, 300, g)
        put(img, [("LATIHAN JUGA?", LIME)], BEB(150), 64, 440, g - B)
        sub(img, [("Komen di bawah.", OFF)], 585, g - 3 * B)

def frames():
    for (st, n, ph, z0, z1, cx0, cx1, cy) in SEQ:
        src = photo(ph)
        for i in range(n):
            f = st + i; t = i / n
            z = z0 + (z1 - z0) * t + snapz(i, 0.2 if st == 0 else 0.07, 8 if st == 0 else 5)
            img = place(src, z, cx0 + (cx1 - cx0) * t, cy).convert("RGBA")
            img.alpha_composite(OV); text_for(f, img); WM(img)
            if f < 150: music_chip(img, f - 10, 140)
            elif 510 <= f < 690: music_chip(img, f - 510, 180)
            if st > 0 and i < 3:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - i / 3)))))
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
