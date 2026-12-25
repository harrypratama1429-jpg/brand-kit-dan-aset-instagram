"""Push Day reel (existing footage): opener v2 (11s) -> 5 exercise clips -> CTA -> end card. 36s."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_op = open(os.path.join(_here, "pushopen2.py")).read()
_op = _op[:_op.rindex("if PREVIEW:")]
_op = _op.replace("INTRO, SEG = 45, 57", "INTRO, SEG = 30, 60")
_op = _op.replace('("MACHINE SHOULDER PRESS", "SHOULDER", "BAHU DEPAN · TRISEP", ex_spress)', '("SHOULDER PRESS", "SHOULDER", "BAHU DEPAN · TRISEP", ex_spress)')
_op = _op.replace("p = 0.5 - 0.5 * math.cos(2 * math.pi * max(g - 6, 0) / 42)", "p = 0.5 - 0.5 * math.cos(2 * math.pi * max(g - 6, 0) / 45)")
exec(_op)
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
OPEN_N = INTRO + SEG * 5   # 330

def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                                   "-of", "csv=p=0", path]).decode().replace("\n", ",").split(",")
    out = [x for x in out if x.strip()]; w, h = int(out[0]), int(out[1])
    if len(out) > 2 and out[2].strip().lstrip("-") in ("90", "270"): w, h = h, w
    return w, h

def seg(path, start, n, slow=False):
    w, h = probe(path)
    vf = "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if slow else "fps=30"
    dur = n / (60 if slow else 30) + 0.3
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(dur), "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return [grade(fr[min(i, len(fr) - 1)]) for i in range(n)]

# (start, n, path, src_t, slow, z0, z1, cx, cy, idx)
CLIPS = [
    (330, 120, BASE + "/fri2/w01.mp4", 14.0, False, 1.05, 1.12, 0.50, 0.55, 1),   # incline bench press
    (450, 120, BASE + "/fri2/w02.mp4", 9.0,  False, 1.05, 1.12, 0.50, 0.55, 2),   # chest fly (pec deck)
    (570, 120, BASE + "/x/x1.mp4",     14.0, True,  1.10, 1.16, 0.50, 0.50, 3),   # cable lateral raise, slow
    (690, 120, BASE + "/x/x2.mp4",     21.0, False, 1.05, 1.12, 0.55, 0.55, 4),   # shoulder press
    (810, 120, BASE + "/x/x3.mp4",     16.0, False, 1.05, 1.12, 0.55, 0.55, 5),   # cable pushdown
    (930, 90,  BASE + "/fri2/w01.mp4", 30.0, False, 1.10, 1.16, 0.50, 0.55, 0),   # CTA
]
END0, N = 1020, 1080

def chip(img, idx, g):
    if idx == 0: return
    k = ease_out(g / 8)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([72, 150, 262, 222], radius=36, fill=CARBON + (int(200 * k),), outline=LIME + (int(255 * k),), width=2)
    img.alpha_composite(lay)
    put(img, [(f"{idx:02d}", LIME), ("/05", STEEL)], BEB(54), 104, 158, g, style="fade")
    # progress line
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(5):
        x0 = 72 + j * 188
        d.rounded_rectangle([x0, 110, x0 + 172, 116], radius=3, fill=(255, 255, 255, int(70 * k)))
        if j < idx: d.rounded_rectangle([x0, 110, x0 + 172, 116], radius=3, fill=LIME + (int(255 * k),))
    img.alpha_composite(lay)

def text(img, idx, g):
    if idx == 0:
        put(img, [("SET TERAKHIR.", OFF)], BEB(160), 64, 300, g)
        put(img, [("DONE FOR ", OFF), ("TODAY.", LIME)], BEB(160), 64, 445, g - B)
        put(img, [("Push day lu biasanya hari apa?", OFF)], font("Mont600.ttf", 46), 72, 660, g - 3 * B, style="rise")

def frames(only=None):
    for f in range(OPEN_N):
        if only is None or f in only: yield f, frame(f)
    for (st, n, path, t0, slow, z0, z1, cx, cy, idx) in CLIPS:
        if only is not None and not any(st <= x < st + n for x in only): continue
        src = seg(path, t0, n, slow)
        for i in range(n):
            f = st + i
            if only is not None and f not in only: continue
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.18 if st != 330 else 0.3, 7)
            img = place(src[i], z, cx, cy).convert("RGBA"); img.alpha_composite(OV)
            chip(img, idx, i); text(img, idx, i); WM(img)
            if i < 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int((150 if st == 330 else 90) * (1 - i / 3)))))
            yield f, img
    for g in range(N - END0):
        if only is None or END0 + g in only: yield END0 + g, end_card(g)

if PREVIEW:
    want = set(map(int, sys.argv[3].split(",")))
    for f, img in frames(want): finish(img, f).save(f"{D}rv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
