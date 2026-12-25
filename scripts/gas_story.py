import sys
s=open(sys.argv[0].replace('gas_story.py','gas.py')).read()
sys.argv=[sys.argv[0],sys.argv[1],'x.mp4']
exec(s[:s.index('if PREVIEW:')])
def frame_at(ph, name, y0):
    ph = Image.fromarray(ph) if isinstance(ph, np.ndarray) else ph
    if name in CROP: ph = ph.crop(CROP[name])
    bg = blurbg(place(ph, 1.0, 0.5, 0.5).convert("RGBA"))
    h = int(W * ph.height / ph.width); bg.alpha_composite(ph.resize((W, h), Image.LANCZOS).convert("RGBA"), (0, y0))
    fade = Image.new("L", (1, 200)); [fade.putpixel((0, k), int(255 * (1 - k / 199))) for k in range(200)]
    top = Image.new("RGBA", (W, 200), CARBON + (255,)); top.putalpha(fade.resize((W, 200))); bg.alpha_composite(top, (0, y0))
    return bg
S = [("up/f4.jpg", [("KERJA", OFF)], [("BERES.", LIME)], None),
     ("up/f2.jpg", [("LANGSUNG", OFF)], [("GAS.", LIME)], None),
     ("up/f1.jpg", [("NIAT", OFF)], [("UDAH BULAT.", LIME)], None),
     ("up/f3.jpg", [("LATIHAN", OFF)], [("TETEP ", OFF), ("HARUS.", LIME)], "Hari ini lu udah latihan?")]
for i, (f, l1, l2, sub) in enumerate(S, 1):
    img = frame_at(photo(f), f, 760)
    put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 30), 92, 290, 99, track=4, style="fade")
    put(img, l1, BEB(180), 80, 335, 99, style="fade")
    put(img, l2, BEB(180), 80, 510, 99, style="fade")
    if sub: put(img, [(sub, OFF)], font("Mont800.ttf", 38), 90, 700, 99, style="fade")
    put(img, [(f"{i}/4", STEEL)], font("Mont600.ttf", 30), 960, 296, 99, style="fade")
    put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 92, 1520, 99, style="fade", alpha=0.75)
    img.convert("RGB").save(f"{BASE}/up/story{i}.jpg", quality=94)
