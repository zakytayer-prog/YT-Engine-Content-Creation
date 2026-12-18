import math
INK="#080C11"; CREAM="#F3EEE6"; ACC="#E2572D"
FONTS="/home/user/yt-engine-content-creation/assets/fonts"

def limb(x,y,length,width,angle,fill=CREAM):
    # rounded bar hanging from pivot (x,y); angle in degrees, 0 = straight down, + = outward to the right
    return (f'<g transform="translate({x},{y}) rotate({-angle})">'
            f'<rect x="{-width/2}" y="{-width/2}" width="{width}" height="{length}" rx="{width/2}" fill="{fill}" stroke="{INK}" stroke-width="5"/></g>')

def face(cx,cy,mood):
    e=[]
    if mood=="wink":
        e.append(f'<circle cx="{cx-11}" cy="{cy-4}" r="4.5" fill="{INK}"/>')
        e.append(f'<path d="M{cx+5},{cy-4} q6,-6 12,0" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    elif mood=="worried":
        for s in(-1,1):
            e.append(f'<circle cx="{cx+11*s}" cy="{cy-2}" r="4.5" fill="{INK}"/>')
            e.append(f'<path d="M{cx+5*s},{cy-19} l{11*s},{5}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        e.append(f'<path d="M{cx+30},{cy-22} q6,10 0,14 q-6,-4 0,-14Z" fill="#8FB8E0"/>')
    else:
        for s in(-1,1): e.append(f'<circle cx="{cx+11*s}" cy="{cy-4}" r="4.5" fill="{INK}"/>')
    m={"smile":f'M{cx-11},{cy+9} q11,11 22,0',
       "calm":f'M{cx-8},{cy+11} q8,4 16,0',
       "flat":f'M{cx-8},{cy+12} h16',
       "worried":f'M{cx-9},{cy+15} q9,-8 18,0',
       "wink":f'M{cx-12},{cy+8} q12,12 24,-2',
       "smirk":f'M{cx-6},{cy+12} q10,3 16,-6'}[mood]
    e.append(f'<path d="{m}" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    return "".join(e)

def man(x,y,s=1,mood="calm",arms=(8,8),clasp=False):
    p=[]
    if clasp:  # nervous: both arms forward, hands together at front
        pass
    else:
        p.append(limb(-50,-210,100,24,-arms[0])); p.append(limb(50,-210,100,24,arms[1]))
    p.append(f'<rect x="-38" y="-224" width="76" height="112" rx="24" fill="{CREAM}"/>')
    p.append(limb(-18,-128,128,28,0)); p.append(limb(18,-128,128,28,0))
    if clasp:
        p.append(limb(-44,-208,98,24,28)); p.append(limb(44,-208,98,24,-28))
    p.append(f'<circle cx="0" cy="-268" r="36" fill="{CREAM}"/>')
    p.append(face(0,-268,mood))
    return f'<g transform="translate({x},{y}) scale({s})" filter="url(#glow)">{"".join(p)}</g>'

def woman(x,y,s=1,mood="calm",arms=(8,8),face_right=True,heart=False):
    k=1 if face_right else -1
    p=[]
    p.append(f'<path d="M{-20*k},-290 C{-60*k},-292 {-64*k},-250 {-52*k},-205 C{-48*k},-192 {-40*k},-196 {-42*k},-210 C{-46*k},-240 {-40*k},-262 {-18*k},-266 Z" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')  # ponytail
    p.append(limb(-40,-208,92,20,-arms[0])); p.append(limb(40,-208,92,20,arms[1]))
    p.append(f'<rect x="-30" y="-222" width="60" height="80" rx="20" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    p.append(f'<path d="M-30,-160 L30,-160 L58,-70 Q0,-60 -58,-70 Z" fill="{CREAM}" stroke="{CREAM}" stroke-width="8" stroke-linejoin="round"/>')
    p.append(limb(-15,-74,74,22,0)); p.append(limb(15,-74,74,22,0))
    p.append(f'<circle cx="0" cy="-262" r="34" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    p.append(face(0,-262,mood))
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
