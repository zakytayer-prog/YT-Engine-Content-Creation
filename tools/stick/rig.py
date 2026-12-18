import math
INK="#080C11"; CREAM="#F3EEE6"; ACC="#E2572D"
HAIR_M="#3B2A20"; HAIR_W="#7A4128"
FONTS="/home/user/yt-engine-content-creation/assets/fonts"

def limb(x,y,length,width,angle,fill=CREAM):
    # rounded bar hanging from pivot (x,y); angle in degrees, 0 = straight down, + = outward to the right
    return (f'<g transform="translate({x},{y}) rotate({-angle})">'
            f'<rect x="{-width/2}" y="{-width/2}" width="{width}" height="{length}" rx="{width/2}" fill="{fill}" stroke="{INK}" stroke-width="5"/></g>')

def face(cx,cy,mood,lashes=False,blush=False):
    e=[]
    if blush:
        for s in(-1,1): e.append(f'<ellipse cx="{cx+19*s}" cy="{cy+6}" rx="7" ry="4" fill="{ACC}" opacity=".35"/>')
    if mood=="wink_big":
        e.append(f'<circle cx="{cx-12}" cy="{cy-5}" r="7" fill="{INK}"/>')
        e.append(f'<path d="M{cx+5},{cy-5} q8,-7 16,0" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        e.append(f'<path d="M{cx-18},{cy+7} Q{cx},{cy+12} {cx+20},{cy+3} Q{cx+12},{cy+26} {cx-6},{cy+22} Q{cx-16},{cy+18} {cx-18},{cy+7}Z" fill="{INK}"/>')
        for x1,y1,x2,y2 in[(34,-30,42,-40),(38,-20,50,-24),(40,-10,50,-8)]:
            e.append(f'<path d="M{cx+x1},{cy+y1} L{cx+x2},{cy+y2}" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/>')
    elif mood=="goofy":
        e.append(f'<circle cx="{cx-8}" cy="{cy-4}" r="6" fill="{INK}"/><circle cx="{cx+12}" cy="{cy-8}" r="6" fill="{INK}"/>')
        e.append(f'<path d="M{cx-24},{cy+16} Q{cx},{cy+12} {cx+22},{cy+2} Q{cx+16},{cy+26} {cx-4},{cy+28} Q{cx-18},{cy+28} {cx-24},{cy+16}Z" fill="{INK}"/>')
        for r in(46,58):
            e.append(f'<path d="M{cx-r*0.94},{cy-r*0.34} A{r},{r} 0 0 1 {cx-r*0.34},{cy-r*0.94}" stroke="{CREAM}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    elif mood=="blank":
        for s in(-1,1): e.append(f'<circle cx="{cx+11*s}" cy="{cy-2}" r="5" fill="{INK}"/>')
        return "".join(e)
    elif mood=="wink":
        e.append(f'<circle cx="{cx-11}" cy="{cy-4}" r="4.5" fill="{INK}"/>')
        e.append(f'<path d="M{cx+5},{cy-4} q6,-6 12,0" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    elif mood=="worried":
        for s in(-1,1):
            e.append(f'<circle cx="{cx+11*s}" cy="{cy-2}" r="4.5" fill="{INK}"/>')
            e.append(f'<path d="M{cx+5*s},{cy-19} l{11*s},{5}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        e.append(f'<path d="M{cx+30},{cy-22} q6,10 0,14 q-6,-4 0,-14Z" fill="#8FB8E0"/>')
    else:
        for s in(-1,1): e.append(f'<circle cx="{cx+11*s}" cy="{cy-4}" r="4.5" fill="{INK}"/>')
    if mood in("calm","smile","smirk","flat"):
        by=-21 if lashes else -15
        for s in(-1,1): e.append(f'<path d="M{cx+6*s},{cy+by} q{5*s},-2 {10*s},0" stroke="{INK}" stroke-width="{2.5 if lashes else 3}" fill="none" stroke-linecap="round"/>')
    if mood=="wink":
        e.append(f'<path d="M{cx-16},{cy-14} q6,-5 12,-1" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
        e.append(f'<path d="M{cx+5},{cy-17} q6,-3 12,1" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    m={"smile":f'M{cx-11},{cy+9} q11,11 22,0',
       "calm":f'M{cx-8},{cy+11} q8,4 16,0',
       "flat":f'M{cx-8},{cy+12} h16',
       "worried":f'M{cx-9},{cy+15} q9,-8 18,0',
       "wink":f'M{cx-12},{cy+8} q12,12 24,-2',
       "smirk":f'M{cx-6},{cy+12} q10,3 16,-6'}.get(mood)
    if m is None: return "".join(e)
    e.append(f'<path d="{m}" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    if lashes:
        for s in(-1,1): e.append(f'<path d="M{cx+14*s},{cy-7} l{4*s},-2" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
    return "".join(e)

def man(x,y,s=1,mood="calm",arms=(8,8),clasp=False,tilt=0,stance=3):
    p=[]
    if clasp:  # nervous: both arms forward, hands together at front
        pass
    else:
        p.append(limb(-50,-210,100,24,-arms[0])); p.append(limb(50,-210,100,24,arms[1]))
    p.append(limb(-18,-128,128,28,-stance)); p.append(limb(18,-128,128,28,stance))
    p.append(f'<path d="M-44,-200 Q-44,-226 -18,-226 L18,-226 Q44,-226 44,-200 L34,-130 Q32,-110 12,-110 L-12,-110 Q-32,-110 -34,-130 Z" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    if clasp:
        p.append(limb(-44,-208,98,24,28)); p.append(limb(44,-208,98,24,-28))
    hair=f'<path d="M-33,-280 C-36,-306 -12,-316 6,-312 C20,-318 40,-306 36,-284 C30,-296 14,-300 0,-296 C-12,-300 -26,-294 -33,-280 Z" fill="{CREAM}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'.replace(f'fill="{CREAM}"',f'fill="{HAIR_M}"',1)
    p.append(f'<g transform="rotate({tilt},0,-240)"><circle cx="0" cy="-268" r="36" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>{hair}{face(0,-264,mood)}</g>')
    return f'<g transform="translate({x},{y}) scale({s})" filter="url(#glow)">{"".join(p)}</g>'

def woman(x,y,s=1,mood="calm",arms=(8,8),face_right=True,heart=False,tilt=0,blush=None):
    k=1 if face_right else -1
    p=[]
    p.append(f'<path d="M{-20*k},-290 C{-60*k},-292 {-64*k},-250 {-52*k},-205 C{-48*k},-192 {-40*k},-196 {-42*k},-210 C{-46*k},-240 {-40*k},-262 {-18*k},-266 Z" fill="{HAIR_W}" stroke="{INK}" stroke-width="4"/>')  # ponytail
    p.append(limb(-40,-208,92,20,-arms[0])); p.append(limb(40,-208,92,20,arms[1]))
    p.append(f'<rect x="-30" y="-222" width="60" height="80" rx="20" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    p.append(f'<path d="M-24,-158 L24,-158 L56,-72 Q0,-62 -56,-72 Z" fill="{CREAM}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    p.append(limb(-15,-74,74,22,0)); p.append(limb(15,-74,74,22,0))
    if blush is None: blush=heart
    bangs=f'<path d="M-30,-276 C-26,-298 8,-304 28,-284 C16,-290 2,-286 -8,-278 C-14,-284 -22,-282 -30,-276 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
    cap=f'<path d="M{-34*k},-256 C{-40*k},-300 {32*k},-306 {34*k},-266 C{22*k},-282 {-2*k},-288 {-18*k},-274 C{-26*k},-268 {-30*k},-262 {-34*k},-256 Z" fill="{HAIR_W}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
    tie=f'<ellipse cx="{-30*k}" cy="-280" rx="6" ry="8" fill="{ACC}" stroke="{INK}" stroke-width="3"/>'
    p.append(f'<g transform="rotate({tilt},0,-235)"><circle cx="0" cy="-262" r="34" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>{cap}{tie}{face(0,-258,mood,lashes=True,blush=blush)}</g>')
    g=f'<g transform="translate({x},{y}) scale({s})" filter="url(#glow)">{"".join(p)}</g>'
    if heart:
        hx,hy=x+60*s,y-330*s
        g+=(f'<path transform="translate({hx},{hy}) scale({s*1.3})" d="M0,8 C-14,-4 -20,-14 -12,-20 C-6,-24 0,-20 0,-14 C0,-20 6,-24 12,-20 C20,-14 14,-4 0,8Z" fill="{ACC}" filter="url(#glowA)"/>')
    return g

def canvas(w,h,body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<style>@font-face{{font-family:Alx;src:url(file://{FONTS}/Alexandria-ExtraBold.ttf)}}
@font-face{{font-family:Plex;src:url(file://{FONTS}/IBMPlexSansArabic-Regular.ttf)}}</style>
<radialGradient id="bg" cx="50%" cy="30%" r="80%"><stop offset="0" stop-color="#172A44"/><stop offset=".55" stop-color="#0D1624"/><stop offset="1" stop-color="{INK}"/></radialGradient>
<radialGradient id="floor" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#E8E2D8" stop-opacity=".35"/><stop offset="1" stop-color="#E8E2D8" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur in="SourceAlpha" stdDeviation="9" result="b"/>
<feFlood flood-color="#FFFFFF" flood-opacity=".55"/><feComposite in2="b" operator="in" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="glowA" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<ellipse cx="{w/2}" cy="{h-70}" rx="{w*.55}" ry="55" fill="url(#floor)"/>
{body}</svg>'''
