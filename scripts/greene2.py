"""Bedah Buku: Hukum 36 — explainer A vs B (ref: science-explainer reels). Brand kit V1.1."""
import sys, os, math
_here = os.path.dirname(os.path.abspath(__file__))
_g2 = open(os.path.join(_here, "greene.py")).read()
exec(_g2[:_g2.index("S1, S2, S3")])

S1, S2, S3, S4, S5, S6, S7, S8, END0, N = 0, 75, 165, 255, 585, 735, 855, 960, 1035, 1095
CUTS = (S2, S3, S4, S5, S6, S7, S8)
M38 = font("Mont600.ttf", 38); M34 = font("Mont600.ttf", 34); M800 = lambda s: font("Mont800.ttf", s)

def tw(txt, f): return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(txt, font=f)
def putc(img, parts, f, cx, y, t, **k):
    w = sum(tw(a, f) for a, _ in parts); put(img, parts, f, cx - w / 2 - 4, y, t, **k)

# ---- clean motion-graphic background (carbon + faint grid + vignette) ----
def mk_bg():
    a = np.zeros((H, W, 3), np.float32); a[:] = CARBON
    yy, xx = np.mgrid[0:H, 0:W]
    grid = ((xx % 60 == 0) | (yy % 60 == 0)).astype(np.float32)[..., None]
    a += grid * 7
    d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)[..., None]
    a += 22 * np.clip(1 - d * 2.2, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
BG = mk_bg()

# ---- split-screen panels ----
PX = [(60, 528), (552, 1020)]; PY0, PY1 = 460, 1290
def panels(g):
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = ease_out(g / 12)
    t = min(max((g - 40) / 200, 0), 1)                  # story progress 0..1
    for i, (x0, x1) in enumerate(PX):
        off = (1 - k) * (-300 if i == 0 else 300)
        a0, a1 = (x0 + off) * 2, (x1 + off) * 2
        d.rounded_rectangle([a0, PY0 * 2, a1, PY1 * 2], radius=56, fill=(30, 30, 30, int(255 * k)),
                            outline=(LIME if i else (70, 70, 70)) + (int(255 * k),), width=4)
        cx, cy = (a0 + a1) / 2, 830 * 2
        if g >= 20:
            if i == 0:                                  # ditanggepin: grows + ripples
                r = (46 + 128 * ease_out(t ** 0.9)) * 2
                for j in range(3):
                    ph = ((g * 0.02) + j / 3) % 1
                    rr = r + ph * 60 * 2
                    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=OFF + (int(110 * (1 - ph) * min(t * 4, 1)),), width=4)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 232, 232, 255))
            else:                                       # dicuekin: shrinks + fades
                r = (46 * (1 - 0.85 * ease_out(t))) * 2
                al = int(255 * (1 - 0.75 * t))
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LIME + (al,))
            # attention meter
            mx0, mx1, my = a0 + 70, a1 - 70, 1145 * 2
            d.rounded_rectangle([mx0, my, mx1, my + 22], radius=11, fill=(60, 60, 60, 255))
            v = (0.08 + 0.92 * ease_out(t)) if i == 0 else 0.08 * (1 - t)
            if v > 0.005: d.rounded_rectangle([mx0, my, mx0 + (mx1 - mx0) * v, my + 22], radius=11, fill=(OFF if i == 0 else LIME) + (255,))
    return lay.resize((W, H), Image.LANCZOS), t

