"""Part 2: Gak Fit, Tetap Gerak — the actual light session (today's footage). Story loop."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "real3x.py")).read()
exec(_s[:_s.index("# (start, n, src")])
CL = BASE + "/fit2/"
CHIPT = "Original Instrumental"
END0 = 660; N = END0 + 60

# (start, n, clip, ss, z0, z1, cx, cy, kind)
EDL = [
    (0,   60, "w1.mp4", 10.0, 1.00, 1.05, 0.50, 0.30, "hook"),
    (60,  70, "w1.mp4", 31.0, 1.00, 1.05, 0.50, 0.30, "q"),
    (130, 80, "w1.mp4", 35.5, 1.00, 1.05, 0.50, 0.30, "s1"),
    (210, 90, "w3.mp4", 24.0, 1.00, 1.05, 0.50, 0.30, "s2"),
    (300, 90, "w2.mp4", 24.0, 1.00, 1.05, 0.50, 0.30, "s3"),
    (390, 90, "w5.mp4", 13.0, 1.00, 1.05, 0.50, 0.30, "s4"),
    (480, 90, "w1.mp4", 75.0, 1.00, 1.05, 0.50, 0.30, "fake"),
    (570, 90, "w4.mp4", 36.5, 1.00, 1.05, 0.50, 0.30, "cta"),
]
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)

Y = 1180
WM = lambda fr: put(fr, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 72, 1500, 99, alpha=0.7, style="fade")
def text(img, kind, g, f):
    big = lambda parts, k, d=0, s=118: put(img, parts, BEB(s), 86, Y + k * 112, g - d)
    small = lambda parts, y, d: put(img, parts, font("Mont800.ttf", 36), 92, y, g - d, style="rise")
    KICK(img, "GAK FIT, TETAP GERAK · PART 2", f, Y - 48)
    if kind == "hook":
        big([("BADAN LAGI", OFF)], 0); big([("GAK FIT.", LIME)], 1, 6)
    elif kind == "q":
        big([("TIPIS-TIPIS ITU", OFF)], 0); big([("KAYAK ", OFF), ("GIMANA?", LIME)], 1, 6)
    elif kind in ("s1", "s2", "s3", "s4"):
        num = {"s1": "01", "s2": "02", "s3": "03", "s4": "04"}[kind]
        l1, l2 = {"s1": ("PEMANASAN", "DULU."), "s2": ("BEBAN", "TURUNIN."),
                  "s3": ("GERAK PELAN,", "KONTROL."), "s4": ("STOP SEBELUM", "MAKSA.")}[kind]
        big([(num + "  ", LIME), (l1, OFF)], 0); big([(l2, LIME)], 1, 6)
    elif kind == "fake":
        big([("BUKAN NGEJAR PUMP.", OFF)], 0); big([("NGEJAR ", OFF), ("MOOD.", LIME)], 1, 30)
    elif kind == "cta":
        big([("LU KALAU GAK FIT:", OFF)], 0, 0, 100); big([("SKIP ATAU ", OFF), ("TIPIS-TIPIS?", LIME)], 1, 6, 112)
        small([("Jawab di komen. Part 1 ada di profil.", OFF)], Y + 240, 20)
        emo(img, "tanya", 300, 880, 600, g - 10)

def frames():
    for (st, n, clip, ss, z0, z1, cx, cy, kind) in EDL:
        seg = read_seg(clip, ss, n)
        for i in range(n):
            f = st + i; t = i / n
            img = place(seg[i], z0 + (z1 - z0) * t + snapz(i, 0.06, 6), cx, cy).convert("RGBA")
            img.alpha_composite(OV_BOT)
            text(img, kind, i, f)
            if f < 120: chip2(img, f, 120, CHIPT)
            else: WM(img)
            for cut in CUTS:
                if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - (f - cut) / 3)))))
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
