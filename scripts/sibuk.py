"""Explainer ala buku-insight: MINI IZZI di spotlight, chip + headline + ikon, caption per frasa. Brand kit V1.2.
usage: python3 sibuk.py BASE OUT [f1,f2,...]"""
import sys, os, math, re, json, subprocess
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "push.py")).read()
exec(_src[:_src.index("# ---------- edit decision list")])
exec(_src[_src.index("def end_card(g):"):_src.index("def frames():")])
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
MX = BASE + "/mascX/"
PV = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
TIMING = os.environ.get("TIMING")  # optional json from a real VO
M8 = lambda s: font("Mont800.ttf", s)

# (chip, headline, icons, pose, narration)  *kata* = lime
SC = [
 ("DAD MODE", "BAYANGIN.", ["case", "house", "clock"], "e_sibuk",
  "Bayangin kamu bapak umur 40. Kerja dari pagi, pulang langsung urus rumah."),
 ("SIBUK", "WAKTU? NOL.", ["batt"], "e_pusing",
  "Jadwal *penuh.* Badan *capek.* Waktu buat diri sendiri? *Nol.*"),
 ("SIBUK", "BOLEH?", ["clock"], "e_tanya",
  "Tapi kalau kamu sibuk banget, apakah itu berarti kamu *boleh* berhenti jaga badan?"),
 ("FAKTA", "KELIRU.", ["no"], "e_kesal",
  "Di sinilah banyak bapak *keliru.* Sibuk dijadikan *alasan.* Nanti aja. Minggu depan."),
 ("PADAHAL", "GAMPANG LELAH.", [], "e_n1",
  "Padahal badan yang jarang gerak justru lebih gampang *lelah.*"),
 ("PADAHAL", "KELUARGA.", ["heart"], "e_love",
  "Dan keluarga butuh bapak yang *sehat,* lebih lama."),
 ("CERITA GW", "UMUR 23.", [], "e_santai",
  "Gw mulai latihan umur 23. Waktu itu gw *sakit,* dan gw pengen badan yang lebih baik."),
 ("CERITA GW", "GAK BERHENTI.", ["dumb"], "e_semangat",
  "Sekarang tujuannya beda. *Kesehatan.* Dan sampai hari ini, gw *gak pernah berhenti.*"),
 ("CERITA GW", "MOOD BOOSTER.", [], "e_telp",
  "Buat gw, olahraga itu *mood booster.* Gak harus lama. Gak harus berat. Yang penting *konsisten.*"),
 ("PENTING", "BUKAN BADAN BAGUS.", ["shield"], "e_jempol",
  "Karena olahraga di umur 40 bukan soal badan *bagus.* Tapi soal tetap *kuat* buat keluarga."),
 ("IKUTI", "KETEMU LAGI.", ["star"], "e_santai",
  "Follow *@izzi_zean* biar kita ketemu lagi. Dan *simpan* video ini buat pengingat."),
]

# ---------- timing: words -> (start,end) sec ----------
def words_of(t): return t.split()
def est_timing():
    out = []; t = 0.35
    for sc in SC:
        ws = []
        for w in words_of(sc[4]):
            c = len(re.sub(r"[^A-Za-z0-9@]", "", w))
            d = 0.13 + 0.058 * c
            ws.append([t, t + d]); t += d
            if w.endswith((".", "?")): t += 0.38
            elif w.endswith(","): t += 0.16
        out.append(ws); t += 0.35
    return out, t
if TIMING: WT = json.load(open(TIMING)); TOT = WT[-1][-1][1] + 0.6
else: WT, TOT = est_timing()
SC_START = [int(ws[0][0] * FPS) - (8 if i else 10) for i, ws in enumerate(WT)]; SC_START[0] = 0
END0 = int(TOT * FPS) + 6; N = END0 + 60

# chunks of <=3 words, break at punctuation
def chunks(i):
    ws = words_of(SC[i][4]); tm = WT[i]; out = []; cur = []
    for k, w in enumerate(ws):
        cur.append(k)
        if len(cur) == 3 or w.endswith((".", ",", "?")) or (k + 1 < len(ws) and len(" ".join(ws[j] for j in cur + [k + 1])) > 22):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return [(tm[c[0]][0], tm[c[-1]][1], [ws[j] for j in c]) for c in out]
CH = [chunks(i) for i in range(len(SC))]

