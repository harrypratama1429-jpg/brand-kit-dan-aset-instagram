"""DAD MODE: 10th birthday Reels (~28s), brand kit V1.1. Reuses push.py helpers."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
from PIL import ImageOps
D = BASE + "/bday_raw/"

def soft_grade(arr):
    a = arr.astype(np.float32) / 255.
    L = lum(a); a = L + (a - L) * 0.95
    a = np.clip(a, 0, 1); a = a + 0.12 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.35 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def photo(n): return soft_grade(np.asarray(ImageOps.exif_transpose(Image.open(D + n)).convert("RGB")))

def video_frames(start, n):
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{n / 30 + 0.2:.3f}", "-i", D + "v.mp4",
                                   "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 576, 1024, 3)
    out = []
    for i in range(n):
        a = fr[min(i, len(fr) - 1)][:, 460 - 216:460 + 216]        # 432x576 (3:4) around the kid
        out.append(soft_grade(a))
    return out

def film(im, z):
    """3:4 video crop -> full-width 1080x1440 band, blurred copy fills 9:16."""
    bg = im.resize((W, int(W * im.height / im.width)), Image.BICUBIC)
    bg = bg.resize((int(bg.width * H / bg.height * 1.0), H)) if bg.height < H else bg
    bg = ImageOps.fit(bg, (W, H)).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), CARBON), 0.45)
    fw, fh = int(W * z), int(1440 * z)
    fg = im.resize((fw, fh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    fg = fg.crop(((fw - W) // 2, (fh - 1440) // 2, (fw - W) // 2 + W, (fh - 1440) // 2 + 1440))
    bg.paste(fg, (0, 240))
    return bg

# (start, n, kind, src, z0, z1, cx, cy)
SEQ = [
    (0,   90,  "photo", "p1.jpg", 1.02, 1.10, 0.50, 0.55),
    (90,  210, "video", 14.0,     1.00, 1.05, 0, 0),
    (300, 195, "video", 31.0,     1.00, 1.06, 0, 0),
    (495, 75,  "photo", "p3.jpg", 1.02, 1.08, 0.50, 0.55),
    (570, 75,  "photo", "p4.jpg", 1.04, 1.10, 0.55, 0.50),
    (645, 90,  "photo", "p2.jpg", 1.02, 1.08, 0.50, 0.55),
]
END0, N = 735, 840

def text_for(f, img):
    if f < 90:
        put(img, [("DAD MODE", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("ANAK GW", OFF)], BEB(190), 64, 345, f - 4)
        put(img, [("10 TAHUN.", LIME)], BEB(190), 64, 520, f - B)
    elif f < 300:
        g = f - 90
        put(img, [("Kadonya? ", OFF), ("Dia yang minta.", LIME)], font("Mont600.ttf", 52), 72, 300, g - 8, style="rise")
    elif f < 495:
        g = f - 330
        put(img, [("ACTION", OFF)], BEB(170), 64, 280, g)
        put(img, [("FIGURE.", LIME)], BEB(170), 64, 440, g - B)
    elif f < 645:
        g = f - 495
        put(img, [("“Selamat ulang tahun, nak.”", OFF)], font("Playfair.ttf", 64), 72, 300, g - 6, style="fade")
    elif f < 735:
        g = f - 645
        put(img, [("DAD MODE: ", OFF), ("ON.", LIME)], BEB(170), 64, 300, g)

def frames():
    for (st, n, kind, src, z0, z1, cx, cy) in SEQ:
        if kind == "photo": srcs = [photo(src)]
        else: srcs = video_frames(src, n)
        for i in range(n):
            f = st + i; t = i / n
            z = z0 + (z1 - z0) * t + snapz(i, 0.2 if st == 0 else 0.06, 8 if st == 0 else 5)
            if kind == "photo": img = place(srcs[0], z, cx, cy).convert("RGBA")
            else: img = film(srcs[i], z).convert("RGBA")
            img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if st in (300, 495) and i < 3:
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