def scene(f):
    if f < S2:                                          # hook: page flip
        g = f - S1
        img = place(sf(g), 1.0 + snapz(g, 0.25, 8), 0.5, 0.5).convert("RGBA"); img.alpha_composite(OV)
        KICK(img, "BEDAH BUKU · 48 LAWS OF POWER", g - 2)
        put(img, [("MAKIN LU BALES,", OFF)], BEB(165), 86, 195, g - 3)
        put(img, [("MAKIN LU KALAH.", LIME)], BEB(165), 86, 355, g - B)
        return img
    if f < S3:                                          # cover
        g = f - S2
        img = cover_full(1.0 + 0.08 * g / (S3 - S2) + snapz(g, 0.12, 6), 0.6); img.alpha_composite(OV2)
        KICK(img, "ROBERT GREENE", g)
        put(img, [("48 HUKUM.", OFF)], BEB(150), 86, 195, g - 3)
        put(img, [("GW BEDAH ", OFF), ("SATU.", LIME)], BEB(150), 86, 340, g - B)
        return img
    if f < S4:                                          # Hukum 36 page
        g = f - S3
        img = FREEZE_BG.copy()
        img.alpha_composite(page_card(1.0 + 0.35 * ease_out(g / 80)), (90, 620))
        KICK(img, "48 LAWS OF POWER", g, 360)
        put(img, [("HUKUM ", OFF), ("36", LIME)], BEB(170), 86, 400, g - 3)
        return img
    if f < S5:                                          # A vs B explainer
        g = f - S4
        img = BG.copy()
        lay, t = panels(g); img.alpha_composite(lay)
        KICK(img, "MASALAH SEPELE YANG SAMA", g, 170)
        put(img, [("DUA RESPONS.", OFF)], BEB(130), 86, 215, g - 3)
        day = 1 + int(round(6 * t))
        if g >= 40: putc(img, [(f"HARI {day}", OFF)], BEB(76), W / 2, 365, 99, style="fade")
        putc(img, [("DITANGGEPIN", OFF)], M800(40), 294, 505, g - 12, track=3, style="fade")
        putc(img, [("DICUEKIN", LIME)], M800(40), 786, 505, g - 12, track=3, style="fade")
        putc(img, [("PERHATIAN", STEEL)], M800(26), 294, 1100, g - 30, track=4, style="fade")
        putc(img, [("PERHATIAN", STEEL)], M800(26), 786, 1100, g - 30, track=4, style="fade")
        L = ["Dibales.", "Dibahas.", "Makin rame."]; R = ["Didiemin.", "Gak ada bahan.", "Hilang sendiri."]
        for j in range(3):
            st = 60 + j * 60
            putc(img, [(L[j], OFF)], M38, 294, 1190, g - st, style="rise") if g < st + 60 or j == 2 else None
            putc(img, [(R[j], LIME)], M38, 786, 1190, g - st, style="rise") if g < st + 60 or j == 2 else None
        if g >= 260:
            putc(img, [("Semakin besar perhatian, semakin kuat masalahnya.", OFF)], M34, W / 2, 1335, g - 260, style="rise")
        return img
    if f < S6:                                          # the quote
        g = f - S5
        img = FREEZE_BG.copy(); img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (150,)))
        KICK(img, "48 LAWS OF POWER · HUKUM 36", g, 520)
        qf = font("Playfair.ttf", 74)
        lines = [[("“Sepelekan hal-hal", OFF)], [("yang tidak dapat", OFF)], [("Anda miliki:", OFF)],
                 [("mengabaikannya", LIME)], [("adalah pembalasan", OFF)], [("terbaik.”", OFF)]]
        for j, ln in enumerate(lines):
            put(img, ln, qf, 86, 590 + j * 100, g - 6 - j * 9, style="rise")
        put(img, [("— Robert Greene", STEEL)], font("Mont600.ttf", 38), 94, 1230, g - 70, style="rise")
        return img
    if f < S7:                                          # kenapa
        g = f - S6
        img = BG.copy()
        KICK(img, "KENAPA?", g, 380)
        put(img, [("TIAP LU BALES,", OFF)], BEB(140), 86, 425, g - 3)
        put(img, [("LU KASIH DIA", OFF)], BEB(140), 86, 560, g - 12)
        put(img, [("PANGGUNG.", LIME)], BEB(140), 86, 695, g - 21)
        put(img, [("Menurut Greene, menanggapi masalah", OFF)], M38, 94, 880, g - 45, style="rise")
        put(img, [("sepele justru ngasih dia kredibilitas.", OFF)], M38, 94, 932, g - 49, style="rise")
        return img
    if f < S8:                                          # AI tip
        g = f - S7
        img = BG.copy()
        KICK(img, "AI TIPS", g, 360)
        put(img, [("MAU BEDAH BUKU", OFF)], BEB(130), 86, 380, g - 3)
        put(img, [("KAYAK GINI?", LIME)], BEB(130), 86, 505, g - 8)
        k = ease_out((g - 10) / 8)
        if k > 0:
            box = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([86, 680, 994, 1020], radius=28, fill=GRAPHITE + (int(240 * k),))
            bd.rectangle([86, 710, 94, 990], fill=LIME + (int(255 * k),)); img.alpha_composite(box)
        put(img, [("1. Foto cover, upload ke AI.", OFF)], M42, 130, 715, g - 14, style="rise")
        put(img, [("2. Ketik: “Pilih 3 hukum paling", OFF)], M42, 130, 785, g - 22, style="rise")
        put(img, [("    relevan + kasih contohnya.”", OFF)], M42, 130, 843, g - 22, style="rise")
        put(img, [("3. Baca bab-nya langsung.", OFF)], M42, 130, 925, g - 30, style="rise")
        return img
    g = f - S8                                          # CTA
    img = cover_full(1.18 - 0.06 * g / (END0 - S8), 0.55)
    img.alpha_composite(Image.new("RGBA", (W, H), CARBON + (175,))); img.alpha_composite(OV2)
    put(img, [("BUKU APA YANG", OFF)], BEB(130), 86, 360, g)
    put(img, [("HARUS GW ", OFF), ("BEDAH", LIME)], BEB(130), 86, 485, g - 4)
    put(img, [("BERIKUTNYA?", OFF)], BEB(130), 86, 610, g - 8)
    put(img, [("Komen di bawah. Save buat nanti.", OFF)], M42, 94, 790, g - 2 * B, style="rise")
    return img

def frame(f):
    if f >= END0: return end_card(f - END0)
    img = scene(f); WM(img)
    for cut in CUTS:
        if cut <= f < cut + 3: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (f - cut) / 3)))))
    return img

def cover():
    img = cover_full(1.0, 0.62); img.alpha_composite(grad(0.96, 1100, 0.6, 500))
    put(img, [("BEDAH BUKU · HUKUM 36", LIME)], font("Mont800.ttf", 34), 94, 150, 99, track=4)
    put(img, [("MAKIN LU BALES,", OFF)], BEB(175), 86, 195, 99)
    put(img, [("MAKIN LU KALAH.", LIME)], BEB(175), 86, 365, 99)
    WM(img); return img.convert("RGB")

if PREVIEW:
    if sys.argv[3] == "cover":
        cover().save(sys.argv[2], quality=92); sys.exit()
    for f in map(int, sys.argv[3].split(",")): finish(frame(f), f).save(f"{D}pv_{f:04d}.jpg", quality=85)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(finish(frame(f), f).tobytes())
    p.stdin.close(); p.wait()
