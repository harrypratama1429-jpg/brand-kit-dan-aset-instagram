import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "leg40.py")).read()
exec(_s[:_s.index("def frames():")])
CW, CH = 1080, 1350
OUT_DIR = "/home/user/izzi_zean/FINAL/"

def bg(im, cx=0.5, cy=0.5, dark=0.55, bot=False):
    if not isinstance(im, Image.Image): im = Image.fromarray(np.asarray(im))
    sw, sh = im.size; s = max(CW / sw, CH / sh)
    im = im.resize((int(sw * s + 1), int(sh * s + 1)), Image.LANCZOS)
    x0 = int((im.width - CW) * cx); y0 = int((im.height - CH) * cy)
    im = im.crop((x0, y0, x0 + CW, y0 + CH)).convert("RGBA")
    y = np.arange(CH, dtype=np.float32)[:, None]
    a = np.clip(dark + (1 - dark) * np.clip(1 - y / 760, 0, 1) ** 1.2, 0, 0.92)
    if bot: a = np.maximum(np.clip(0.35 * np.clip(1 - y / 260, 0, 1), 0, 1), np.clip((y - 560) / 520, 0, 0.94))
    arr = np.zeros((CH, CW, 4), np.uint8); arr[..., :3] = CARBON; arr[..., 3] = (np.repeat(a, CW, 1) * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(arr, "RGBA")); return im
def plain(): return Image.new("RGBA", (CW, CH), CARBON + (255,))
def chrome(img, n):
    KICK(img, "PROJECT KAKI 40", 99, 90)
    put(img, [(f"{n}/7", STEEL)], font("Mont600.ttf", 30), 960, 90, 99)
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 28), 86, 1280, 99, alpha=0.7)
    if n < 7: put(img, [("SWIPE >>", LIME)], font("Mont800.ttf", 28), 850, 1280, 99)
B = lambda img, parts, y, s=130: put(img, parts, BEB(s), 86, y, 99)
M = lambda img, parts, y, s=40, fn="Mont600.ttf", x=90: put(img, parts, font(fn, s), x, y, 99)
def bar(img, y, h=6, w=120):
    ImageDraw.Draw(img).rectangle([90, y, 90 + w, y + h], fill=LIME)

slides = []
# 1 hook
im = bg(photo("cine/c2_hands_hips.png"), 0.5, 0.12, 0, bot=True)
B(im, [("TES 10 DETIK", OFF)], 760, 140); B(im, [("YANG BERKAITAN", OFF)], 900, 110); B(im, [("SAMA ", OFF), ("UMUR PANJANG.", LIME)], 1010, 110)
M(im, [("Gw umur 40. Lu berani coba?", OFF)], 1150, 40, "Mont800.ttf")
slides.append(im)
# 2 caranya
im = plain()
B(im, [("CARANYA", LIME)], 160, 150)
steps = [("01", "Berdiri. Turun duduk bersila di lantai,", "tanpa pegangan apa pun."),
         ("02", "Dari duduk, berdiri lagi tanpa tangan,", "lutut, atau pegangan."),
         ("03", "Hitung skor: turun 5 + naik 5 = 10.", "Tiap pakai tangan / lutut: minus 1.")]
y = 360
for num, a, b in steps:
    B(im, [(num, LIME)], y - 10, 110); M(im, [(a, OFF)], y + 5, 34, "Mont800.ttf", 210); M(im, [(b, STEEL)], y + 55, 32, "Mont600.ttf", 210)
    for k in range(2): pass
    y += 210
im2 = im; 
for k, (num, a, b) in enumerate(steps): pass
slides.append(im)
# 3 riset
im = plain()
M(im, [("RISETNYA", LIME)], 160, 40, "Mont800.ttf")
rows = [("2.002", "orang umur 51-80 tahun, diikuti ±6 tahun."),
        ("±5X", "risiko meninggal lebih tinggi: skor 0-3 vs skor 8-10."),
        ("+21%", "peluang bertahan hidup tiap naik 1 poin skor.")]
y = 270
for big_, txt in rows:
    B(im, [(big_, LIME)], y, 170); M(im, [(txt, OFF)], y + 180, 36, "Mont800.ttf"); y += 290
M(im, [("Studi kaitan, bukan sebab-akibat.", STEEL)], 1140, 28)
M(im, [("de Brito dkk., Eur J Prev Cardiol 2014;21(7):892-8", STEEL)], 1180, 26)
slides.append(im)
# 4 artinya
im = bg(photo("cine/c1_squat_hero_v2.jpg"), 0.5, 0.4, 0.45)
B(im, [("BUKAN SOAL", OFF)], 160, 140); B(im, [("OTOT GEDE.", LIME)], 300, 140)
M(im, [("Tes ini ngukur kekuatan kaki,", OFF)], 470, 40, "Mont800.ttf")
M(im, [("kelenturan, dan keseimbangan.", OFF)], 525, 40, "Mont800.ttf")
M(im, [("Hal yang lu butuhin buat", OFF)], 610, 40, "Mont800.ttf")
M(im, [("bangun sendiri pas tua.", LIME)], 665, 40, "Mont800.ttf")
slides.append(im)
# 5 cerita gw
im = bg(photo("cine/c3_sneakers.png"), 0.5, 0.6, 0.4)
B(im, [("CERITA GW", LIME)], 160, 90)
B(im, [("KAKI GW KECIL.", OFF)], 270, 130)
M(im, [("Jarang dilatih. Pernah cedera ACL.", OFF)], 420, 40, "Mont800.ttf")
M(im, [("Harusnya makin takut latihan kaki.", OFF)], 475, 40, "Mont800.ttf")
B(im, [("JUSTRU KARENA ITU,", OFF)], 580, 110); B(im, [("GW MULAI SEKARANG.", LIME)], 690, 110)
slides.append(im)
# 6 mulai aman
im = bg(Image.fromarray(np.asarray(read_seg("leg/l4.mp4", 28.0, 1)[0])), 0.45, 0.6, 0.5)
B(im, [("MAU MULAI?", OFF)], 160, 140)
tips = ["Pemanasan dulu, 5-10 menit.", "Beban ringan, fokus ke form.", "Gerak pelan, kontrol.", "Lutut nyeri? Stop."]
y = 340
for i, t in enumerate(tips):
    B(im, [(f"0{i+1}", LIME)], y - 12, 80); M(im, [(t, OFF)], y + 8, 38, "Mont800.ttf", 190); y += 110
M(im, [("Pernah cedera? Konsultasi fisio / dokter dulu.", STEEL)], y + 20, 32)
slides.append(im)
# 7 cta
im = bg(photo("cine/c2_hands_hips.png"), 0.5, 0.12, 0, bot=True)
B(im, [("COBA SEKARANG.", OFF)], 790, 130); B(im, [("SKOR LU ", OFF), ("BERAPA?", LIME)], 920, 130)
M(im, [("Tulis skornya di komen.", OFF)], 1080, 38, "Mont800.ttf")
M(im, [("Save, cek lagi 3 bulan lagi.", LIME)], 1135, 38, "Mont800.ttf")
emo(im, "tanya", 260, 930, 720, 99)
slides.append(im)

for i, im in enumerate(slides, 1):
    chrome(im, i); im.convert("RGB").save(f"{OUT_DIR}Carousel_ProjectKaki40_TesDudukBerdiri_{i}.jpg", quality=93)
