"""MY SOUND: Ku Kan Terus Maju — lyric reel over gym footage (~37s)."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])

def soft_grade(a):
    a = a.astype(np.float32) / 255.
    L = lum(a); a = L + (a - L) * 0.85
    a = np.clip(a, 0, 1); a = a + 0.18 * (a - 0.45) * (1 - np.abs(2 * a - 1)) * 1.6
    sh = (1 - lum(a)) ** 3; a[..., 2:3] += 0.015 * sh
    hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    a = a * (1 - 0.45 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                                   "-of", "csv=p=0", path]).decode().replace("\n", ",").split(",")
    out = [x for x in out if x.strip()]
    w, h = int(out[0]), int(out[1]); rot = out[2] if len(out) > 2 else "0"
    if rot.strip().lstrip("-") in ("90", "270"): w, h = h, w
    return w, h

def seg(path, t0, n):
    w, h = probe(path)
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-t", f"{n / 30 + 0.3:.3f}", "-i", path,
                                   "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return [soft_grade(fr[min(i, len(fr) - 1)]) for i in range(n)]

B = BASE + "/"
CHUNKS = [  # (file, src_start, zoom, cx, cy)
    (B + "fri/v4.mp4", 16.0, 1.10, 0.50, 0.50), (B + "fri/r3.mp4", 14.0, 1.10, 0.55, 0.55),
    (B + "x/x3.mp4", 16.0, 1.10, 0.55, 0.55),   (B + "leg/l4.mp4", 26.0, 1.10, 0.55, 0.50),
    (B + "fri/r2.mp4", 13.0, 1.20, 0.50, 0.55), (B + "push/p2.mp4", 104.0, 1.20, 0.50, 0.52),
    (B + "x/x1.mp4", 20.0, 1.15, 0.50, 0.55),   (B + "leg/l2.mp4", 42.0, 1.10, 0.50, 0.55),
    (B + "fri/v3.mp4", 10.0, 1.10, 0.50, 0.50), (B + "fri/r3.mp4", 21.0, 1.18, 0.55, 0.55),
    (B + "push/p3.mp4", 28.0, 1.20, 0.45, 0.50), (B + "fri/v4.mp4", 22.0, 1.12, 0.50, 0.50),
    (B + "x/x4.mp4", 6.0, 1.10, 0.55, 0.55),    (B + "leg/l4.mp4", 40.0, 1.12, 0.55, 0.50),
    (B + "fri/r2.mp4", 21.0, 1.15, 0.50, 0.55), (B + "x/x4.mp4", 40.0, 1.08, 0.50, 0.50),
]
BAR = 4 * 60 / 129.2
T0 = 0.07
LYR = [
    [("TERUS MELANGKAH,", OFF), ("JANGAN MENYERAH!", LIME)],
    [("WALAU DUNIA", OFF), ("MENCOBA MENGHALANG", LIME)],
    [("TERUS BERLARI,", OFF), ("KEJAR MIMPIMU!", LIME)],
    [("JANGAN BIARKAN", OFF), ("HARAPAN BERLALU", LIME)],
    [("MESKI TERJATUH,", OFF), ("BANGKIT KEMBALI!", LIME)],
    [("TAK ADA YANG MAMPU", OFF), ("MENGHENTIKAN MIMPI", LIME)],
    [("SELAMA HATI", OFF), ("MASIH PERCAYA", LIME)],
    [("KU KAN TERUS MAJU", OFF), ("SELAMANYA!", LIME)],
]
CUT = [int(round((T0 + i * BAR) * 30)) for i in range(17)]
CUT[0] = 0
TAIL0 = CUT[16]; END0 = TAIL0 + 75; N = END0 + 90

def chip(img, g, dur):
    a = ease_out(g / 8) * (1 - ease_out((g - (dur - 15)) / 12) if g > dur - 15 else 1)
    if a <= 0: return
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30)
    t1 = "MY SOUND"; t2 = "  Ku Kan Terus Maju · @izzi_zean"
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(t1, font=f1) + 4 * len(t1) + d.textlength(t2, font=f2) + 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([60, 1320, 60 + w, 1380], radius=30, fill=(18, 18, 18, int(200 * a)))
    x = 90
    for ch in t1: dd.text((x, 1332), ch, font=f1, fill=LIME + (int(255 * a),)); x += d.textlength(ch, font=f1) + 4
    dd.text((x, 1332), t2, font=f2, fill=OFF + (int(255 * a),))
    img.alpha_composite(lay)

def frames():
    for ci in range(16):
        st, en = CUT[ci], CUT[ci + 1]; n = en - st
        path, t0, z0, cx, cy = CHUNKS[ci]
        src = seg(path, t0, n)
        li = ci // 2; lstart = CUT[li * 2]
        for i in range(n):
            f = st + i
            z = z0 + 0.05 * i / n + snapz(i, 0.14, 6)
            img = place(src[i], z, cx, cy).convert("RGBA"); img.alpha_composite(OV)
            g = f - lstart
            put(img, [LYR[li][0]], BEB(120), 64, 300, g)
            put(img, [LYR[li][1]], BEB(120), 64, 420, g - 8)
            if f < 150: chip(img, f, 150)
            WM(img)
            if i < 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - i / 3)))))
            yield f, img
    # tail: guitar starts — hold title on last clip
    src = seg(B + "x/x4.mp4", 41.9, END0 - TAIL0)
    for i in range(END0 - TAIL0):
        f = TAIL0 + i
        img = place(src[i], 1.1 + 0.05 * i / (END0 - TAIL0), 0.5, 0.5).convert("RGBA"); img.alpha_composite(OV)
        put(img, [("FIT AT 40 · MY SOUND", LIME)], font("Mont800.ttf", 34), 74, 300, i - 2, track=4, style="rise")
        put(img, [("KU KAN", OFF)], BEB(190), 64, 345, i - 4)
        put(img, [("TERUS MAJU.", LIME)], BEB(190), 64, 520, i - 12)
        chip(img, i, END0 - TAIL0 + 30); WM(img)
        yield f, img
    for g in range(N - END0): yield END0 + g, end_card(g)

if PREVIEW:
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{BASE}/maju/pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
