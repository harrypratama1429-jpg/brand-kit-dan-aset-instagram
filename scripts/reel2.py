"""Daily Grind: Back Day — 30s Reels from user clips, brand kit V1.1."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = sys.argv[1]; OUT = sys.argv[2]; PREVIEW = len(sys.argv) > 3
CL = BASE + "/clips_raw/"
W, H, FPS = 1080, 1920, 30
LIME = (212, 255, 0); OFF = (245, 245, 245); STEEL = (150, 150, 150); CARBON = (18, 18, 18)
F = BASE + "/fonts/"
def font(n, s): return ImageFont.truetype(F + n, s)
BEB = lambda s: font("Bebas.ttf", s)
B = 15  # frames per beat, 120 bpm

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back_out(t, s=1.6):
    t = min(max(t, 0), 1); t -= 1; return t * t * ((s + 1) * t + s) + 1

# ---------- grading (IZ Dark) at source resolution ----------
lum = lambda x: (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
def sat(x, s): L = lum(x); return L + (x - L) * s
def grade(arr):
    a = arr.astype(np.float32) / 255.
    mx = a.max(2); mn = a.min(2); s = (mx - mn) / (mx + 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    # only mute blues (stool, signage) — skin hues are never touched
    hb = np.clip(1 - np.abs(h - 220) / 40, 0, 1); loud = (hb * np.clip((s - 0.3) / 0.2, 0, 1))[..., None]
    x = sat(a, 0.85); x = x * (1 - loud) + sat(x, 0.2) * loud
    x = np.clip(x, 0, 1); x = x + 0.18 * (x - 0.45) * (1 - np.abs(2 * x - 1)) * 1.6
    x = np.clip(x * 1.02 - 0.02, 0, 1)
    sh = (1 - lum(x)) ** 3; x[..., 2:3] += 0.015 * sh; x[..., 0:1] -= 0.008 * sh
    hh, ww = x.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    dd = np.sqrt(((xx - ww / 2) / (ww * 0.75)) ** 2 + ((yy - hh * 0.5) / (hh * 0.75)) ** 2)
    x = x * (1 - 0.5 * np.clip(dd - 0.3, 0, 1)[..., None])
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))

def read_seg(clip, start, nframes, slow=False):
    path = CL + clip
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path]).decode().strip().split(","))
    vf = "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if slow else "fps=30"
    dur = nframes / (60 if slow else 30) + 0.2
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(dur), "-i", path, "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    out = [grade(fr[min(i, len(fr) - 1)]) for i in range(nframes)]
    return out

def place(im, zoom, cx, cy):
    """crop source (cx,cy as 0..1) at zoom, scale to 1080x1920."""
    sw, sh = im.size; h = sh / zoom; w = h * W / H
    if w > sw: w = sw; h = w * H / W
    x0 = min(max(cx * sw - w / 2, 0), sw - w); y0 = min(max(cy * sh - h / 2, 0), sh - h)
    out = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

def grad(top_alpha, top_len, bot_alpha, bot_len):
    y = np.arange(H, dtype=np.float32)[:, None]
    a = np.maximum(top_alpha * np.clip(1 - y / top_len, 0, 1) ** 1.3, bot_alpha * np.clip((y - (H - bot_len)) / bot_len, 0, 1) ** 1.3)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = CARBON; arr[..., 3] = (np.repeat(a, W, 1) * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")
OV = grad(0.8, 950, 0.75, 750)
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
    shadow = Image.new("RGBA", lay.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.6)))
    out = Image.alpha_composite(shadow, lay); _cache[key] = out; return out

def put(frame, parts, f, x, y, t, track=0, style="pop", alpha=1.0):
    if t < 0: return
    base = text_layer(parts, f, track); lay = base
    if style == "pop": s = 1.35 - 0.35 * back_out(t / 6); a = ease_out(t / 3); dy = 0
    elif style == "rise": s = 1.0; a = ease_out(t / 6); dy = 40 * (1 - ease_out(t / 8))
    else: s = 1.0; a = ease_out(t / 8); dy = 0
    a *= alpha
    if s != 1.0: lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))), Image.BICUBIC)
    if a < 1: al = lay.split()[3].point(lambda v: int(v * a)); lay = lay.copy(); lay.putalpha(al)
    frame.alpha_composite(lay, (int(x), int(y + dy - (lay.height - base.height) / 2)))

def label(fr, txt, t):
    """exercise label: lime bar with carbon text, bottom-left above UI zone."""
    if t < 0: return
    f = font("Mont800.ttf", 38); tl = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(txt, font=f) + 5 * len(txt)
    bw = int((tl + 40) * ease_out(t / 6))
    ImageDraw.Draw(fr).rectangle([72, 1300, 72 + bw, 1362], fill=LIME + (255,))
    if t >= 4: put(fr, [(txt, CARBON)], f, 90, 1302, t - 4, track=5, style="fade")

WM = lambda fr: put(fr, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 72, 1405, 99, alpha=0.7, style="fade")

def snapz(t, amt=0.15, dur=7): return amt * (1 - ease_out(t / dur)) if 0 <= t < dur else 0

# ---------- edit decision list ----------
# (start_frame, n_frames, clip, src_start, slow, zoom0, zoom1, cx, cy)
EDL = [
    (0,   90,  "c3.mp4", 7.5,  False, 1.05, 1.12, 0.60, 0.42),   # HOOK
    (90,  150, "c2.mp4", 6.0,  False, 1.02, 1.08, 0.55, 0.55),   # CONTEXT walk in & sit
    (240, 90,  "c1.mp4", 0.5,  False, 1.05, 1.12, 0.50, 0.62),   # cable row
    (330, 90,  "c2.mp4", 14.0, False, 1.45, 1.55, 0.40, 0.58),   # seated row
    (420, 90,  "c3.mp4", 9.0,  False, 1.05, 1.10, 0.62, 0.42),   # lat pulldown
    (510, 90,  "c3.mp4", 12.5, True,  1.25, 1.35, 0.65, 0.38),   # slow-mo
    (600, 60,  "c1.mp4", 4.0,  False, 1.30, 1.38, 0.50, 0.66),
    (660, 60,  "c2.mp4", 30.0, False, 1.55, 1.65, 0.40, 0.58),
    (720, 30,  "c3.mp4", 20.0, False, 1.10, 1.14, 0.62, 0.42),
    (750, 90,  "c3.mp4", 23.0, False, 1.05, 1.10, 0.62, 0.45),   # CTA: last reps, stand up
]
END0, N = 840, 900

def text_for(f, img):
    if f < 90:
        put(img, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 34), 74, 300, f - 2, track=4, style="rise")
        put(img, [("PULL", OFF)], BEB(210), 64, 345, f - 4)
        put(img, [("DAY.", LIME)], BEB(210), 64, 520, f - B)
    elif f < 240:
        g = f - 90
        put(img, [("Hari ini: ", OFF), ("pull day.", LIME)], font("Mont600.ttf", 52), 72, 330, g - 4, style="rise")
        put(img, [("3 gerakan. Fokus di form.", OFF)], font("Mont600.ttf", 52), 72, 405, g - 4 * B, style="rise")
    elif f < 510:
        g = (f - 240) % 90
        label(img, ["CABLE ROW", "SEATED ROW", "LAT PULLDOWN"][(f - 240) // 90], g)
    elif f < 600:
        g = f - 510
        put(img, [("NGGAK HARUS CEPAT.", OFF)], BEB(140), 64, 320, g)
        put(img, [("YANG PENTING ", OFF), ("RUTIN.", LIME)], BEB(140), 64, 450, g - 2 * B)
    elif f < 750:
        pass
    else:
        g = f - 750
        put(img, [("SET TERAKHIR.", OFF)], BEB(170), 64, 320, g)
        put(img, [("DONE FOR ", OFF), ("TODAY.", LIME)], BEB(170), 64, 470, g - B)
        put(img, [("Pull day lu biasanya hari apa?", OFF)], font("Mont600.ttf", 46), 72, 700, g - 3 * B, style="rise")

def end_card(g):
    img = Image.new("RGBA", (W, H), CARBON + (255,))
    put(img, [("IZZI ZEAN", OFF)], BEB(250), 64, 600, g, style="rise")
    if g >= 3:
        bw = int(330 * ease_out((g - 3) / 7)); ImageDraw.Draw(img).rectangle([72, 860, 72 + bw, 920], fill=LIME + (255,))
        if g >= 8: put(img, [("FIT AT 40", CARBON)], font("Mont800.ttf", 40), 86, 862, g - 8, track=5, style="fade")
    put(img, [("STRONGER EVERY DAY.", OFF)], BEB(92), 66, 960, g - 12, style="rise")
    put(img, [("Follow buat ikutin perjalanannya.", OFF)], font("Mont600.ttf", 42), 74, 1120, g - 22, style="rise")
    put(img, [("@izzi_zean", STEEL)], font("Mont600.ttf", 34), 74, 1190, g - 22, style="fade")
    if g > 48: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * (g - 48) / 12),)))
    return img

def frames():
    for (st, n, clip, ss, slow, z0, z1, cx, cy) in EDL:
        src = read_seg(clip, ss, n, slow)
        for i in range(n):
            f = st + i
            z = z0 + (z1 - z0) * i / n + snapz(i, 0.18 if st else 0.28, 8 if st == 0 else 6)
            img = place(src[i], z, cx, cy).convert("RGBA")
            img.alpha_composite(OV)
            text_for(f, img); WM(img)
            if st in (240, 510, 750) and i < 3:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - i / 3)))))
            yield f, img
    for g in range(N - END0):
        yield END0 + g, end_card(g)

def finish(img, f):
    out = img.convert("RGB")
    return Image.blend(out, Image.merge("RGB", [GRAIN[f % 4]] * 3), 0.03)

if PREVIEW:
    want = {20, 60, 160, 230, 280, 370, 460, 560, 640, 700, 800, 880}
    for f, img in frames():
        if f in want: finish(img, f).save(f"{BASE}/video/bd_{f:03d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
