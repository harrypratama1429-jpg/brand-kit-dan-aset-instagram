import sys
s=open(sys.argv[0].replace('fotocards.py','back40.py')).read()
sys.argv=[sys.argv[0],sys.argv[1],'x.mp4']
exec(s[:s.index('if PREVIEW:')])
CROP.update({"up/f2.jpg": (0, 300, 1086, 1448), "up/f3.jpg": (0, 0, 1086, 1448), "up/f4.jpg": (60, 280, 1086, 1448)})
CARDS = [("up/f4.jpg", "01 · SELESAI KERJA", [("SKIP GYM", OFF)], [("HARI ", OFF), ("INI?", LIME)], "Kerjaan belum kelar. Badan udah lelah."),
         ("up/f2.jpg", "02 · PERJALANAN", [("MACET.", OFF)], [("MAKIN ", OFF), ("MALES.", LIME)], "Alasan buat pulang aja makin banyak."),
         ("up/f1.jpg", "03 · KEPALA PENUH", [("PUSING", OFF)], [("SEHARIAN.", LIME)], "Justru ini alasan gw tetap jalan."),
         ("up/f3.jpg", "04 · TETAP DATANG", [("SAMPE", OFF)], [("JUGA.", LIME)], "Bukan atlet. Cuma bapak yang tetap datang.")]
for i,(f,k,l1,l2,sub) in enumerate(CARDS,1):
    img=photoframe(photo(f),1.0,f); img.alpha_composite(OV_TOP)
    put(img,[(k,LIME)],font("Mont800.ttf",30),92,170,99,track=4,style="fade")
    put(img,l1,BEB(170),80,215,99,style="fade")
    put(img,[(t.replace(" 💪",""),c) for t,c in l2],BEB(170),80,385,99,style="fade")
    put(img,[(sub,OFF)],font("Mont600.ttf",36),88,560,99,style="fade")
    put(img,[("@izzi_zean",STEEL)],font("Mont600.ttf",30),88,1800,99,style="fade",alpha=0.8)
    img.convert("RGB").save(f"{BASE}/up/card{i}.jpg",quality=93)
