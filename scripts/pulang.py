"""MY SOUND lyric reel: Pulang Padamu (from 1:29). usage: pulang.py BASE OUT [preview]"""
import sys, os, subprocess, json, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = BASE + "/pulang/"; OUT = sys.argv[2]
PV = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
SS = 89.0; DUR = 58.5; N = int(DUR * FPS)
WJ = json.load(open(D + "words.json"))
# lines: (word index range, accent words)
LINES = [("BERKALI-KALI KITA HAMPIR MENYERAH", {"MENYERAH"}), ("BERKALI-KALI EGO MELUKAI", {"MELUKAI"}),
         ("TAPI WAKTU SELALU MEMBUKTIKAN", {"MEMBUKTIKAN"}), ("KITA TAK PERNAH BENAR-BENAR PERGI", {"PERGI"}),
         ("SEJAUH APA PUN DUNIA MEMISAHKAN", {"MEMISAHKAN"}), ("SEBANYAK APA PUN BADAI MENGHADANG", {"BADAI", "MENGHADANG"}),
         ("AKU BERSYUKUR KITA BERTAHAN", {"BERTAHAN"}), ("MASIH JADI KITA SAMPAI SEKARANG", {"SAMPAI", "SEKARANG"})]
# merge whisper hyphen parts into words, then assign to lines sequentially
ws = []
for a, b, w in WJ:
    if w.startswith("-") and ws: ws[-1] = (ws[-1][0], b, ws[-1][2] + w)
    else: ws.append((a, b, w))
ws = [w for w in ws if w[0] < 56]
TL = []; k = 0
for text, acc in LINES:
    words = text.split(); times = []
    for wd in words: times.append(ws[k][0]); k += 1
    TL.append((times[0], ws[k - 1][1], words, times, acc))
print([(round(t[0], 2), round(t[1], 2)) for t in TL])
# audio analysis
raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", str(SS), "-t", str(DUR + 1), "-i", D + "song.mp3", "-ac", "1", "-ar", "22050", "-f", "f32le", "-"])
AU = np.frombuffer(raw, np.float32); SRA = 22050; HOP = SRA // FPS; NB = 24
def bands(f):
    s = AU[f * HOP: f * HOP + 2048]
    if len(s) < 2048: s = np.pad(s, (0, 2048 - len(s)))
    Fq = np.abs(np.fft.rfft(s * np.hanning(2048))); fr = np.fft.rfftfreq(2048, 1 / SRA); e = np.geomspace(40, 9000, NB + 1)
    return np.array([Fq[(fr >= e[i]) & (fr < e[i + 1])].mean() for i in range(NB)])
BANDS = np.log1p(np.array([bands(f) for f in range(N)])); BANDS /= np.percentile(BANDS, 98, axis=0) + 1e-6; BANDS = np.clip(BANDS, 0, 1.2)
SMB = BANDS.copy()
for f in range(1, N): SMB[f] = np.maximum(BANDS[f], SMB[f - 1] * 0.82)
RMS = np.array([np.sqrt(np.mean(AU[f * HOP:(f + 1) * HOP] ** 2) + 1e-9) for f in range(N)]); RMS /= np.percentile(RMS, 98)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BASEBG = np.zeros((H, W, 3), np.float32) + np.array(CARBON, np.float32)
GLOW = np.exp(-(((xx - W * 0.5) / (W * 0.75)) ** 2 + ((yy - H * 0.42) / (H * 0.33)) ** 2))[..., None]
GRAPH = np.array([44, 44, 44], np.float32)
def chip(img, a):
    f1 = font("Mont800.ttf", 30); f2 = font("Mont600.ttf", 30); t1 = "MY SOUND"; t2 = "  Pulang Padamu · @izzi_zean"
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(t1, font=f1) + 4 * len(t1) + d.textlength(t2, font=f2) + 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([60, 1330, 60 + w, 1390], radius=30, fill=(18, 18, 18, int(200 * a)))
    x = 90
    for ch in t1: dd.text((x, 1342), ch, font=f1, fill=LIME + (int(255 * a),)); x += d.textlength(ch, font=f1) + 4
    dd.text((x, 1342), t2, font=f2, fill=OFF + (int(255 * a),)); img.alpha_composite(lay)
