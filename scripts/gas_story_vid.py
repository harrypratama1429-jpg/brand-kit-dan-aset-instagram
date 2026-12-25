import sys
s=open(sys.argv[0].replace('gas_story_vid.py','gas.py')).read()
OUT2=sys.argv[2]; sys.argv=[sys.argv[0],sys.argv[1],'x.mp4']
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

def frame_z(ph, name, y0, z):
    ph = Image.fromarray(ph) if isinstance(ph, np.ndarray) else ph
    if name in CROP: ph = ph.crop(CROP[name])
    bg = blurbg(place(ph, 1.0, 0.5, 0.5).convert("RGBA"))
    w = int(W * z); h = int(w * ph.height / ph.width)
    bg.alpha_composite(ph.resize((w, h), Image.LANCZOS).convert("RGBA"), ((W - w) // 2, y0 - (h - int(W * ph.height / ph.width)) // 3))
    fade = Image.new("L", (1, 200)); [fade.putpixel((0, k), int(255 * (1 - k / 199))) for k in range(200)]
    top = Image.new("RGBA", (W, 200), CARBON + (255,)); top.putalpha(fade.resize((W, 200))); bg.alpha_composite(top, (0, y0))
    return bg
NS = 75
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", OUT2], stdin=subprocess.PIPE)
for i, (f, l1, l2, sub) in enumerate(S, 1):
    ph = photo(f)
    for g in range(NS):
        img = frame_z(ph, f, 760, 1.0 + 0.05 * g / NS)
        put(img, [("FIT AT 40 · GAS TERUS", LIME)], font("Mont800.ttf", 30), 92, 290, g, track=4, style="fade")
        put(img, l1, BEB(180), 80, 335, g - 2)
        put(img, l2, BEB(180), 80, 510, g - 7)
        if sub: put(img, [(sub, OFF)], font("Mont800.ttf", 38), 90, 700, g - 16, style="rise")
        put(img, [(f"{i}/4", STEEL)], font("Mont600.ttf", 30), 960, 296, 99, style="fade")
        put(img, [("@izzi_zean", OFF)], font("Mont600.ttf", 30), 92, 1520, 99, style="fade", alpha=0.75)
        if i > 1 and g < 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(80 * (1 - g / 3)))))
        p.stdin.write(img.convert("RGB").tobytes())
p.stdin.close(); p.wait()
