import sys
s=open(sys.argv[0].replace('back40_cover.py','back40.py')).read()
sys.argv=[sys.argv[0],sys.argv[1],'x.mp4']
src=s[:s.index('if PREVIEW:')]
exec(src)
img=photoframe(photo("up/f1.jpg"),1.0,"up/f1.jpg")
img.alpha_composite(OV_TOP)
put(img,[("FIT AT 40 · EDUKASI",LIME)],font("Mont800.ttf",30),92,170,99,track=4,style="fade")
put(img,[("PUNGGUNG",OFF)],BEB(190),80,215,99,style="fade")
put(img,[("MAKIN ",OFF),("BUNGKUK?",LIME)],BEB(150),80,400,99,style="fade")
img.convert("RGB").save(BASE+"/back_cover.jpg",quality=93)
