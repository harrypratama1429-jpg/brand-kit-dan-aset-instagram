"""LIFE IN FRAMES: Ibu — storytelling from AI clips (~41s), brand kit V1.1."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
exec(_src[_src.index("def finish(img, f):"):_src.index("if PREVIEW:")])
D = BASE + "/ibu/"

def clip_frames(name, n):
    """slow the 4s clip to n frames with motion interpolation."""
    nf = int(n * 0.62); k = nf / (4.03 * 30)
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", D + name, "-vf",
                                   f"minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts={k:.4f}*PTS,fps=30",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
    fwd = [Image.fromarray(fr[min(i, len(fr) - 1)]) for i in range(nf)]
    out = (fwd + fwd[::-1][1:] + fwd)[:n] if n > nf else fwd[:n]   # ping-pong to fill longer scenes
    if name == "s4.mp4":   # remove letterbox, keep 16:9 by centre-cropping width
        out = [im.crop((100, 64, 1180, 671)) for im in out]
    return out

def rounded(im, r=30):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=r, fill=255)
    im = im.convert("RGBA"); im.putalpha(m); return im

def bg_from(im):
    s = max(W / im.width, H / im.height)
    b = im.resize((int(im.width * s) + 2, int(im.height * s) + 2), Image.BILINEAR)
    b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(30))
    return Image.blend(b.convert("RGB"), Image.new("RGB", (W, H), CARBON), 0.6).convert("RGBA")

FT = font("Mont600.ttf", 44)
def wrap(parts, maxw=930):
    """parts: [(text,color)] -> list of lines, each a list of (text,color)."""
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines, cur, w = [], [], 0
    for text, col in parts:
        for word in text.split(" "):
            if not word: continue
            ww = d.textlength(word + " ", font=FT)
            if w + ww > maxw and cur: lines.append(cur); cur, w = [], 0
            if cur and cur[-1][1] == col: cur[-1] = (cur[-1][0] + " " + word, col)
            else: cur.append(((" " if cur else "") + word, col))
            w += ww
    if cur: lines.append(cur)
    return lines

def text_block(img, parts, g, y0, n):
    ls = wrap(parts)
    per = max(10, int(n * 0.8 / max(1, len(ls))))
    for j, l in enumerate(ls):
        put(img, l, FT, 72, y0 + j * 60, g - 8 - j * per, style="rise")

TEXTS = [
    [("Menjadi seorang ibu tidak pernah semudah yang kita bayangkan.", OFF), ("Sebuah pekerjaan tanpa jam kerja, tanpa hari libur,", LIME), ("dan tanpa mengenal kata pensiun.", OFF)],
    [("Sebelum kita mengenal sekolah,", OFF), ("ibu adalah guru pertama kita.", LIME), ("Dari beliaulah kita belajar berbicara, berjalan, mencintai, dan mengenal dunia.", OFF)],
    [("Tangannya mungkin lelah.", OFF), ("Tubuhnya mungkin ingin beristirahat.", LIME), ("Namun, sering kali ia menyimpan semua rasa lelahnya demi memastikan anak-anaknya baik-baik saja.", OFF)],
    [("Saat kita sakit, dialah yang paling khawatir. Saat kita menangis, dialah yang berusaha menguatkan. Bahkan ketika", OFF), ("dirinya sendiri sedang tidak baik-baik saja.", LIME)],
    [("Waktu berlalu, kita tumbuh semakin besar.", OFF), ("Mulai memiliki kesibukan, pekerjaan, impian, dan kehidupan kita sendiri.", LIME)],
]
CLIPS = [("s1.mp4", 391), ("s2.mp4", 392), ("s3.mp4", 408), ("s4.mp4", 386)]
S5N = 261
S5 = Image.open(D + "s5.png").convert("RGB")
PANELS5 = [S5.crop((0, 130, 404, 900)), S5.crop((412, 130, 790, 900)), S5.crop((797, 130, 1199, 900))]
CTAN = 252
END0 = sum(n for _, n in CLIPS) + S5N + CTAN; N = END0 + 90

def frames():
    f = 0
    for k, (name, n) in enumerate(CLIPS):
        fr = clip_frames(name, n)
        bg = bg_from(fr[n // 2])
        for i in range(n):
            img = bg.copy()
            z = 1.0 + 0.05 * i / n
            src = fr[i]; cw, ch = src.width / z, src.height / z
            c = src.resize((1040, 585), Image.LANCZOS, box=((src.width - cw) / 2, (src.height - ch) / 2, (src.width + cw) / 2, (src.height + ch) / 2))
            c = rounded(c)
            a = ease_out(i / 12) if k == 0 else 1
            if a < 1: c.putalpha(c.split()[3].point(lambda v: int(v * a)))
            img.alpha_composite(c, (20, 760))
            if k == 0: put(img, [("FIT AT 40 · LIFE IN FRAMES", LIME)], font("Mont800.ttf", 32), 74, 250, i - 2, track=4, style="rise")
            text_block(img, TEXTS[k], i, 320 if k else 320, n)
            if i < 8 and k > 0: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * (1 - i / 8)),)))
            WM(img); yield f, img; f += 1
    # scene 5: three panels with wipes
    bgs = [bg_from(p) for p in PANELS5]
    cards = []
    for p in PANELS5:
        h = 1020; w = int(h * p.width / p.height); cards.append((p, w, h))
    seg = S5N // 3
    for i in range(S5N):
        j = min(2, i // seg); gi = i - j * seg
        img = bgs[j].copy()
        p, w, h = cards[j]; z = 1.0 + 0.06 * gi / seg
        cw, ch = p.width / z, p.height / z
        c = rounded(p.resize((w, h), Image.LANCZOS, box=((p.width - cw) / 2, (p.height - ch) / 2, (p.width + cw) / 2, (p.height + ch) / 2)))
        if j > 0 and gi < 14:   # wipe left->right reveals new panel over previous
            pp, pw, ph = cards[j - 1]
            prev = rounded(pp.resize((pw, ph), Image.LANCZOS))
            img.alpha_composite(prev, ((W - pw) // 2, 560))
            r = ease_out(gi / 14); m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rectangle([0, 0, int(c.width * r), c.height], fill=255)
            m = Image.composite(c.split()[3], Image.new("L", c.size, 0), m); c.putalpha(m)
        img.alpha_composite(c, ((W - w) // 2, 560))
        text_block(img, TEXTS[4], i, 300, S5N)
        if i < 8: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * (1 - i / 8)),)))
        WM(img); yield f, img; f += 1
    ctabg = bg_from(clip_frames("s1.mp4", 40)[15])
    for g in range(CTAN):
        img = ctabg.copy()
        put(img, [("KAPAN TERAKHIR", OFF)], BEB(150), 64, 560, g - 4)
        put(img, [("KAMU BILANG", OFF)], BEB(150), 64, 700, g - 20)
        put(img, [("“Aku sayang Ibu”", LIME)], font("Playfair.ttf", 96), 66, 860, g - 92, style="fade")
        put(img, [("Telepon ibu hari ini.", OFF)], font("Mont600.ttf", 46), 72, 1040, g - 182, style="rise")
        put(img, [("Lalu cerita di komentar.", OFF)], font("Mont600.ttf", 46), 72, 1100, g - 197, style="rise")
        if g < 8: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(255 * (1 - g / 8)),)))
        WM(img); yield f, img; f += 1
    for g in range(N - END0): yield f, end_card(g); f += 1

if PREVIEW:
    want = set(int(x) for x in sys.argv[3].split(","))
    for f, img in frames():
        if f in want: finish(img, f).save(f"{D}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f, img in frames(): p.stdin.write(finish(img, f).tobytes())
    p.stdin.close(); p.wait()
