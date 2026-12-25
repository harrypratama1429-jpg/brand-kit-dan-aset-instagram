import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = sys.argv[1]           # scratchpad dir
OUT = sys.argv[2]            # output mp4 (video only)
PREVIEW = len(sys.argv) > 3  # write some stills instead
W, H, FPS, N = 1080, 1920, 30, 600
LIME = (212, 255, 0); OFF = (245, 245, 245); CRIM = (229, 57, 53); STEEL = (150, 150, 150); CARBON = (18, 18, 18)
F = BASE + "/fonts/"
def font(n, s): return ImageFont.truetype(F + n, s)
BEB = lambda s: font("Bebas.ttf", s)

src = {k: Image.open(f"{BASE}/photos/{k}.jpg").convert("RGB") for k in ("g1", "g2", "g3")}

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back_out(t, s=1.6):
    t = min(max(t, 0), 1); t -= 1; return t * t * ((s + 1) * t + s) + 1

def bg(key, zoom, cx, cy):
    im = src[key]; sw, sh = im.size
    h = sh / zoom; w = h * W / H
    x0 = min(max(cx - w / 2, 0), sw - w); y0 = min(max(cy - h / 2, 0), sh - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

# overlays
def grad(top_alpha, top_len, bot_alpha, bot_len):
    a = np.zeros((H, 1), np.float32)
    y = np.arange(H, dtype=np.float32)[:, None]
    a = np.maximum(a, top_alpha * np.clip(1 - y / top_len, 0, 1) ** 1.3)
    a = np.maximum(a, bot_alpha * np.clip((y - (H - bot_len)) / bot_len, 0, 1) ** 1.3)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = CARBON; arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")
OV = grad(0.85, 1100, 0.7, 700)
OV_HEAVY = grad(0.92, 1250, 0.8, 800)
rng = np.random.default_rng(3)
GRAIN = [Image.fromarray(np.clip(128 + rng.normal(0, 9, (H // 2, W // 2)), 0, 255).astype(np.uint8)).resize((W, H)) for _ in range(4)]

_cache = {}
def text_layer(parts, f, track=0):
    key = (tuple(parts), f.path, f.size, track)
    if key in _cache: return _cache[key]
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    wsum = sum(d.textlength(t, font=f) + track * len(t) for t, _ in parts)
    asc, desc = f.getmetrics()
    lay = Image.new("RGBA", (int(wsum) + 20, asc + desc + 20), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay); x = 4
    for t, c in parts:
        for ch in t:
            dd.text((x, 6), ch, font=f, fill=c + (255,)); x += dd.textlength(ch, font=f) + track
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(8))
    shadow = Image.new("RGBA", lay.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.55)))
    out = Image.alpha_composite(shadow, lay)
    _cache[key] = out; return out

def put(frame, parts, f, x, y, t, track=0, style="pop", alpha=1.0):
    """t = frames since appear (negative = hidden)."""
    if t < 0: return
    lay = text_layer(parts, f, track)
    if style == "pop":
        s = 1.35 - 0.35 * back_out(t / 6); a = ease_out(t / 3); dy = 0
    elif style == "rise":
        s = 1.0; a = ease_out(t / 6); dy = 40 * (1 - ease_out(t / 8))
    else:
        s = 1.0; a = ease_out(t / 8); dy = 0
    a *= alpha
    if s != 1.0:
        lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))), Image.BICUBIC)
    if a < 1:
        al = lay.split()[3].point(lambda v: int(v * a)); lay = lay.copy(); lay.putalpha(al)
    yy = int(y + dy - (lay.height - text_layer(parts, f, track).height) / 2)
    frame.alpha_composite(lay, (int(x), yy))

WM = lambda fr: put(fr, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 72, 1405, 99, alpha=0.7, style="fade")

def snap(f, cut, amt=0.16, dur=7):
    """extra zoom right after a cut (snap zoom), eases out."""
    t = f - cut
    return amt * (1 - ease_out(t / dur)) if 0 <= t < dur else 0

