"""DAILY GRIND 7 Des: night session with simulated 360 orbit on 2 clips (~31s)."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
D = BASE + "/d7/"

def seg(clip, t0, dur_src, n):
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-t", f"{dur_src + 0.3:.3f}", "-i", D + clip,
                                   "-vf", f"setpts=PTS/{dur_src / (n / 30):.4f},fps=30,scale=576:1024", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1024, 576, 3)
    return [grade(fr[min(i, len(fr) - 1)]) for i in range(n)]

def coeffs(src_pts, dst_pts):
    A = []; B = []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def yrot(img, deg, fov=900.0):
    """rotate a W x H image about its vertical centre axis by deg, perspective-project onto same canvas."""
    w, h = img.size; a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if abs(c) < 0.02: return Image.new("RGBA", (w, h), (0, 0, 0, 0))
    src = img
    if c < 0: src = ImageOps.mirror(img); c = -c; s = -s
    pts = []
    for (x, y) in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        X = x * c; Z = x * s; p = fov / (fov + Z)
        pts.append((w / 2 + X * p, h / 2 + y * p))
    co = coeffs([(0, 0), (w, 0), (w, h), (0, h)], pts)
    out = src.convert("RGBA").transform((w, h), Image.PERSPECTIVE, co, Image.BICUBIC)
    return out

from PIL import ImageOps
def orbit_frame(src, i, n, cx, cy, z, spin_in=True):
    """simulated 360 orbit: full spin over first 24 frames, then slow side-to-side orbit with push-in."""
    base = place(src, z + 0.10 * i / n, cx, cy)
    bg = base.filter(ImageFilter.GaussianBlur(30)); bg = Image.blend(bg, Image.new("RGB", (W, H), CARBON), 0.45).convert("RGBA")
    turns = 1 if n <= 90 else 2
    t = i / n
    ang = 360 * turns * (0.5 - 0.5 * math.cos(math.pi * t))   # smooth continuous 360 turntable
    card = base.resize((int(W * 0.92), int(H * 0.92)), Image.BICUBIC)
    r = yrot(card, ang)
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=40, fill=255)
    rm = yrot(Image.merge("RGBA", (m, m, m, m)), ang).split()[3]
    r.putalpha(ImageChops.multiply(r.split()[3], rm))
    sh = Image.new("RGBA", bg.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), ((W - card.width) // 2 + 14, (H - card.height) // 2 + 24), rm)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(25)))
    bg.alpha_composite(r, ((W - card.width) // 2, (H - card.height) // 2))
    return bg
from PIL import ImageChops

# (start, n, clip, t0, src_dur, mode, z, cx, cy)
SEQ = [
    (0,   90,  "v1.mp4", 9.0,  3.0,  "plain", 1.05, 0.45, 0.35),
    (90,  150, "v2.mp4", 40.0, 10.0, "plain", 1.05, 0.50, 0.50),
    (240, 180, "v1.mp4", 13.0, 6.0,  "plain", 1.15, 0.45, 0.33),
    (420, 90,  "v4.mp4", 12.0, 3.0,  "plain", 1.20, 0.30, 0.50),
    (510, 180, "v3.mp4", 14.0, 6.0,  "plain", 1.30, 0.34, 0.55),
    (690, 90,  "v5.mp4", 22.0, 6.0,  "plain", 1.05, 0.50, 0.55),
    (780, 90,  "v5.mp4", 30.0, 3.0,  "plain", 1.10, 0.50, 0.55),
]
END0, N = 870, 960

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")

def text_for(f, img):
    if f < 90:
        put(img, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 34), 74, 1110, f - 2, track=4, style="rise")
        put(img, [("PULL", OFF)], BEB(170), 64, 1150, f - 4)
        put(img, [("DAY.", LIME)], BEB(170), 64, 1300, f - 4 - B)
    elif f < 240:
        g = f - 90; panel(img, 1180, 1340, g)
        sub(img, [("Hari ini: ", OFF), ("pull day.", LIME)], 1196, g - 2)
        sub(img, [("Pelan-pelan, yang penting ", OFF), ("datang.", LIME)], 1264, g - 2 * B)
    elif 240 <= f < 420:
        g = f - 240
        if g > 24:
            put(img, [("PELAN.", OFF)], BEB(150), 64, 1170, g - 26)
            put(img, [("KONTROL.", LIME)], BEB(150), 64, 1300, g - 26 - B)
    elif 510 <= f < 690:
        g = f - 510
        if g > 24:
            put(img, [("FOKUS", OFF)], BEB(150), 64, 1170, g - 26)
            put(img, [("DI FORM.", LIME)], BEB(150), 64, 1300, g - 26 - B)
    elif 690 <= f < 780:
        g = f - 690; panel(img, 280, 380, g); sub(img, [("Tutup pakai ", OFF), ("cardio.", LIME)], 296, g - 2)
    elif f >= 780:
        g = f - 780
        put(img, [("PULL DAY LU", OFF)], BEB(150), 64, 300, g)
        put(img, [("HARI APA?", LIME)], BEB(150), 64, 440, g - B)
        sub(img, [("Komen di bawah.", OFF)], 580, g - 3 * B)

def chip(img, g, dur):
    a = ease_out(g / 8) * (1 - ease_out((g - (dur - 15)) / 12) if g > dur - 15 else 1)
    if a <= 0: return
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30)
    t1 = "MY SOUND"; t2 = "  Break The Chain · @izzi_zean"
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(t1, font=f1) + 4 * len(t1) + d.textlength(t2, font=f2) + 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([60, 170, 60 + w, 230], radius=30, fill=(18, 18, 18, int(200 * a)))
    x = 90
    for ch in t1: dd.text((x, 182), ch, font=f1, fill=LIME + (int(255 * a),)); x += d.textlength(ch, font=f1) + 4
    dd.text((x, 182), t2, font=f2, fill=OFF + (int(255 * a),))
    img.alpha_composite(lay)


def frames():
    for (st, n, clip, t0, sd, mode, z, cx, cy) in SEQ:
        src = seg(clip, t0, sd, n)
        for i in range(n):
            f = st + i
            if mode == "orbit":
                img = orbit_frame(src[i], i, n, cx, cy, z)
                put(img, [("360°", LIME)], BEB(70), W - 190, 120, i, style="fade")
            else:
                img = place(src[i], z + 0.05 * i / n + snapz(i, 0.12, 6), cx, cy).convert("RGBA"); img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if f < 150: chip(img, f, 150)
            if mode == "plain" and i < 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - i / 3)))))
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
