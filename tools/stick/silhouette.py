"""Turn a black-on-white AI silhouette into the channel's glowing look.
usage: python3 silhouette.py in.png out.png [W H]"""
import sys
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageChops
src, out = sys.argv[1], sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (2560, 1440)
g = ImageOps.grayscale(Image.open(src))
mask = g.point(lambda v: 255 if v < 128 else 0).filter(ImageFilter.MedianFilter(5))  # silhouette = white
bbox = mask.getbbox(); mask = mask.crop(bbox)
s = min(W*0.8/mask.width, H*0.78/mask.height); mask = mask.resize((int(mask.width*s), int(mask.height*s)), Image.LANCZOS)
full = Image.new("L", (W, H), 0); full.paste(mask, ((W-mask.width)//2, int(H*0.9)-mask.height))
# background: navy radial + faint grid + floor glow
bg = Image.new("RGB", (W, H), (8, 12, 17)); d = ImageDraw.Draw(bg)
rad = Image.new("L", (W, H), 0); ImageDraw.Draw(rad).ellipse((-W*0.1, -H*0.5, W*1.1, H*1.1), fill=255)
bg = Image.composite(Image.new("RGB", (W, H), (16, 30, 50)), bg, rad.filter(ImageFilter.GaussianBlur(W//6)))
grid = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(grid)
for x in range(0, W, W//12): gd.line((x, 0, x, H), fill=14, width=2)
for y in range(0, H, W//12): gd.line((0, y, W, y), fill=14, width=2)
bg = Image.composite(Image.new("RGB", (W, H), (120, 160, 210)), bg, grid)
glow = full.filter(ImageFilter.GaussianBlur(W//120)).point(lambda v: int(v*0.85))
bg = Image.composite(Image.new("RGB", (W, H), (200, 215, 235)), bg, glow)
bg = Image.composite(Image.new("RGB", (W, H), (243, 238, 230)), bg, full)
bg.save(out)
