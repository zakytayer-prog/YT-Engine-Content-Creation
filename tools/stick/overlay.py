"""Draw Arabic labels / speech bubbles over a glow scene. usage: overlay.py in.png out.png spec.json"""
import sys, json, subprocess, os
FONTS="/home/user/yt-engine-content-creation/assets/fonts"
src,out,spec=sys.argv[1],sys.argv[2],json.load(open(sys.argv[3]))
W,H=1280,720; el=[]
for it in spec:
    t=it["type"]
    if t=="title":
        el.append(f'<rect x="{it["x"]-it["w"]/2}" y="{it["y"]-38}" width="{it["w"]}" height="62" fill="#080C11" stroke="#ECE5DA" stroke-width="3"/>'
                  f'<text x="{it["x"]}" y="{it["y"]+5}" fill="{it.get("color","#ECE5DA")}" font-family="Alx" font-size="34" text-anchor="middle">{it["text"]}</text>')
    elif t=="frame":  # bracket lines from title to sides
        x1,x2,y,y2=it["x1"],it["x2"],it["y"],it["y2"]
        el.append(f'<path d="M{it["tl"]},{y} H{x1} V{y2} M{it["tr"]},{y} H{x2} V{y2}" stroke="#ECE5DA" stroke-width="2.5" fill="none"/>')
    elif t=="dot":
        c={"green":"#4CC05A","red":"#E2572D"}[it["color"]]; anchor="end" if it["side"]=="left" else "start"
        tx=it["x"]-26 if it["side"]=="left" else it["x"]+26
        el.append(f'<circle cx="{it["x"]}" cy="{it["y"]}" r="15" fill="{c}" filter="url(#g)"/>'
                  f'<text x="{tx}" y="{it["y"]+9}" fill="#ECE5DA" font-family="Alx" font-size="26" text-anchor="{anchor}" direction="ltr">{it["text"]}</text>')
    elif t=="bubble":
        x,y,tx,ty=it["x"],it["y"],it["tx"],it["ty"]
        el.append(f'<path d="M{tx},{ty} L{tx},{y+18} H{x}" stroke="#ECE5DA" stroke-width="2.5" fill="none"/>'
                  f'<text x="{x}" y="{y}" fill="#ECE5DA" font-family="Alx" font-size="30" text-anchor="middle">{it["text"]}</text>')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><style>@font-face{{font-family:Alx;src:url(file://{FONTS}/Alexandria-SemiBold.ttf)}}</style>
<filter id="g"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<image href="file://{os.path.abspath(src)}" width="{W}" height="{H}"/>{"".join(el)}</svg>'''
tmp=out+".svg"; open(tmp,"w").write(svg)
js=f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W},height:{H}}},deviceScaleFactor:2}});await p.goto('file://{os.path.abspath(tmp)}');await p.waitForTimeout(500);await p.screenshot({{path:'{os.path.abspath(out)}'}});await b.close();}})();"
subprocess.run(["node","-e",js],check=True); os.remove(tmp)
