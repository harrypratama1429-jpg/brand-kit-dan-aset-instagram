"""MINI IZZI shoe-cover promo. usage: promo.py BASE OUT [preview]"""
import sys, os, subprocess
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PURP = (178, 90, 255)
D = BASE + "/promo/"; OUT = sys.argv[2]
PV = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
T1, T2, T3, T4 = 4.0, 8.0, 11.0, 13.6; N = int(T4 * FPS)
def frames(path, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=30,scale=1080:1920:flags=lanczos", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return [Image.frombytes("RGB", (W, H), p[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(len(p) // (W * H * 3))]
F1 = frames(D + "s1.mp4", 120); F2 = frames(D + "s2.mp4", 120)
VS = 0.8; VW, VH = int(W * VS), int(H * VS); VY = H - VH
ry = np.arange(VH, dtype=np.float32)[:, None]; rx = np.arange(VW, dtype=np.float32)[None, :]
FE = (np.clip(ry / 140, 0, 1) * np.clip(rx / 60, 0, 1) * np.clip((VW - 1 - rx) / 60, 0, 1))[..., None]
def framed(fr):
    bg = fr.resize((W, H)).filter(ImageFilter.GaussianBlur(35))
    b = np.asarray(bg, np.float32) * 0.35 + np.array(CARBON, np.float32) * 0.65
    v = np.asarray(fr.resize((VW, VH), Image.LANCZOS), np.float32)
    x0 = (W - VW) // 2
    b[VY:, x0:x0 + VW] = b[VY:, x0:x0 + VW] * (1 - FE) + v * FE
    img = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert("RGBA")
    return img
P = [Image.open(D + "p23.png").convert("RGB"), Image.open(D + "p24.png").convert("RGB")]
def card(img, ph, t, k):
    z = 1.0 + 0.06 * t
    s = int(880 * z); c = ph.resize((s, s), Image.LANCZOS).crop(((s - 880) // 2, (s - 880) // 2, (s - 880) // 2 + 880, (s - 880) // 2 + 880))
    m = Image.new("L", (880, 880), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 879, 879], 40, fill=255)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([100, 470, 980, 1350], 40, fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    img.paste(c, (100, 450), m)
    ImageDraw.Draw(img).rounded_rectangle([100, 450, 979, 1329], 40, outline=PURP + (255,), width=5)
def chip(img, x, y, txt, g):
    if g < 0: return
    f = font("Mont800.ttf", 38); bb = f.getbbox(txt); w = bb[2] - bb[0]
    a = min(1, g / 6)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x, y, x + w + 52, y + 70], 35, fill=PURP + (int(235 * a),))
    d.text((x + 26, y + 12), txt, font=f, fill=(255, 255, 255, int(255 * a))); img.alpha_composite(ov)
    return x + w + 52 + 18
HL = [(0, 1.1, [("MUSIM HUJAN?", OFF)], None), (1.1, T1, [("SEPATU BASAH", OFF)], [("DULUAN.", PURP)]),
      (T1, T1 + 1.3, [("COVER SEPATU", OFF)], [("ANTI AIR.", PURP)]), (T1 + 1.3, T1 + 2.1, [("TINGGAL", OFF)], [("PASANG.", PURP)]),
      (T1 + 2.1, T1 + 2.95, [("GENANGAN?", OFF)], [("AMAN.", PURP)]), (T1 + 2.95, T2, [("SEPATU TETEP", OFF)], [("KERING.", PURP)])]
if not PV:
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in (PV or range(N)):
    t = f / FPS
    if t < T2:
        fr = F1[min(f, len(F1) - 1)] if t < T1 else F2[min(f - int(T1 * FPS), len(F2) - 1)]
        img = framed(fr)
        tg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tg)
        for y in range(0, 560): td.line([(0, y), (W, y)], fill=(10, 8, 14, int(230 * (1 - y / 560))))
        img = Image.alpha_composite(img, tg)
        for a0, a1, l1, l2 in HL:
            if a0 <= t < a1:
                g = int((t - a0) * FPS)
                if l2: put(img, l1, BEB(140), 70, 150, g); put(img, l2, BEB(140), 70, 290, g - 4)
                else: put(img, l1, BEB(150), 70, 170, g)
        if T1 <= t < T1 + 0.15: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - (t - T1) / 0.15)))))
    elif t < T3:
        k = 0 if t < T2 + 1.5 else 1; tl = t - (T2 + 1.5 * k)
        bg = P[k].resize((W, W)).resize((W, H)).filter(ImageFilter.GaussianBlur(40))
        img = Image.fromarray((np.asarray(bg, np.float32) * 0.3 + np.array(CARBON) * 0.7).astype(np.uint8)).convert("RGBA")
        card(img, P[k], tl, k)
        if k == 1 and tl < 0.25:
            prev = img.copy()
        g = int((t - T2) * FPS)
        put(img, [("COVER SEPATU", OFF)], BEB(120), 70, 170, g); put(img, [("ANTI AIR", PURP)], BEB(120), 70, 290, g - 4)
        x = 100
        for i, txt in enumerate(["BAHAN PVC", "SOL TEBAL", "TALI SERUT"]):
            gx = g - 10 - 8 * i
            if i < 2: x2 = chip(img, x, 1400, txt, gx); x = x2 if x2 else x
            else: chip(img, 100, 1490, txt, gx)
        if T2 <= t < T2 + 0.12: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), PURP + (int(140 * (1 - (t - T2) / 0.12)),)))
    else:
        g = int((t - T3) * FPS)
        img = Image.new("RGBA", (W, H), CARBON + (255,))
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([90, 700, 990, 1500], fill=PURP + (70,))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120)))
        th = P[1].resize((520, 520), Image.LANCZOS); m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 519, 519], 36, fill=255)
        pin = ease_out(min(1, g / 10)); img.paste(th, (280, 820 + int((1 - pin) * 120)), m)
        ImageDraw.Draw(img).rounded_rectangle([280, 820 + int((1 - pin) * 120), 799, 1339 + int((1 - pin) * 120)], 36, outline=PURP + (255,), width=5)
        put(img, [("CEK LINK", OFF)], BEB(170), 70, 340, g); put(img, [("DI ", OFF), ("BIO.", PURP)], BEB(170), 70, 520, g - 4)
        put(img, [("Biar sepatu tetep kering pas musim hujan.", OFF)], font("Mont600.ttf", 36), 70, 1420, g - 12, style="fade")
        put(img, [("Follow ", OFF), ("@izzi_zean", PURP)], font("Mont800.ttf", 44), 70, 1490, g - 16, style="fade")
        if f >= N - 10: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (f - (N - 10)) / 10))))
    put(img, [("FIT AT 40 · GEAR", PURP)], font("Mont800.ttf", 30), 74, 70, 99, track=4, style="fade")
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 28), 830, 68, 99, style="fade", alpha=0.75)
    if PV: img.convert("RGB").resize((360, 640)).save(D + f"pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
