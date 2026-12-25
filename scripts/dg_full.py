"""DAILY GRIND: Full body day — 20s from 10 Des footage. Face-first hook, no exercise labels."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "real3x.py")).read()
exec(_s[:_s.index("# (start, n, src")])
N = 660; END0 = 600
CHIPT = "Break The Chain"

# (start, n, src, ss, slow, z0, z1, cx, cy, kind)
EDL = [
    (0,    45, "p4.jpg", 0,    False, 1.10, 1.18, 0.55, 0.35, "hook"),
    (45,  105, "v3.mp4", 44.0, False, 1.15, 1.22, 0.45, 0.6,  "a"),
    (150, 100, "v4.mp4", 22.0, False, 1.10, 1.16, 0.35, 0.5,  "b"),
    (250, 100, "v5.mp4", 18.0, False, 1.08, 1.14, 0.5, 0.55,  "c"),
    (350, 110, "v3.mp4", 50.0, True,  1.30, 1.38, 0.45, 0.62, "slow"),
    (460, 140, "v1.mp4", 14.6, False, 1.00, 1.10, 0.5, 0.5,   "cta"),
]
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)

def overlay(img, kind, g, f):
    KICK(img, "FIT AT 40 · DAILY GRIND", f, 170)
    if kind == "hook":
        put(img, [("FULL BODY", OFF)], BEB(190), 86, 215, g)
        put(img, [("DAY.", LIME)], BEB(190), 86, 400, g - 6)
    elif kind == "a":
        put(img, [("HARI INI:", OFF)], BEB(130), 86, 220, g)
        put(img, [("FULL ", OFF), ("BODY.", LIME)], BEB(130), 86, 350, g - 6)
    elif kind == "b":
        put(img, [("3 GERAKAN.", OFF)], BEB(130), 86, 220, g)
        put(img, [("FOKUS DI ", OFF), ("FORM.", LIME)], BEB(130), 86, 350, g - 6)
    elif kind == "c":
        put(img, [("GAK HARUS", OFF)], BEB(130), 86, 220, g)
        put(img, [("BERAT. ", OFF), ("RUTIN.", LIME)], BEB(130), 86, 350, g - 6)
    elif kind == "slow":
        put(img, [("PELAN.", OFF)], BEB(130), 86, 220, g)
        put(img, [("KONTROL. ", OFF), ("ULANG.", LIME)], BEB(130), 86, 350, g - 8)
    elif kind == "cta":
        put(img, [("FULL BODY DAY LU", OFF)], BEB(110), 86, 220, g)
        put(img, [("BIASANYA ", OFF), ("HARI APA?", LIME)], BEB(110), 86, 330, g - 6)
        put(img, [("Komen di bawah. Follow buat latihan berikutnya.", OFF)], font("Mont600.ttf", 34), 94, 460, g - 20, style="rise")
        emo(img, "jempol", 300, 900, 1560, g - 30)

def frames():
    for (st, n, src, ss, slow, z0, z1, cx, cy, kind) in EDL:
        if src.endswith(".jpg"): seg = None; ph = photo(src)
        else: seg = read_seg(src, ss, n, slow)
        for i in range(n):
            f = st + i; t = i / n
            im = ph if seg is None else seg[i]
            img = place(im, z0 + (z1 - z0) * t + snapz(i, 0.12, 6), cx, cy).convert("RGBA")
            img.alpha_composite(OV_TOP)
            overlay(img, kind, i, f)
            if f < 150: chip2(img, f, 150, CHIPT)
            else: WM(img)
            for cut in CUTS:
                if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - cut) / 3)))))
            yield f, img
    for g in range(N - END0):
        yield END0 + g, end_card(g)

if PREVIEW:
    want = set(map(int, sys.argv[3].split(",")))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{BASE}/pv_{f:04d}.jpg", quality=85)
        if f >= max(want): break
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