def render(f):
    B = 15  # frames per beat @120bpm
    if f < 180:                                   # S1 + S2: photo 1
        z = 1.06 + 0.10 * f / 180 + snap(f, 0, 0.25, 9)
        img = bg("g1", z, 600, 560).convert("RGBA")
        img.alpha_composite(OV if f < 90 else OV_HEAVY)
        if f < 90:
            put(img, [("FIT AT 40 · THE SERIES", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
            put(img, [("FIT AT", OFF)], BEB(230), 64, 350, f - 4)
            dx = ImageDraw.Draw(Image.new("RGB",(1,1))).textlength("FIT AT ", font=BEB(230))
            put(img, [("40.", LIME)], BEB(230), 64 + dx, 350, f - B)
        else:
            put(img, [("BUKAN ", STEEL), ("ATLET.", OFF)], BEB(170), 64, 320, f - 90)
            put(img, [("BUKAN ", STEEL), ("TRAINER.", OFF)], BEB(170), 64, 470, f - 90 - 2 * B)
        WM(img)
    elif f < 300:                                 # S3: photo 2
        g = f - 180
        z = 1.12 + 0.08 * g / 120 + snap(f, 180)
        img = bg("g2", z, 590, 700 - 40 * g / 120).convert("RGBA")
        img.alpha_composite(OV)
        put(img, [("CUMA ORANG YANG", OFF)], BEB(150), 64, 300, g)
        put(img, [("TETAP ", OFF), ("DATANG.", LIME)], BEB(205), 64, 430, g - 2 * B)
        put(img, [("Tiap minggu. Pelan-pelan.", OFF)], font("Mont600.ttf", 44), 72, 680, g - 4 * B, style="rise")
        WM(img)
    elif f < 420:                                 # S4: photo 3 mono, NO EXCUSES
        g = f - 300
        z = 1.10 + 0.07 * g / 120 + snap(f, 300, 0.2)
        img = bg("g3", z, 600, 760).convert("RGBA")
        img.alpha_composite(OV_HEAVY)
        put(img, [("NO EXCUSES", CRIM)], font("Mont800.ttf", 34), 74, 300, g, track=4, style="rise")
        put(img, [("ADA HARI ", OFF), ("CAPEK.", CRIM)], BEB(185), 64, 350, g - 2)
        put(img, [("ADA HARI ", OFF), ("MALES.", CRIM)], BEB(185), 64, 520, g - 2 * B)
        put(img, [("Badan nggak selalu mau.", OFF)], font("Mont600.ttf", 44), 72, 760, g - 4 * B, style="rise")
        WM(img)
    elif f < 510:                                 # S5: close-up photo 1
        g = f - 420
        z = 1.40 + 0.08 * g / 90 + snap(f, 420, 0.3, 8)
        img = bg("g1", z, 560, 525).convert("RGBA")
        img.alpha_composite(OV)
        put(img, [("TAPI GW TETAP", OFF)], BEB(150), 64, 300, g)
        put(img, [("SHOWING UP.", LIME)], BEB(225), 64, 430, g - B)
        put(img, [("“Progress, not perfection.”", OFF)], font("Playfair.ttf", 54), 72, 700, g - 3 * B, style="fade")
        WM(img)
    else:                                         # S6: end card
        g = f - 510
        img = Image.new("RGBA", (W, H), CARBON + (255,))
        # faint photo behind
        ph = bg("g2", 1.15, 590, 800).convert("L").convert("RGBA")
        ph.putalpha(int(255 * 0.16 * ease_out(g / 15))); img.alpha_composite(ph)
        put(img, [("IZZI ZEAN", OFF)], BEB(250), 64, 560, g, style="rise")
        if g >= 4:
            bw = int(330 * ease_out((g - 4) / 8))
            ImageDraw.Draw(img).rectangle([72, 820, 72 + bw, 880], fill=LIME + (255,))
            if g >= 10:
                put(img, [("FIT AT 40", CARBON)], font("Mont800.ttf", 40), 86, 822, g - 10, track=5, style="fade")
        put(img, [("STRONGER EVERY DAY.", OFF)], BEB(92), 66, 920, g - B, style="rise")
        put(img, [("PROGRESS, NOT PERFECTION.", LIME)], font("Mont800.ttf", 40), 74, 1120, g - 2 * B, track=3, style="rise")
        put(img, [("Follow buat ikutin perjalanannya.", OFF)], font("Mont600.ttf", 42), 74, 1185, g - 3 * B, style="rise")
        put(img, [("@izzi_zean", STEEL)], font("Mont600.ttf", 34), 74, 1290, g - 3 * B, style="fade")
        if g > 75:  # fade out last 0.5s
            dark = Image.new("RGBA", (W, H), CARBON + (int(255 * (g - 75) / 15),)); img.alpha_composite(dark)
    # flash on hard cuts
    for c in (300, 420):
        if 0 <= f - c < 3:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - (f - c) / 3)))); img.alpha_composite(fl)
    out = img.convert("RGB")
    out = Image.blend(out, Image.merge("RGB", [GRAIN[f % 4]] * 3), 0.035)
    return out

if PREVIEW:
    for f in [20, 45, 140, 260, 380, 480, 580]:
        render(f).save(f"{BASE}/photos/frame_{f:03d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(render(f).tobytes())
    p.stdin.close(); p.wait()
