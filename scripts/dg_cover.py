import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dg_full.py")).read()
exec(_s[:_s.index("def frames():")])
img = place(photo("p4.jpg"), 1.10, 0.55, 0.35).convert("RGBA"); img.alpha_composite(OV_TOP)
KICK(img, "FIT AT 40 · DAILY GRIND", 99, 170)
put(img, [("FULL BODY", OFF)], BEB(190), 86, 215, 99)
put(img, [("DAY.", LIME)], BEB(190), 86, 400, 99)
finish(img, 0).save("/home/user/izzi_zean/FINAL/Cover_DailyGrind_FullBodyDay_1080x1920.jpg", quality=92)