# ---------- static layers ----------
def mk_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.zeros((H, W, 3), np.float32) + np.array(CARBON, np.float32)
    # spotlight cone from top centre
    halfw = 140 + (y / 1300) * 430
    cone = np.clip(1 - np.abs(x - W / 2) / halfw, 0, 1) ** 1.6 * np.clip(1 - y / 1450, 0, 1) ** 0.8
    glow = np.exp(-(((x - W / 2) / 430) ** 2 + ((y - 1010) / 330) ** 2))
    lit = 0.22 * cone + 0.30 * glow
    base += lit[..., None] * np.array([212, 255, 0], np.float32) * 0.55 + lit[..., None] * 60
    base[1300:] *= 0.62  # floor/caption zone darker
    vig = 1 - 0.35 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2) * 2.2
    base *= vig[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im); d.line([(0, 1300), (W, 1300)], fill=(60, 60, 60, 255), width=3)
    return im
BG = mk_bg()
POSE = {}
def pose(n, h):
    k = (n, h)
    if k not in POSE:
        im = Image.open(MX + n + ".png").convert("RGBA")
        POSE[k] = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return POSE[k]

# ---------- icons (lime line style) ----------
def icon(kind, s, col=LIME):
    L = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(L); w = max(6, s // 14); c = col + (255,)
    q = lambda *a: [v * s / 100 for v in a]
    if kind == "case":
        d.rounded_rectangle(q(12, 32, 88, 82), radius=s // 12, outline=c, width=w)
        d.rounded_rectangle(q(36, 18, 64, 32), radius=s // 20, outline=c, width=w); d.line(q(12, 52, 88, 52), fill=c, width=w)
    elif kind == "house":
        d.line(q(10, 50, 50, 14, 90, 50), fill=c, width=w, joint="curve"); d.rectangle(q(22, 46, 78, 86), outline=c, width=w)
        d.rectangle(q(42, 62, 58, 86), outline=c, width=w)
    elif kind == "clock":
        d.ellipse(q(12, 12, 88, 88), outline=c, width=w); d.line(q(50, 50, 50, 28), fill=c, width=w); d.line(q(50, 50, 66, 60), fill=c, width=w)
    elif kind == "batt":
        d.rounded_rectangle(q(8, 30, 84, 70), radius=s // 14, outline=OFF + (255,), width=w)
        d.rectangle(q(84, 42, 92, 58), fill=OFF + (255,)); d.rectangle(q(16, 38, 30, 62), fill=(255, 80, 60, 255))
    elif kind == "heart":
        d.ellipse(q(12, 18, 52, 58), fill=c); d.ellipse(q(48, 18, 88, 58), fill=c); d.polygon(q(14, 46, 86, 46, 50, 88), fill=c)
    elif kind == "no":
        d.ellipse(q(10, 10, 90, 90), outline=(255, 80, 60, 255), width=w); d.line(q(24, 76, 76, 24), fill=(255, 80, 60, 255), width=w)
    elif kind == "dumb":
        d.rectangle(q(10, 30, 24, 70), fill=c); d.rectangle(q(76, 30, 90, 70), fill=c)
        d.rectangle(q(24, 38, 32, 62), fill=c); d.rectangle(q(68, 38, 76, 62), fill=c); d.rectangle(q(32, 46, 68, 54), fill=c)
    elif kind == "bolt":
        d.polygon(q(58, 6, 22, 56, 46, 56, 38, 94, 78, 40, 54, 40), fill=c)
    elif kind == "shield":
        d.polygon(q(50, 8, 86, 22, 82, 58, 50, 92, 18, 58, 14, 22), outline=c, width=w)
        d.line(q(34, 50, 46, 62, 68, 38), fill=c, width=w, joint="curve")
    elif kind == "star":
        pts = []
        for k in range(10):
            r = 44 if k % 2 == 0 else 18; a = -math.pi / 2 + k * math.pi / 5
            pts += [50 + r * math.cos(a), 50 + r * math.sin(a)]
        d.polygon(q(*pts), fill=c)
    return L

def paste_scaled(img, L, cx, cy, sc, alpha=1.0):
    if sc <= 0.02: return
    L2 = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))), Image.LANCZOS)
    if alpha < 1: L2.putalpha(L2.split()[3].point(lambda v: int(v * alpha)))
    img.alpha_composite(L2, (int(cx - L2.width / 2), int(cy - L2.height / 2)))

