"""BEHIND THE CONTENT: edit video pakai AI — thanks @sepiahara (~29s). Reuses push.py helpers."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
D = BASE + "/ai/"
HANDLE = "@sepiahara"

def soft_grade(arr):
    a = arr.astype(np.float32) / 255.
    L = lum(a); a = L + (a - L) * 0.95
    a = np.clip(a, 0, 1); a = a + 0.14 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    a = np.clip(a * 0.96, 0, 1)
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.4 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def blur_rect(im, box):
    x0, y0, x1, y1 = [int(v) for v in (box[0] * im.width, box[1] * im.height, box[2] * im.width, box[3] * im.height)]
    reg = im.crop((x0, y0, x1, y1))
    reg = reg.resize((max(1, reg.width // 14), max(1, reg.height // 14)), Image.BILINEAR).resize(reg.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(6))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255); m = m.filter(ImageFilter.GaussianBlur(10))
    big = im.copy(); big.paste(reg, (x0, y0)); return Image.composite(big, im, m)

def vread(clip, start, n, sidebar=None):
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{n / 30 + 0.3:.3f}", "-i", D + clip,
                                   "-vf", "fps=30,scale=576:1024", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1024, 576, 3)
    out = []
    for i in range(n):
        im = Image.fromarray(fr[min(i, len(fr) - 1)])
        if sidebar: im = blur_rect(im, sidebar)
        out.append(soft_grade(np.asarray(im)))
    return out

SIDEBAR = (0.0, 0.0, 0.36, 0.40)   # other sessions' titles in the app sidebar (a3 close-up)
# VO offset: speech in vo.ogg starts 1.93s; placed so it starts at 0.30s in the video (shift -1.63s)
T = lambda sec: int(round((sec - 1.63) * 30))     # vo time -> video frame
# (start, n, clip, src, z0, z1, cx, cy, sidebar)
SEQ = [
    (0,   108, "a1.mp4", 20.0,  1.05, 1.12, 0.50, 0.45, None),
    (108, 182, "a1.mp4", 60.0,  1.05, 1.10, 0.50, 0.45, None),
    (290, 216, "a2.mp4", 5.0,   1.02, 1.08, 0.50, 0.40, None),
    (506, 156, "a3.mp4", 9.5,   1.02, 1.06, 0.55, 0.40, SIDEBAR),
    (662, 118, "a3.mp4", 15.5,  1.02, 1.08, 0.55, 0.50, None),
    (780, 80,  "a1.mp4", 150.0, 1.05, 1.10, 0.50, 0.45, None),
]
END0, N = 860, 960

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")

def text_for(f, img):
    if f < 108:
        put(img, [("BEHIND THE CONTENT", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("EDIT VIDEO?", OFF)], BEB(190), 64, 345, f - T(1.93))
        put(img, [("PAKAI AI.", LIME)], BEB(190), 64, 520, f - T(3.09))
    elif f < 290:
        g = f - 108; panel(img, 280, 720, g)
        sub(img, [("Kemarin gw traktir ngopi", OFF)], 300, f - T(5.24))
        sub(img, [("bang", OFF)], 368, f - T(6.6))
        put(img, [(HANDLE, LIME)], font("Mont800.ttf", 92), 70, 425, f - T(6.6))
        sub(img, [("pulangnya malah gw yang", OFF)], 560, f - T(8.96))
        sub(img, [("dapet ", OFF), ("ilmu.", LIME)], 628, f - T(9.9))
    elif f < 506:
        g = f - 290; panel(img, 280, 640, g)
        sub(img, [("Caranya ", OFF), ("simpel.", LIME)], 296, f - T(11.28))
        sub(img, [("Gw cukup kasih brief:", OFF)], 364, f - T(12.96))
        sub(img, [("konsep, footage,", OFF)], 432, f - T(14.42))
        sub(img, [("sama ", OFF), ("brand kit", LIME), (" gw.", OFF)], 500, f - T(16.74))
    elif f < 662:
        g = f - 506; panel(img, 1060, 1290, g)
        sub(img, [("Terus ", OFF), ("Claude", LIME), (" bantu edit:", OFF)], 1076, f - T(18.50))
        sub(img, [("potong, warna, teks,", OFF)], 1144, f - T(20.76))
        sub(img, [("sampai musik.", OFF)], 1212, f - T(22.3))
    elif f < 780:
        g = f - 662; panel(img, 280, 440, g)
        sub(img, [("Gw tinggal cek hasilnya,", OFF)], 296, f - T(23.71))
        sub(img, [("revisi kalau ada yang ", OFF), ("kurang.", LIME)], 364, f - T(25.45))
    elif f < 860:
        g = f - 780; panel(img, 270, 640, g)
        put(img, [("UDAH PERNAH", OFF)], BEB(140), 64, 300, f - T(27.62))
        put(img, [("COBA?", LIME)], BEB(140), 64, 440, f - T(27.9))
        sub(img, [("Komen di bawah.", OFF)], 575, f - T(28.94))

def frames():
    for (st, n, clip, ss, z0, z1, cx, cy, sb) in SEQ:
        srcs = vread(clip, ss, n, sb)
        for i in range(n):
            f = st + i
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.22 if st == 0 else 0.08, 8 if st == 0 else 5)
            img = place(srcs[i], z, cx, cy).convert("RGBA")
            img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if st in (290, 506) and i < 3:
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
