"""Builds the My Take logo SVGs from Permanent Marker's real outlines (no font needed to display them)."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = TTFont(os.path.join(ROOT, "fonts", "PermanentMarker-Regular.ttf"))
GS, CMAP, HMTX = FONT.getGlyphSet(), FONT.getBestCmap(), FONT["hmtx"]
UPM = FONT["head"].unitsPerEm
CAP = FONT["OS/2"].sCapHeight

INK, YELLOW, PAPER, RED = "#141210", "#FFE01B", "#F5F1E8", "#E5211B"


def text_path(text, size, x0=0.0, y_base=0.0, tracking=0.0):
    """Path data for text set at `size` px, baseline at y_base; returns (d, advance)."""
    s = size / UPM
    pen = SVGPathPen(GS)
    x = x0
    for ch in text:
        g = CMAP[ord(ch)]
        tp = TransformPen(pen, (s, 0, 0, -s, x, y_base))
        GS[g].draw(tp)
        x += HMTX[g][0] * s + tracking
    return pen.getCommands(), x - x0 - tracking


def wordmark(fill, dot, pad=0):
    size = 200
    cap = CAP * size / UPM
    d, w = text_path("MY TAKE", size, pad, pad + cap, tracking=-6)
    r = cap * 0.17
    cx = pad + w + r * 1.9
    cy = pad + cap - r
    W, H = cx + r + pad, cap * 1.06 + 2 * pad
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" width="{W:.0f}" height="{H:.0f}">'
            f'<title>My Take</title><path fill="{fill}" d="{d}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{dot}"/></svg>')


def stacked(fill, dot, bg=None, box=1000):
    """MY over TAKE, the dot after TAKE; centred in a square (the avatar mark)."""
    size = 330
    _, ww = text_path("TAKE", size, tracking=-10)
    size = size * (box * 0.76) / (ww + CAP * size / UPM * 0.5)  # TAKE + dot fits the circle-safe width
    cap = CAP * size / UPM
    gap = cap * 0.16
    _, w1 = text_path("MY", size, tracking=-10)
    _, w2 = text_path("TAKE", size, tracking=-10)
    r = cap * 0.15
    total_w = max(w1, w2 + r * 3.4)
    x0 = (box - total_w) / 2
    y1 = (box - (2 * cap + gap)) / 2 + cap
    d1, _ = text_path("MY", size, x0, y1, tracking=-10)
    d2, _ = text_path("TAKE", size, x0, y1 + cap + gap, tracking=-10)
    cx, cy = x0 + w2 + r * 1.9, y1 + cap + gap - r
    bgr = f'<rect width="{box}" height="{box}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box} {box}" width="{box}" height="{box}"><title>My Take</title>{bgr}'
            f'<path fill="{fill}" d="{d1}"/><path fill="{fill}" d="{d2}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{dot}"/></svg>')


if __name__ == "__main__":
    out = os.path.join(ROOT, "assets", "logos")
    os.makedirs(out, exist_ok=True)
    files = {
        "my-take-wordmark-ink.svg": wordmark(INK, RED),
        "my-take-wordmark-paper.svg": wordmark(PAPER, RED),
        "my-take-mark-stacked-ink.svg": stacked(INK, RED),
        "my-take-avatar.svg": stacked(INK, RED, bg=YELLOW),
    }
    for n, svg in files.items():
        open(os.path.join(out, n), "w").write(svg)
        print(n, len(svg))
