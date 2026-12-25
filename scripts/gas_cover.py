import sys
s=open(sys.argv[0].replace('gas_cover.py','gas.py')).read()
sys.argv=[sys.argv[0],sys.argv[1],'x.mp4']
exec(s[:s.index('if PREVIEW:')])
img=photoframe(photo("up/f3.jpg"),1.0,"up/f3.jpg"); img.alpha_composite(OV_TOP)
put(img,[("FIT AT 40 · GAS TERUS",LIME)],font("Mont800.ttf",30),92,170,99,track=4,style="fade")
put(img,[("LATIHAN",OFF)],BEB(190),80,215,99,style="fade")
put(img,[("TETEP ",OFF),("HARUS.",LIME)],BEB(190),80,405,99,style="fade")
img.convert("RGB").save(BASE+"/gas_cover.jpg",quality=93)
