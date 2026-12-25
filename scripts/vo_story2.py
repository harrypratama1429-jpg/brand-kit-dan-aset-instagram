"""Minggu v2: same VO/subs, visuals mixed from all assets (gym, gym only). No kids."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "vo_story.py")).read()
exec(_s[:_s.index("def frames():")])
CL = BASE + "/"
from PIL import ImageOps
_ph2 = {}
def photo(name):
    if name not in _ph2:
        im = ImageOps.exif_transpose(Image.open(CL + name)).convert("RGB")
        if im.height > 2000: im = im.resize((im.width * 2000 // im.height, 2000), Image.LANCZOS)
        _ph2[name] = grade(np.asarray(im))
    return _ph2[name]

V = "vo2/"
EDL = [
    (0,   45, "wk/k03.jpeg",   0, 1.02, 1.10, 0.5, 0.30, "hook"),
    (45,  40, V+"x1.mp4",      0, 1.00, 1.06, 0.5, 0.5,  "hook"),
    (85,  45, "china/c12.jpg", 0, 1.05, 1.12, 0.5, 0.45, "hook"),
    (130, 70, V+"l3.mp4",      0, 1.00, 1.05, 0.5, 0.5,  "alasan"),
    (200, 100, "fri/p3.jpg",   0, 1.00, 1.10, 0.5, 0.6,  "sakit"),
    (300, 105, V+"p2.mp4",     0, 1.10, 1.20, 0.5, 0.45, "deddy"),
    (405, 55, "china/c11.jpg", 0, 1.05, 1.12, 0.5, 0.45, "bagus"),
    (460, 60, V+"c3.mp4",      0, 1.00, 1.06, 0.5, 0.45, "bagus"),
    (520, 60, "fri/p2.jpg",    0, 1.05, 1.12, 0.5, 0.5,  "dulu"),
    (580, 60, "wk/k05.jpeg",   0, 1.05, 1.12, 0.5, 0.45, "dulu"),
    (640, 30, "fri/p1.jpg", 0, 1.05, 1.12, 0.5, 0.5, "sehat"),
    (670, 28, V+"l1.mp4",      0, 1.00, 1.05, 0.5, 0.5,  "sehat"),
    (698, 28, V+"v3.mp4",      0, 1.00, 1.05, 0.5, 0.5,  "sehat"),
    (726, 28, V+"w01.mp4",     0, 1.00, 1.05, 0.5, 0.5,  "sehat"),
    (754, 28, V+"c1.mp4",      0, 1.00, 1.05, 0.5, 0.5,  "sehat"),
    (782, 28, V+"r2.mp4",      0, 1.00, 1.05, 0.5, 0.5,  "sehat"),
    (810, 45, V+"fv4.mp4",     0, 1.00, 1.06, 0.5, 0.5,  "mood"),
    (855, 45, V+"d7v4.mp4",    0, 1.00, 1.06, 0.5, 0.5,  "mood"),
    (900, 100, "real/p4.jpg", 0, 1.10, 1.18, 0.55, 0.45, "cta"),
]
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)
GS = {}
for e in EDL:                       # headline animates once per group of same kind
    if e[8] not in GS: GS[e[8]] = e[0]

def frames():
    for (st, n, src, ss, z0, z1, cx, cy, kind) in EDL:
        if src.endswith((".jpg", ".jpeg")): seg = None; ph = photo(src)
        else: seg = read_seg(src, ss, n)
        for i in range(n):
            f = st + i; t = i / n
            im = ph if seg is None else seg[i]
            img = place(im, z0 + (z1 - z0) * t + snapz(i, 0.08, 6), cx, cy).convert("RGBA")
            if kind in ("sakit", "dulu"):          # past = muted; "dulu" fully B/W for the head fake
                gray = img.convert("L").convert("RGBA"); img = Image.blend(img, gray, 0.6 if kind == "sakit" else 0.92)
            img.alpha_composite(OV_TOP)
            if kind == "hook" and f < 66:            # STAKES + BIG QUESTION
                KICK(img, "FIT AT 40 · CERITA GW", f, 170)
                put(img, [("17 TAHUN", LIME)], BEB(190), 86, 215, f)
                put(img, [("GAK PERNAH", OFF)], BEB(130), 86, 400, f - 5)
                put(img, [("BERHENTI.", OFF)], BEB(130), 86, 520, f - 9)
                put(img, [("INI ALASANNYA.", LIME)], font("Mont800.ttf", 40), 92, 665, f - 18, style="rise")
            elif kind == "hook":
                head(img, kind, f - 66, f)
            else:
                head(img, kind, f - GS[kind], f)
            if kind == "deddy" and f >= 372:         # REHOOK
                put(img, [("YANG KE-3 ", OFF), ("PALING JUJUR", LIME), (" >>", LIME)], font("Mont800.ttf", 42), 92, 630, f - 372, style="rise")
            if kind == "sehat" and f < 652:          # colour snaps back on SEHAT
                img.alpha_composite(Image.new("RGBA", (W, H), LIME + (int(90 * (1 - (f - 640) / 12)),)))
            subtitle(img, f)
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
