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
# (start, n, clip, src, z0, z1, cx, cy, sidebar)
SEQ = [
    (0,   90,  "a1.mp4", 20.0,  1.05, 1.12, 0.50, 0.45, None),
    (90,  150, "a1.mp4", 60.0,  1.05, 1.10, 0.50, 0.45, None),
    (240, 180, "a2.mp4", 5.0,   1.02, 1.08, 0.50, 0.40, None),
    (420, 135, "a3.mp4", 9.5,   1.02, 1.06, 0.55, 0.40, SIDEBAR),
    (555, 135, "a3.mp4", 15.5,  1.02, 1.08, 0.55, 0.50, None),
    (690, 90,  "a1.mp4", 150.0, 1.05, 1.10, 0.50, 0.45, None),
]
END0, N = 780, 870

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")

def text_for(f, img):
    if f < 90:
        put(img, [("BEHIND THE CONTENT", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("EDIT VIDEO", OFF)], BEB(190), 64, 345, f - 4)
        put(img, [("PAKAI AI.", LIME)], BEB(190), 64, 520, f - B)
    elif f < 240:
        g = f - 90; panel(img, 280, 640, g)
        sub(img, [("Traktir ngopi,", OFF)], 300, g - 2)
        sub(img, [("dapet ilmu dari", OFF)], 368, g - B)
        put(img, [(HANDLE, LIME)], font("Mont800.ttf", 92), 70, 455, g - 2 * B)
    elif f < 420:
        g = f - 240; panel(img, 280, 440, g)
        sub(img, [("Cukup kasih ", OFF), ("brief:", LIME)], 296, g - 2)
        sub(img, [("konsep, footage, brand kit.", OFF)], 364, g - 2 * B)
    elif f < 555:
        g = f - 420; panel(img, 1060, 1220, g)
        sub(img, [("Claude ", LIME), ("bantu edit:", OFF)], 1076, g - 2)
        sub(img, [("potong, grading, teks, musik.", OFF)], 1144, g - 2 * B)
    elif f < 690:
        g = f - 555; panel(img, 280, 380, g)
        sub(img, [("Gw tinggal ", OFF), ("cek & revisi.", LIME)], 296, g - 2)
    elif f < 780:
        g = f - 690; panel(img, 270, 640, g)
        put(img, [("UDAH PERNAH", OFF)], BEB(140), 64, 300, g)
        put(img, [("COBA ", OFF), ("AI?", LIME)], BEB(140), 64, 440, g - B)
        sub(img, [("Komen di bawah.", OFF)], 575, g - 3 * B)

def frames():
    for (st, n, clip, ss, z0, z1, cx, cy, sb) in SEQ:
        srcs = vread(clip, ss, n, sb)
        for i in range(n):
            f = st + i
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.22 if st == 0 else 0.08, 8 if st == 0 else 5)
            img = place(srcs[i], z, cx, cy).convert("RGBA")
            img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if st in (240, 420) and i < 3:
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
