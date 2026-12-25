import sys, os
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, "pushreel.py")).read().split("if PREVIEW:\n    want")[0])
im = place(seg(BASE + "/fri2/w01.mp4", 16.5, 1)[0], 1.12, 0.5, 0.55).convert("RGBA"); im.alpha_composite(OV)
put(im, [("FIT AT 40 · DAILY GRIND", LIME)], font("Mont800.ttf", 34), 74, 300, 99, track=4, style="rise")
put(im, [("PUSH", OFF)], BEB(230), 64, 345, 99)
put(im, [("DAY.", LIME)], BEB(230), 64, 535, 99)
put(im, [("5 gerakan. 3 otot.", OFF)], font("Mont600.ttf", 52), 72, 760, 99, style="rise")
WM(im); im.convert("RGB").save(sys.argv[3], quality=92)
