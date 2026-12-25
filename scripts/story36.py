"""Story graphics: ask followers which Greene law next."""
import sys, os, math
sys.argv = [sys.argv[0], sys.argv[1], "x", "sec"]
_here = os.path.dirname(os.path.abspath(__file__))
_g = open(os.path.join(_here, "greene3.py")).read()
exec(_g[:_g.index("CHIPS = ")])
OUTD = "/home/user/izzi_zean/FINAL/"

def slot(img, y0, y1, label):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(86, 994, 28): d.line([(x, y0), (x + 14, y0)], fill=STEEL + (160,), width=3); d.line([(x, y1), (x + 14, y1)], fill=STEEL + (160,), width=3)
    for y in range(y0, y1, 28): d.line([(86, y), (86, y + 14)], fill=STEEL + (160,), width=3); d.line([(994, y), (994, y + 14)], fill=STEEL + (160,), width=3)
    img.alpha_composite(lay)
    putc(img, [(label, STEEL)], M800(28), W / 2, (y0 + y1) / 2 - 18, 99, track=4, style="fade")

# Story 1: poll with 4 options
img = BG.copy()
book_at(img, 300, 880, 600, rot=-7)
put(img, [("BEDAH BUKU · NEXT", LIME)], M800(34), 94, 230, 99, track=4)
put(img, [("HUKUM MANA", OFF)], BEB(150), 86, 275, 99)
put(img, [("LAGI YANG MAU", OFF)], BEB(150), 86, 415, 99)
put(img, [("GW ", OFF), ("BEDAH?", LIME)], BEB(150), 86, 555, 99)
opts = [("1", "Jangan lebih bersinar dari atasan"), ("2", "Jangan terlalu percaya teman"),
        ("4", "Bicara lebih sedikit dari perlu"), ("7", "Orang lain kerja, lu dapat kredit")]
for j, (n, t) in enumerate(opts):
    y = 780 + j * 118
    ImageDraw.Draw(img).rounded_rectangle([86, y, 994, y + 96], radius=48, fill=GRAPHITE + (255,), outline=(70, 70, 70, 255), width=2)
    put(img, [(f"HUKUM {n}", LIME)], BEB(58), 120, y + 18, 99)
    put(img, [(t, OFF)], M38, 330, y + 26, 99)
#slot(img, 1290, 1560, "TARUH STIKER POLLING DI SINI")
put(img, [("Gak ada di list? Bales Story ini pakai nomornya (1–48).", STEEL)], M34, 94, 1600, 99)
img.convert("RGB").save(OUTD + "Story_BedahBuku_Next_Polling.jpg", quality=93)

# Story 2: question box
img = BG.copy()
book_at(img, 720, W / 2, 1330, rot=4)
put(img, [("48 LAWS OF POWER", LIME)], M800(34), 94, 230, 99, track=4)
put(img, [("UDAH NONTON", OFF)], BEB(150), 86, 275, 99)
put(img, [("HUKUM 36?", LIME)], BEB(150), 86, 415, 99)
put(img, [("Sekarang lu yang pilih hukum berikutnya.", OFF)], M42, 94, 590, 99)
#slot(img, 680, 900, "TARUH STIKER PERTANYAAN DI SINI")
img.convert("RGB").save(OUTD + "Story_BedahBuku_Next_Pertanyaan.jpg", quality=93)
print("ok")
