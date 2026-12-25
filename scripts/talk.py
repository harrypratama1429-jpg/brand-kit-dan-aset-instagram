"""MINI IZZI talking-head from a VO. usage: talk.py BASE AUDIO BG OUT [kicker]
BG: 'brand' or path to image."""
import sys, os, subprocess, math, random
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PURP = (178, 90, 255)
AUD, BGP, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
KICK = sys.argv[5] if len(sys.argv) > 5 else "FIT AT 40 · MINI IZZI"
SCRIPT = open(sys.argv[6]).read().split() if len(sys.argv) > 6 else None
RIG = BASE + "/talk/rig/"
# ---- audio envelope
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", AUD, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
DUR = len(x) / 16000; N = int(DUR * FPS) + 30
hop = 16000 // FPS
x = np.concatenate([x, np.zeros(hop * 40, np.float32)])
env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(N)])
env = np.nan_to_num(env, nan=0.0)
env = env / (np.percentile(env[env > 1e-4], 95) + 1e-9)
env = np.convolve(env, [0.25, 0.5, 0.25], "same")
# ---- mouth sequence with min hold
seq = []; cur = "A"; hold = 0
for f in range(N):
    e = env[f]
    want = "A" if e < 0.10 else "B" if e < 0.32 else ("D" if (f // 3) % 3 == 0 else "C") if e < 0.7 else "C"
    if want != cur and hold >= 2: cur, hold = want, 0
    else: hold += 1
    seq.append(cur)
# ---- blinks
random.seed(3); blinkf = set(); t = 40
while t < N:
    blinkf.update(range(t, t + 4)); t += random.randint(70, 130)
# ---- words for subtitles
words = []
try:
    from faster_whisper import WhisperModel
    mdl = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = mdl.transcribe(x, language="id", word_timestamps=True, vad_filter=True)
    for sg in segs:
        for w in sg.words: words.append((w.start, w.end, w.word.strip()))
except Exception as ex:
    print("whisper failed", ex)
if SCRIPT and words:   # map script words onto whisper word timings proportionally
    n0 = len(words); words = [(words[min(n0 - 1, int(i * n0 / len(SCRIPT)))][0], words[min(n0 - 1, int((i + 1) * n0 / len(SCRIPT)) - 1)][1], w) for i, w in enumerate(SCRIPT)]
    words = [(a, max(b, a + 0.12), w) for a, b, w in words]
chunks = []; buf = []
for w in words:
    buf.append(w)
    if len(buf) >= 3 or w[2].endswith((".", ",", "?", "!")):
        chunks.append((buf[0][0], buf[-1][1], " ".join(b[2] for b in buf).upper())); buf = []
if buf: chunks.append((buf[0][0], buf[-1][1], " ".join(b[2] for b in buf).upper()))
print(chunks)
# ---- background
if BGP == "brand":
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    b = np.zeros((H, W, 3), np.float32) + np.array(CARBON, np.float32)
    g = np.exp(-(((xx - W / 2) / 560) ** 2 + ((yy - 1150) / 620) ** 2))
    b += g[..., None] * np.array([70, 30, 95], np.float32)
    BG = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(BG)
    for gx in range(0, W, 90): d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 10))
else:
    im = Image.open(BGP).convert("RGB"); sc = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(6))
    BG = Image.fromarray((np.asarray(im, np.float32) * 0.55).astype(np.uint8)).convert("RGBA")
top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(top)
for y in range(0, 700): td.line([(0, y), (W, y)], fill=(10, 8, 14, int(200 * (1 - y / 700))))
BG = Image.alpha_composite(BG, top)
# ---- character
CHH = 1120
SPR = {}
for k in "ABCD":
    for bl in ("", "_b"):
        im = Image.open(RIG + f"m{k}{bl}.png").convert("RGBA")
        SPR[k + bl] = im.resize((int(im.width * CHH / im.height), CHH), Image.LANCZOS)
CW = SPR["A"].width; BX, BY = W // 2, 1890   # bottom-center anchor
o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUD,
                      "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
sm = 0
for f in range(N):
    tt = f / FPS
    sm = sm * 0.8 + env[f] * 0.2
    spr = SPR[seq[f] + ("_b" if f in blinkf else "")]
    ang = 1.2 * math.sin(tt * 1.7) + 1.5 * sm * math.sin(tt * 6.0)
    sc = 1 + 0.008 * math.sin(tt * 2.2) + 0.012 * sm
    s2 = spr.resize((int(CW * sc), int(CHH * sc)), Image.BILINEAR)
    pad = Image.new("RGBA", (s2.width * 2, s2.height * 2), (0, 0, 0, 0)); pad.alpha_composite(s2, (s2.width // 2, 0))
    pad = pad.rotate(ang, resample=Image.BICUBIC, center=(pad.width // 2, s2.height))
    img = BG.copy()
    # pop-in at start
    pin = ease_out(min(1, f / 10)); dy = int((1 - pin) * 300)
    img.alpha_composite(pad, (BX - pad.width // 2, BY - s2.height + dy))
    put(img, [(KICK, PURP)], font("Mont800.ttf", 32), 86, 120, 99, track=4, style="fade")
    for a0, a1, txt in chunks:
        if a0 - 0.05 <= tt < a1 + 0.25:
            g = max(0, (tt - a0) * FPS)
            words_ = txt.split(); parts = [(w + " ", PURP if (len(w) > 5 and i == len(words_) - 1) else OFF) for i, w in enumerate(words_)]
            put(img, parts, BEB(150), 80, 250, g)
            break
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 790, 118, 99, style="fade", alpha=0.75)
    o.stdin.write(img.convert("RGB").tobytes())
o.stdin.close(); o.wait()
