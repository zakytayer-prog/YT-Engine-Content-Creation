from rig import *
W,H=1280,720
# 1) cast sheet
b=""
b+=man(150,610,1,"calm"); b+=man(390,610,1,"worried",clasp=True,tilt=-6,stance=0); b+=man(630,610,1,"wink",arms=(8,40),tilt=5,stance=5)
b+=woman(870,610,1,"calm"); b+=woman(1110,610,1,"smile",heart=True,tilt=7)
for x,t in [(150,"هادي"),(390,"متوتر"),(630,"واثق"),(870,"هي"),(1110,"معجبة")]:
    b+=f'<text x="{x}" y="680" fill="#ECE5DA" font-family="Plex" font-size="26" text-anchor="middle" direction="rtl">{t}</text>'
open("sheet.svg","w").write(canvas(W,H,b))
# 2) thumbnail mock
b=man(300,640,1.15,"smirk",arms=(8,8),tilt=4,stance=5); b+=woman(560,640,1.1,"smile",heart=True,tilt=-7)
b+=f'<text x="1180" y="300" fill="#ECE5DA" font-family="Alx" font-size="104" text-anchor="start" direction="rtl">قاعدة</text>'
b+=f'<text x="1180" y="430" fill="{ACC}" font-family="Alx" font-size="104" text-anchor="start" direction="rtl">متجريش</text>'
b+=f'<text x="1180" y="540" fill="#ECE5DA" font-family="Alx" font-size="104" text-anchor="start" direction="rtl">وراها</text>'
open("thumb.svg","w").write(canvas(W,H,b))
