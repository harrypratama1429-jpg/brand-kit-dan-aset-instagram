import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fit2.py")).read()
exec(_s[:_s.index("def frames():")])
img = place(read_seg("w3.mp4", 24.0, 1)[0], 1.0, 0.5, 0.3).convert("RGBA"); img.alpha_composite(OV_BOT)
KICK(img, "GAK FIT, TETAP GERAK · PART 2", 99, 1100)
put(img, [("SESI", OFF)], BEB(170), 86, 1145, 99)
put(img, [("TIPIS-TIPIS.", LIME)], BEB(170), 86, 1300, 99)
finish(img, 0).save("/home/user/izzi_zean/FINAL/Cover_GakFitTetapGerak_Part2_1080x1920.jpg", quality=92)
