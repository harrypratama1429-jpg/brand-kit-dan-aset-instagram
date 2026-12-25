import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cine.py")).read()
exec(_s[:_s.index("def frames():")])
img = place(photo("c2_hands_hips.png"), 1.0, 0.45, 0.4).convert("RGBA"); img.alpha_composite(OV_BOT)
KICK(img, "FIT AT 40 · HARI INI", 99, 970)
put(img, [("GAK FIT.", OFF)], BEB(190), 86, 1015, 99)
put(img, [("TETAP GERAK.", LIME)], BEB(170), 86, 1195, 99)
finish(img, 0).save("/home/user/izzi_zean/FINAL/Cover_KurangFit_TetapGerak_1080x1920.jpg", quality=92)