BF = BEB(120); SMALL = font("Mont600.ttf", 30)
def wrap(words, maxw=930):
    rows = [[]]
    for i, w in enumerate(words):
        test = " ".join(x for _, x in rows[-1] + [(i, w)])
        if rows[-1] and BF.getlength(test) > maxw: rows.append([])
        rows[-1].append((i, w))
    return rows
if not PV:
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in (PV or range(N)):
    t = f / FPS; lv = RMS[f]
    b = BASEBG + GLOW * (GRAPH - np.array(CARBON)) * (1.0 + 0.35 * lv)
    img = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img)
    put(img, [("FIT AT 40 · MY SOUND", LIME)], font("Mont800.ttf", 34), 74, 300, 99, track=4, style="fade")
    put(img, [("PULANG PADAMU", (150, 150, 150))], font("Mont800.ttf", 26), 74, 345, 99, track=3, style="fade")
    # current line
    cur = None
    for i, L in enumerate(TL):
        nxt = TL[i + 1][0] if i + 1 < len(TL) else DUR
        hold = min(nxt, L[1] + 2.5) if i != 3 else L[1] + 2.0
        if i == 7: hold = 55.5
        if L[0] - 0.15 <= t < (nxt if i not in (3, 7) else hold): cur = i
    if cur is not None:
        st, en, words, times, acc = TL[cur]
        if cur > 0 and cur != 4:
            put(img, [(" ".join(TL[cur - 1][2]), (95, 95, 95))], SMALL, 74, 470, 99, style="fade")
        rows = wrap(words); y = 540
        for r in rows:
            x = 74
            for i, w in r:
                g = int((t - times[i] + 0.12) * FPS)
                if g >= 0:
                    col = LIME if w in acc else OFF
                    put(img, [(w, col)], BF, x, y, g)
                x += BF.getlength(w + " ")
            y += 125
        prog = min(1, max(0, (t - st) / max(0.1, en - st)))
        d.rectangle([74, y + 18, 74 + int(80 + 300 * prog), y + 26], fill=LIME + (255,))
    elif t < 28.6 and t > 20:
        g = int((t - 25.0) * FPS)
        if g >= 0:
            for k in range(3):
                ph = 0.5 + 0.5 * np.sin(t * 5 - k * 0.9); r_ = 10 + 6 * ph
                a_ = int(255 * min(1, g / 10) * (0.45 + 0.55 * ph)); cx = 94 + k * 48
                d.ellipse([cx - r_, 600 - r_, cx + r_, 600 + r_], fill=LIME + (a_,))
    # visualizer
    bw = 26; gap = 12; x0 = 74; base = 1250
    for i in range(NB):
        h = int(14 + 150 * SMB[f, i]); col = LIME if i < 6 else OFF
        d.rounded_rectangle([x0 + i * (bw + gap), base - h, x0 + i * (bw + gap) + bw, base], 5, fill=col + (255,))
    chip(img, 1.0)
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 28), 74, 1430, 99, style="fade", alpha=0.6)
    if t > 55.5:   # end card overlay
        g = int((t - 55.5) * FPS)
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (18, 18, 18, int(250 * min(1, g / 10)))))
        put(img, [("PULANG", OFF)], BEB(190), 74, 560, g); put(img, [("PADAMU.", LIME)], BEB(190), 74, 740, g - 4)
        put(img, [("MY SOUND · ", LIME), ("Follow @izzi_zean", OFF)], font("Mont800.ttf", 36), 74, 960, g - 10, style="fade")
    if f >= N - 12: img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (f - (N - 12)) / 12))))
    if PV: img.convert("RGB").resize((360, 640)).save(D + f"pv_{f}.jpg")
    else: o.stdin.write(img.convert("RGB").tobytes())
if not PV: o.stdin.close(); o.wait()
