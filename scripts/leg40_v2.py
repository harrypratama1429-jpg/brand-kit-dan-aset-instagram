"""Project Kaki 40 — Reel from existing leg footage. Story loop + sit-rise test as viewer challenge."""
import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_here, "real3x.py")).read()
exec(_s[:_s.index("# (start, n, src")])
CL = BASE + "/"
CHIPT = "Original Instrumental"
from PIL import ImageOps
_ph2 = {}
def photo(name):
    if name not in _ph2:
        im = ImageOps.exif_transpose(Image.open(CL + name)).convert("RGB")
        _ph2[name] = grade(np.asarray(im))
    return _ph2[name]

# (start, n, src, ss, z0, z1, cx, cy, kind, blur)
EDL = [
    (0,   75, "cine/c3_sneakers.png",     0,    1.00, 1.08, 0.55, 0.55, "hook",  False),
    (75,  80, "leg/l1.mp4",               17.0, 1.10, 1.16, 0.55, 0.55, "acl",   False),
    (155, 95, "leg/l2.mp4",               40.0, 1.10, 1.16, 0.45, 0.60, "riset", True),
    (250, 85, "leg/l2.mp4",               26.0, 1.00, 1.04, 0.50, 0.50, "tes",   True),
    (335, 70, "leg/l1.mp4",               24.0, 1.10, 1.16, 0.55, 0.55, "takut", False),
    (405, 80, "real/v3.mp4",              44.0, 1.15, 1.22, 0.50, 0.60, "mulai", False),
    (485, 80, "leg/l4.mp4",               28.0, 1.10, 1.16, 0.45, 0.62, "pelan", False),
    (565, 80, "leg/l3.mp4",               38.0, 1.15, 1.22, 0.50, 0.58, "tua",   False),
    (645, 90, "cine/c1_squat_hero_v2.jpg", 0,   1.00, 1.08, 0.50, 0.45, "cta",   False),
]
END0 = 735; N = END0 + 60
CUTS = tuple(e[0] for e in EDL[1:]) + (END0,)
GS = {}
for e in EDL: GS.setdefault(e[8], e[0])

def text(img, kind, g, f):
    big = lambda parts, y, d=0, s=150: put(img, parts, BEB(s), 86, y, g - d)
    small = lambda parts, y, d, s=40: put(img, parts, font("Mont800.ttf", s), 92, y, g - d, style="rise")
    KICK(img, "PROJECT KAKI 40", f, 170)
    if kind == "hook":
        big([("UMUR 40.", OFF)], 220, 0, 150); big([("KAKI GW ", OFF), ("KECIL.", LIME)], 370, 8, 150)
        small([("Dan ternyata ini bukan soal penampilan.", OFF)], 530, 24, 36)
    elif kind == "acl":
        big([("JARANG DILATIH.", OFF)], 220, 0, 125); big([("PERNAH CEDERA ", OFF), ("ACL.", LIME)], 345, 10, 125)
    elif kind == "takut":
        big([("HARUSNYA GW MAKIN", OFF)], 220, 0, 115); big([("TAKUT LATIHAN KAKI.", OFF)], 335, 6, 115)
    elif kind == "mulai":
        big([("JUSTRU KARENA ITU,", OFF)], 220, 0, 115); big([("GW ", OFF), ("MULAI.", LIME)], 340, 10, 170)
    elif kind == "tes":
        big([("GW LULUS GAK?", LIME)], 220, 0, 130)
        big([("TES: DUDUK DI LANTAI,", OFF)], 360, 8, 105); big([("BERDIRI LAGI", OFF)], 470, 14, 115)
        big([("TANPA TANGAN.", LIME)], 580, 20, 115)
    elif kind == "riset":
        small([("STUDI 2.002 ORANG UMUR 51-80 TAHUN:", OFF)], 230, 0, 38)
        big([("SKOR RENDAH =", OFF)], 290, 6, 125); big([("RISIKO ", OFF), ("±5X", LIME), (" LEBIH TINGGI", OFF)], 410, 12, 105)
        small([("Kaitan, bukan sebab-akibat · de Brito dkk., 2014", STEEL)], 545, 30, 28)
    elif kind == "pelan":
        big([("GAK LANGSUNG BERAT.", OFF)], 220, 0, 115); big([("PELAN, ", OFF), ("KONSISTEN.", LIME)], 340, 8, 130)
    elif kind == "tua":
        big([("TARGETNYA:", OFF)], 220, 0, 130); big([("BISA BANGUN SENDIRI", OFF)], 345, 6, 110)
        big([("PAS TUA.", LIME)], 455, 12, 130)
    elif kind == "cta":
        big([("HASILNYA?", LIME)], 220, 0, 150); big([("IKUTIN PROSESNYA.", OFF)], 370, 6, 120)
        small([("Lu juga coba tesnya. Skor lu berapa? Komen.", OFF)], 500, 20, 34)
        emo(img, "tanya", 330, 880, 1620, g - 10)

def frames():
    for (st, n, src, ss, z0, z1, cx, cy, kind, blur) in EDL:
        if src.endswith((".png", ".jpg")): seg = None; ph = photo(src)
        else: seg = read_seg(src, ss, n)
        for i in range(n):
            f = st + i; t = i / n
            im = ph if seg is None else seg[i]
            img = place(im, z0 + (z1 - z0) * t + snapz(i, 0.06, 6), cx, cy).convert("RGBA")
            if blur: img = blurbg(img)
            img.alpha_composite(OV_TOP)
            text(img, kind, f - GS[kind], f)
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
