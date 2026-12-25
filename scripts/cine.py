"""Kurang fit tapi tetap gerak — 4 cinematic photos, story loop. ~16s + end card."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "real3x.py")).read()
exec(_s[:_s.index("# (start, n, src")])
CL = BASE + "/cine/"
CHIPT = "Original Instrumental"
END0 = 510; N = END0 + 60

# (start, n, photo, z0, z1, cx, cy, kind, pos)
EDL = [
    (0,   95,  "c2_hands_hips.png", 1.00, 1.08, 0.45, 0.40, "s1", "bot"),
    (95,  95,  "c1_squat_hero_v2.jpg", 1.00, 1.08, 0.50, 0.40, "s2", "bot"),
    (190, 120, "c4_head_down.png",  1.00, 1.07, 0.62, 0.60, "s3", "top"),
    (310, 105, "c3_sneakers.png",   1.00, 1.08, 0.55, 0.62, "s4", "top"),
    (415, 95,  "c2_hands_hips.png", 1.12, 1.18, 0.45, 0.32, "cta", "top"),
]
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)

def text(img, kind, g, f, pos):
    yb = 1020 if pos == "bot" else 220
    big = lambda parts, y, d=0, s=150: put(img, parts, BEB(s), 86, y, g - d)
    small = lambda parts, y, d: put(img, parts, font("Mont800.ttf", 40), 92, y, g - d, style="rise")
    KICK(img, "FIT AT 40 · HARI INI", f, (yb - 50) if pos == "bot" else 170)
    if kind == "s1":
        big([("DARI KEMARIN", OFF)], yb, 0, 130); big([("BADAN ", OFF), ("GAK FIT.", LIME)], yb + 125, 8, 130)
    elif kind == "s2":
        big([("SKIP GYM?", OFF)], yb, 0, 150); big([("ATAU TETAP ", OFF), ("BERANGKAT?", LIME)], yb + 140, 10, 110)
    elif kind == "s3":
        big([("GW TETAP", OFF)], yb, 0, 150); big([("DATENG.", OFF)], yb + 140, 6, 150)
        big([("TAPI TIPIS-TIPIS AJA.", LIME)], yb + 300, 45, 95)
    elif kind == "s4":
        big([("GAK HARUS BERAT.", OFF)], yb, 0, 120); big([("YANG PENTING ", OFF), ("GERAK.", LIME)], yb + 120, 8, 120)
        small([("Dengerin badan. Ringan tetap dihitung.", OFF)], yb + 265, 30)
    elif kind == "cta":
        big([("LU KALAU LAGI GAK FIT:", OFF)], yb, 0, 100); big([("SKIP ATAU ", OFF), ("TIPIS-TIPIS?", LIME)], yb + 100, 6, 120)
        small([("Jawab di komen.", OFF)], yb + 240, 20)
        emo(img, "tanya", 330, 880, 1620, g - 10)

def frames():
    for (st, n, src, z0, z1, cx, cy, kind, pos) in EDL:
        ph = photo(src)
        for i in range(n):
            f = st + i; t = i / n
            img = place(ph, z0 + (z1 - z0) * t + snapz(i, 0.08, 6), cx, cy).convert("RGBA")
            if kind == "s3":
                gray = img.convert("L").convert("RGBA"); img = Image.blend(img, gray, 0.35)
            img.alpha_composite(OV_BOT if pos == "bot" else OV_TOP)
            text(img, kind, i, f, pos)
            if f < 95: chip2(img, f, 95, CHIPT)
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
