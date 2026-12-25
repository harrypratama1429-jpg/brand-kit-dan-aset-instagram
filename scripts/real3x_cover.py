import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "real3x.py")).read()
exec(_s[:_s.index("if PREVIEW:")])
img = place(photo("p3.jpg"), 1.14, 0.5, 0.66).convert("RGBA")
img.alpha_composite(OV_BOT)
KICK(img, "FIT AT 40 · TIPS", 99, 1000)
put(img, [("SIBUK?", OFF)], BEB(170), 86, 1040, 99)
put(img, [("LATIHAN ", OFF), ("3X", LIME)], BEB(170), 86, 1200, 99)
put(img, [("SEMINGGU CUKUP.", OFF)], BEB(130), 86, 1360, 99)
emo(img, "n3", 300, 900, 1820, 99)
finish(img, 0).save("/home/user/izzi_zean/FINAL/Cover_Latihan3xSeminggu_FootageAsli_1080x1920.jpg", quality=92)
