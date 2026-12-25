"""MY SOUND: Ku Kan Terus Maju — lyric-only design (~35s), brand kit V1.1."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
_m = open(os.path.join(_here, "maju.py")).read()
exec(_m[_m.index("BAR = "):_m.index("def chip(")])
exec(_m[_m.index("def chip("):_m.rindex("def frames():")].replace("1320", "1330").replace("1380", "1390").replace("1332", "1342"))
GRAPHITE = (41, 41, 41)

# audio analysis for visualizer
raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", BASE + "/maju/song.mp3", "-t", str(N / 30 + 1), "-ac", "1", "-ar", "22050", "-f", "f32le", "-"])
AU = np.frombuffer(raw, np.float32); SRA = 22050; HOPA = SRA // 30
NB = 24
def bands(f):
    s = AU[f * HOPA: f * HOPA + 2048]
    if len(s) < 2048: s = np.pad(s, (0, 2048 - len(s)))
    F = np.abs(np.fft.rfft(s * np.hanning(2048)))
    edges = np.geomspace(40, 9000, NB + 1); fr = np.fft.rfftfreq(2048, 1 / SRA)
    return np.array([F[(fr >= edges[i]) & (fr < edges[i + 1])].mean() if np.any((fr >= edges[i]) & (fr < edges[i + 1])) else 0 for i in range(NB)])
BANDS = np.array([bands(f) for f in range(N)]); BANDS = np.log1p(BANDS); BANDS /= np.percentile(BANDS, 98, axis=0) + 1e-6
BANDS = np.clip(BANDS, 0, 1.2)
RMS = np.array([np.sqrt(np.mean(AU[f * HOPA:(f + 1) * HOPA] ** 2) + 1e-9) for f in range(N)]); RMS /= np.percentile(RMS, 98)
SM = np.convolve(RMS, np.ones(4) / 4, "same")

yy, xx = np.mgrid[0:H, 0:W]
GLOW = np.exp(-(((xx - W * 0.5) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.35)) ** 2)).astype(np.float32)

def background(f):
    a = 0.10 + 0.10 * min(1.0, SM[min(f, N - 1)])
    arr = np.zeros((H, W, 3), np.float32) + np.array(CARBON, np.float32)
    arr += (np.array(GRAPHITE, np.float32) - np.array(CARBON, np.float32)) * (GLOW * (1.6 + 2.5 * a))[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # slow diagonal accent lines
    off = (f * 1.2) % 160
    for k in range(-4, 16):
        x = k * 160 + off
        d.line([(x, H), (x + 700, H - 700)], fill=(30, 30, 30, 255), width=2)
    return img

def visualizer(img, f, y=1290, h=130, alpha=1.0):
    d = ImageDraw.Draw(img); bw = 26; gap = 12; x0 = 72
    for i in range(NB):
        v = float(BANDS[min(f, N - 1), i]); bh = int(8 + h * v)
        col = LIME if i < NB * 0.35 else OFF
        a = int(255 * alpha * (0.9 if col == LIME else 0.55))
        d.rounded_rectangle([x0 + i * (bw + gap), y - bh, x0 + i * (bw + gap) + bw, y], radius=6, fill=col + (a,))

def words_reveal(img, parts, g, x, y, size, dur):
    """reveal word by word over 55% of the line duration."""
    allw = []
    for text, col in parts:
        for w_ in text.split(" "): allw.append((w_, col))
    step = max(3, int(dur * 0.55 / max(1, len(allw))))
    f_ = BEB(size); d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    cx, cy = x, y; line_h = int(size * 0.98)
    for k, (w_, col) in enumerate(allw):
        ww = d.textlength(w_ + " ", font=f_)
        if cx + ww > W - 60: cx = x; cy += line_h
        put(img, [(w_, col)], f_, cx, cy, g - k * step)
        cx += ww
    return cy + line_h

def frames():
    for f in range(N):
        if f >= END0: yield f, end_card(f - END0); continue
        img = background(f)
        put(img, [("FIT AT 40 · MY SOUND", LIME)], font("Mont800.ttf", 32), 74, 240, f - 2, track=4, style="rise")
        put(img, [("KU KAN TERUS MAJU", STEEL)], font("Mont800.ttf", 32), 74, 286, f - 6, track=3, style="rise")
        if f < TAIL0:
            li = min(7, max(i for i in range(8) if f >= CUT[i * 2]))
            st = CUT[li * 2]; en = CUT[li * 2 + 2] if li < 7 else TAIL0; g = f - st; dur = en - st
            if li > 0:
                prev = " ".join(t for t, _ in LYR[li - 1])
                put(img, [(prev, (90, 90, 90))], BEB(64), 66, 470, 99, style="fade")
            yend = words_reveal(img, LYR[li], g, 64, 560, 128, dur)
            # progress underline
            p = min(1.0, g / max(1, dur)); d = ImageDraw.Draw(img)
            d.rectangle([72, yend + 26, 72 + int(500 * p), yend + 36], fill=LIME + (255,))
            # beat pulse ring on strong hits
            if SM[f] > 0.85:
                d.rectangle([60, 470 - 6, 66, yend + 10], fill=LIME + (int(255 * min(1, SM[f] - 0.6)),))
            visualizer(img, f)
            if f < 150: chip(img, f, 150)
        else:
            i = f - TAIL0
            put(img, [("KU KAN", OFF)], BEB(220), 64, 520, i - 2)
            put(img, [("TERUS MAJU.", LIME)], BEB(220), 64, 720, i - 10)
            visualizer(img, f, alpha=1.0)
            chip(img, i, END0 - TAIL0 + 30)
        WM(img)
        yield f, img

if PREVIEW:
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{BASE}/maju/lv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
