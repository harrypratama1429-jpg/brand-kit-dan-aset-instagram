"""REST DAY: Night walk / active recovery (~23s), brand kit V1.1. Reuses push.py helpers."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
D = BASE + "/m/"

def night_grade(arr):
    a = arr.astype(np.float32) / 255.
    a = np.clip(a, 0, 1) ** 0.92                      # lift shadows a little
    L = lum(a); a = L + (a - L) * 1.0
    a = a + 0.14 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    sh = (1 - lum(a)) ** 3; a[..., 2:3] += 0.012 * sh
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.4 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def vread(clip, start, n):
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{n / 30 + 0.3:.3f}", "-i", D + clip,
                                   "-vf", "fps=30,scale=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)
    return [night_grade(fr[min(i, len(fr) - 1)]) for i in range(n)]

# (start, n, clip, src, z0, z1, cx, cy)
SEQ = [
    (0,   90,  "m2.mov", 2.5,  1.05, 1.12, 0.50, 0.50),   # HOOK fountain
    (90,  150, "m1.mov", 0.3,  1.05, 1.10, 0.50, 0.50),   # walking path, red tree
    (240, 90,  "m3.mov", 7.0,  1.05, 1.10, 0.50, 0.45),   # 01
    (330, 75,  "m4.mov", 0.0,  1.35, 1.42, 0.50, 0.70),   # 02 pond (crop below the building sign)
    (405, 72,  "m5.mov", 0.0,  1.05, 1.10, 0.55, 0.30),   # 03 christmas tree
    (477, 63,  "m5.mov", 8.5,  1.05, 1.10, 0.50, 0.45),   # CTA
    (540, 60,  "m2.mov", 10.6, 1.05, 1.10, 0.50, 0.55),
]
END0, N = 600, 690

def panel(img, y0, y1, g):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, y0, W - 40, y1], radius=26, fill=(41, 41, 41, int(190 * ease_out(g / 6))))
    img.alpha_composite(lay)
def sub(img, parts, y, g): put(img, parts, font("Mont600.ttf", 50), 72, y, g, style="rise")

CARDS = [
    (240, 330, "01", [("TETAP ", OFF), ("GERAK", LIME)], ["Aktivitas ringan", "di hari istirahat."]),
    (330, 405, "02", [("BADAN ", OFF), ("GAK KAKU", LIME)], ["Jalan pelan bantu badan", "tetap enak setelah latihan."]),
    (405, 477, "03", [("KEPALA ", OFF), ("TENANG", LIME)], ["Udara malam, langkah pelan,", "pikiran lebih rileks."]),
]

def text_for(f, img):
    if f < 90:
        put(img, [("FIT AT 40 · REST DAY", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("NIGHT", OFF)], BEB(210), 64, 345, f - 4)
        put(img, [("WALK.", LIME)], BEB(210), 64, 520, f - B)
    elif f < 240:
        g = f - 90; panel(img, 280, 440, g)
        sub(img, [("Rest day ", OFF), ("bukan berarti diam.", LIME)], 296, g - 2)
        sub(img, [("Malam ini jalan santai aja.", OFF)], 364, g - 2 * B)
    elif f < 477:
        for a, b, num, head, lines in CARDS:
            if a <= f < b:
                g = f - a
                panel(img, 270, 560 + 62 * len(lines), g)
                put(img, [(num + " / 03", LIME)], font("Mont800.ttf", 38), 74, 300, g, track=5, style="rise")
                put(img, head, BEB(150), 64, 345, g - 3)
                for j, line in enumerate(lines):
                    put(img, [(line, OFF)], font("Mont600.ttf", 46), 72, 520 + j * 62, g - 8 - 4 * j, style="rise")
    elif f < 600:
        g = f - 477; panel(img, 270, 650, g)
        put(img, [("INI DIMANA", OFF)], BEB(150), 64, 300, g)
        put(img, [("HAYOOO?", LIME)], BEB(150), 64, 440, g - B)
        sub(img, [("Tebak di komentar.", OFF)], 585, g - 3 * B)

def frames():
    for (st, n, clip, ss, z0, z1, cx, cy) in SEQ:
        srcs = vread(clip, ss, n)
        for i in range(n):
            f = st + i
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.22 if st == 0 else 0.08, 8 if st == 0 else 5)
            img = place(srcs[i], z, cx, cy).convert("RGBA")
            img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if st in (240, 477) and i < 3:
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
