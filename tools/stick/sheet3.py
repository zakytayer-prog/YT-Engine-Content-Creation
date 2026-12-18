from rig import *
# close-ups of the three new expressions
b=man(230,1110,2.7,"wink_big",stance=0)+man(640,1110,2.7,"goofy",stance=0,tilt=-6)+woman(1050,1090,2.7,"blank")
for x,t in[(230,"غمزة"),(640,"ضحكة عبيطة"),(1050,"ولا فارقة معاها")]:
    b+=f'<text x="{x}" y="60" fill="#ECE5DA" font-family="Plex" font-size="30" text-anchor="middle" direction="rtl">{t}</text>'
open("faces.svg","w").write(canvas(1280,720,b))
# full bodies with hair colour
b=man(260,610,1,"calm",tilt=3,stance=4)+man(520,610,1,"wink_big",arms=(8,40),tilt=5,stance=5)+woman(780,610,1,"blank")+woman(1030,610,1,"smile",heart=True,tilt=7)
open("full.svg","w").write(canvas(1280,720,b))
