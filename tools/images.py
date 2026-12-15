#!/usr/bin/env python3
"""Scene stills and thumbnails for the Gazibeya shorts.

Generation runs on ElevenLabs (Seedream 5.5, 1440x2560 native, one take per scene) through the
ElevenLabs connector, because the public ElevenLabs API has no image endpoint. This file owns
everything around that call, so the batch is reproducible:

  prompts <episode.json>          print the 4 scene prompts (JSON) for one episode
  ingest  <episode.json> <n> <file>  normalise a downloaded image into assets/<id>/scene_0n.jpg
                                  (exactly 1440x2560, cover-crop if the provider drifted, sRGB)
  thumb   <episode.json> [scene]  build output/<id>_<slug>_tn.png at 1080x1920 from a scene,
                                  with thumbnail_text in Alexandria 800 (brand palette only)
  check   <episode.json>          verify 4 scenes exist at 1440x2560 and the thumbnail at 1080x1920

The four scenes are one coherent sequence built from the episode's own subject_setup and
focal_tension (so no prompt is shared across shorts): the hero frame, a wider establishing
frame, an extreme close-up on the focal tension, and the resolved frame for the loop question.
"""
from __future__ import annotations

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.cinema_renderer import load_still  # noqa: E402  (cover-crop, never stretch)

MODEL = "bytedance-seedream-5.5"
PARAMS = {"aspect_ratio": "9:16", "resolution": "3K", "custom_width": 1440, "custom_height": 2560, "background": "opaque"}
INK, CREAM, ORANGE = (8, 12, 17), (236, 229, 218), (226, 87, 45)

STYLE = (
    "Cinematic film still, 35mm lens, shallow depth of field, natural skin texture, real people, "
    "Cairo or a neutral modern city at night or dusk. Colour grade restricted to three colours: "
    "near-black #080C11 shadows, warm cream #ECE5DA light, and exactly one small burnt-orange "
    "#E2572D accent. No other saturated colours, no gradients of blue or teal. "
    "Vertical 9:16 composition: the subject sits in the upper-middle of the frame, between 15% and "
    "70% of the height and inside the central 70% of the width; the lower part of the scene falls "
    "into natural shadow (floor, table, street) and the top into a plain dark sky, wall or ceiling, the "
    "photograph filling the whole frame edge to edge, never flat black bars or letterboxing. Absolutely no text, letters, numbers, signs, "
    "logos, captions or watermarks anywhere in the image. Not a crowd of people turning to look at "
    "someone entering a room."
)

SHOTS = [
    "Hero frame, medium shot. {setup}. {tension}.",
    "Wide establishing shot of the same moment and place, the same man small in the frame, more of "
    "the environment visible, quieter and darker. {setup}.",
    "Extreme close-up detail, macro, very shallow focus, of exactly this: {tension}. Everything "
    "else dissolves into dark soft bokeh.",
    "The same man a moment later, calmer and settled, still and centred, the tension resolved, "
    "softer warm light on his face. Same place as: {setup}.",
]


def load_ep(path: str) -> dict:
    d = json.load(open(path, encoding="utf-8"))
    return d[0] if isinstance(d, list) else d


# One recurring man across all 90 shorts (owner decision 2026-12-15). Every scene node is wired to
# CAST_REF through the model's `images` input; without it the model invents a new face per scene.
CAST_REF = "assets/cast/man_ref.png"
CAST_ID = ("Use the reference image for the man's identity: the same Egyptian man, same face, short dark "
           "curly hair, short trimmed beard, dark olive overshirt over a black t-shirt. Only he has this face: "
           "any other people in the frame are clearly different men. ")
CAST_DETAIL = ("Use the reference image for continuity: any part of a man visible here is this same man, "
               "same skin tone, with the cuff of his dark olive overshirt. ")


def prompts(ep: dict) -> list[str]:
    setup, tension = ep["subject_setup"].rstrip("."), ep["focal_tension"].rstrip(".")
    return [(CAST_DETAIL if i == 2 else CAST_ID) + s.format(setup=setup, tension=tension) + " " + STYLE
            for i, s in enumerate(SHOTS)]


def ingest(ep: dict, n: int, src: str) -> str:
    dst = os.path.join(ROOT, ep["scenes"][n - 1])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = load_still(src)  # exactly 1440x2560 whatever came back
    im.save(dst, "JPEG", quality=92)
    return dst


def thumb(ep: dict, scene: int = 1) -> str:
    out = os.path.join(ROOT, "output", f"{ep['id']}_{ep['slug']}_tn.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(os.path.join(ROOT, ep["scenes"][scene - 1])).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)
    # darken the lower band so the words always read, without a second colour
    band = Image.new("L", im.size, 0)
    bd = ImageDraw.Draw(band)
    for y in range(1100, 1920):
        bd.line((0, y, 1080, y), fill=int(min(200, (y - 1100) * 0.45)))
    im = Image.composite(Image.new("RGB", im.size, INK), im, band.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    text = ep["thumbnail_text"]
    font_path = os.path.join(ROOT, "assets", "fonts", "Alexandria-ExtraBold.ttf")
    size = 150
    while size > 70:
        f = ImageFont.truetype(font_path, size)
        if d.textlength(text, font=f, direction="rtl") <= 900:
            break
        size -= 6
    cy = 1420
    d.text((540 + 4, cy + 4), text, font=f, fill=(0, 0, 0), anchor="mm", direction="rtl")
    d.text((540, cy), text, font=f, fill=CREAM, anchor="mm", direction="rtl")
    w = d.textlength(text, font=f, direction="rtl")
    y = cy + size * 0.62
    d.line((540 - w / 2, y, 540 + w / 2, y), fill=CREAM, width=3)
    d.ellipse((540 - 9, y - 9, 540 + 9, y + 9), fill=ORANGE)   # the one orange point
    im.save(out, "PNG")
    return out


def check(ep: dict) -> list[str]:
    errs = []
    for p in ep["scenes"]:
        a = os.path.join(ROOT, p)
        if not os.path.exists(a):
            errs.append(f"missing {p}")
        elif Image.open(a).size != (1440, 2560):
            errs.append(f"{p} is {Image.open(a).size}, not 1440x2560")
    tn = os.path.join(ROOT, "output", f"{ep['id']}_{ep['slug']}_tn.png")
    if not os.path.exists(tn):
        errs.append("missing thumbnail")
    elif Image.open(tn).size != (1080, 1920):
        errs.append("thumbnail is not 1080x1920")
    return errs


def main() -> int:
    cmd, path = sys.argv[1], sys.argv[2]
    ep = load_ep(path)
    if cmd == "prompts":
        print(json.dumps({"model": MODEL, "params": PARAMS, "reference_image": CAST_REF, "prompts": prompts(ep)}, ensure_ascii=False, indent=2))
    elif cmd == "ingest":
        print(ingest(ep, int(sys.argv[3]), sys.argv[4]))
    elif cmd == "thumb":
        print(thumb(ep, int(sys.argv[3]) if len(sys.argv) > 3 else 1))
    elif cmd == "check":
        errs = check(ep)
        print("\n".join(errs) or "ok")
        return 1 if errs else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
