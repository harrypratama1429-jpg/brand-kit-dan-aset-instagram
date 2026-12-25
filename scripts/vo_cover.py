import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dg_full.py")).read()
exec(_s[:_s.index("def frames():")])
img = place(photo("p3.jpg"), 1.22, 0.5, 0.6).convert("RGBA"); img.alpha_composite(OV_TOP)
KICK(img, "FIT AT 40 · CERITA GW", 99, 170)
put(img, [("KENAPA GW", OFF)], BEB(170), 86, 215, 99)
put(img, [("LATIHAN?", LIME)], BEB(170), 86, 380, 99)
finish(img, 0).save("/home/user/izzi_zean/FINAL/Cover_Minggu_KenapaGwLatihan_1080x1920.jpg", quality=92)
