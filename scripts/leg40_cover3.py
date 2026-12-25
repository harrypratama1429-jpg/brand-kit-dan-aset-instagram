import sys, os
sys.argv = [sys.argv[0], sys.argv[1], "x.mp4", "0"]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "leg40_v3.py")).read()
exec(_s[:_s.index("def frames():")])
img = place(photo("cine/c3_sneakers.png"), 1.0, 0.55, 0.55).convert("RGBA"); img.alpha_composite(OV_TOP)
KICK(img, "PROJECT KAKI 40", 99, 170)
put(img, [("PERNAH ACL.", OFF)], BEB(165), 86, 215, 99)
put(img, [("TETAP LEG DAY.", LIME)], BEB(165), 86, 400, 99)
finish(img, 0).save("/home/user/izzi_zean/FINAL/Cover_ProjectKaki40_Day1_v3_ACL_1080x1920.jpg", quality=92)