def text_img(parts, fnt, track=0):
    tw = sum(fnt.getlength(t) for t, _ in parts) + track * sum(len(t) for t, _ in parts)
    asc, desc = fnt.getmetrics()
    L = Image.new("RGBA", (int(tw) + 20, asc + desc + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = 10
    for t, col in parts:
        for ch in t:
            d.text((x, 4), ch, font=fnt, fill=col + (255,)); x += fnt.getlength(ch) + track
    return L

def chip(img, txt, g, y=250):
    if g < 0: return
    f = M8(30); tw = f.getlength(txt) + 3 * len(txt); w = int(tw + 56); h = 58
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=29, fill=LIME + (255,))
    x = 28
    for ch in txt: d.text((x, 12), ch, font=f, fill=CARBON + (255,)); x += f.getlength(ch) + 3
    paste_scaled(img, L, W / 2, y + h / 2, back_out(g / 8))

def headline(img, txt, g, y=420):
    if g < 0: return
    fs = 190 if len(txt) <= 9 else (150 if len(txt) <= 13 else 124)
    if txt == "?": fs = 300
    L = text_img([(txt, LIME)], BEB(fs), track=2)
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); sh.putalpha(L.split()[3].point(lambda v: v * 0.55))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    sc = back_out(g / 9); rot = 0
    paste_scaled(img, sh, W / 2 + 6, y + 12, sc); paste_scaled(img, L, W / 2, y, sc)

def caption(img, i, t):
    C = CH[i]
    for k, (a, b, ws) in enumerate(C):
        a0 = a - 0.4 if k == 0 else a - 0.05
        nxt = C[k + 1][0] - 0.05 if k + 1 < len(C) else 1e9
        if a0 <= t < nxt or (k == 0 and t < a0):
            g = max(0.0, (t - a0) * FPS)
            parts = []
            for k, w in enumerate(ws):
                hl = "*" in w; w2 = w.replace("*", "").upper()
                parts.append((w2 + (" " if k < len(ws) - 1 else ""), LIME if hl else OFF))
            fnt = M8(64)
            L = text_img(parts, fnt, track=1)
            if L.width > W - 120:
                L = L.resize((W - 120, int(L.height * (W - 120) / L.width)), Image.LANCZOS)
            sc = 0.9 + 0.1 * ease_out(g / 4)
            paste_scaled(img, L, W / 2, 1420, sc, min(1, g / 3 + 0.2))
            break

def mascot(img, n, g, t):
    h = 730
    P = pose(n, h)
    s = back_out(g / 10) if g < 14 else 1.0
    bob = 6 * math.sin(t * 2.2)
    P2 = P if s == 1 else P.resize((max(1, int(P.width * s)), max(1, int(P.height * s))), Image.LANCZOS)
    img.alpha_composite(P2, (int(W / 2 - P2.width / 2), int(1300 - P2.height + bob + (1 - s) * 40)))

ICON_POS = {1: [(900, 760)], 3: [(170, 740), (910, 740), (170, 980)]}
def icons(img, kinds, g):
    if not kinds: return
    pos = ICON_POS[len(kinds)]
    for k, (kd, (cx, cy)) in enumerate(zip(kinds, pos)):
        gg = g - 6 - 5 * k
        if gg < 0: continue
        sz = 150 if len(kinds) == 3 else 170
        paste_scaled(img, icon(kd, sz), cx, cy + 4 * math.sin((gg + 7 * k) / 9), back_out(gg / 8))

def frame(f):
    if f >= END0: return end_card(f - END0)
    i = max(k for k in range(len(SC)) if SC_START[k] <= f)
    g = f - SC_START[i]; t = f / FPS
    chipt, head, ic, pz, _ = SC[i]
    img = BG.copy()
    # big headline sits behind mascot head area
    headline(img, head, g - 2)
    chip(img, chipt, g)
    icons(img, ic if head != "?" else [], g)
    mascot(img, pz, g, t)
    caption(img, i, t)
    put(img, [("@izzi_zean", STEEL)], font("Mont600.ttf", 28), 0, 0, 99, alpha=0) if False else None
    wm = text_img([("@izzi_zean", STEEL)], font("Mont600.ttf", 28))
    paste_scaled(img, wm, W / 2, 1560, 1.0, 0.75)
    if g < 3 and i > 0: img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (int(140 * (1 - g / 3)),)))
    return img

if PV:
    for f in PV: frame(f).convert("RGB").save(f"{BASE}/pv_{f:04d}.jpg", quality=88)
    print("END0", END0, "N", N, "starts", SC_START)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in range(N): p.stdin.write(frame(f).convert("RGB").tobytes())
p.stdin.close(); p.wait()
json.dump({"WT": WT, "END0": END0, "N": N}, open(OUT + ".json", "w"))
print("done", N / FPS)
