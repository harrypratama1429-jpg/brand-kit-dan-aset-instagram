import sys
src=open(sys.argv[0].replace('sibuk_cover.py','sibuk.py')).read()
sys.argv=[sys.argv[0],sys.argv[1],'x.mp4']
exec(src[:src.index('if PV:')])
img=BG.copy()
chip(img,"DAD MODE",99,y=230)
for j,(txt,col,y) in enumerate([("SIBUK",OFF,380),("BUKAN ALASAN.",LIME,540)]):
    L=text_img([(txt,col)],BEB(170 if j else 200),track=2); paste_scaled(img,L,W/2,y,1.0)
P=pose("e_pusing",640); img.alpha_composite(P,(int(W/2-P.width/2),1300-P.height))
cap=text_img([("BAPAK ",OFF),("40+ ",LIME),("WAJIB NONTON",OFF)],M8(60),track=1); paste_scaled(img,cap,W/2,1420,1.0)
img.convert("RGB").save(BASE+"/cover.jpg",quality=93)
