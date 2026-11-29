"""Builds the images in ../img for the home page.

Recenter's App Store screenshot goes in the same iPhone frame the Likealog site uses
(~/Projects/likealog/design/site/phone-frame.webp). Likealog's framed shot and icon come from
the Likealog site. Kyrtn's photo comes from the Kyrtn repo (~/Desktop/kyrtn/public/marketing).

Usage: python3 tools/make_images.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HOME = Path.home()
OUT = Path(__file__).resolve().parent.parent / "img"
FRAME = HOME / "Projects/likealog/design/site/phone-frame.webp"
LIKEALOG = HOME / "Projects/likealog/site/img"
RECENTER = HOME / "Recenter-neon"
KYRTN = HOME / "Desktop/kyrtn/public/marketing"
WIDTH = 560

def framed(shot_path, out_name):
    frame = Image.open(FRAME).convert("RGBA"); W, H = frame.size
    alpha = frame.getchannel("A").point(lambda a: 255 if a < 128 else 0)
    ImageDraw.floodfill(alpha, (W // 2, H // 2), 128)
    screen = alpha.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
    x0, y0, x1, y1 = screen.getbbox(); sw, sh = x1 - x0, y1 - y0
    shot = Image.open(shot_path).convert("RGBA")
    k = max(sw / shot.width, sh / shot.height)
    shot = shot.resize((round(shot.width * k), round(shot.height * k)), Image.LANCZOS)
    l, t = (shot.width - sw) // 2, (shot.height - sh) // 2
    shot = shot.crop((l, t, l + sw, t + sh))
    layer = Image.new("RGBA", (W, H)); layer.paste(shot, (x0, y0))
    canvas = Image.new("RGBA", (W, H)); canvas.paste(layer, (0, 0), screen)
    out = Image.alpha_composite(canvas, frame).resize((WIDTH, round(H * WIDTH / W)), Image.LANCZOS)
    out.save(OUT / out_name, quality=85, method=6); print("wrote", out_name, out.size)

def icon(src, out_name, size=256):
    Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS).save(OUT / out_name, optimize=True); print("wrote", out_name)

framed(RECENTER / "store-assets/screenshots/02-water.png", "recenter-shot.webp")
icon(RECENTER / "recenter-icon.png", "recenter-icon.png")
icon(LIKEALOG / "icon-256.png", "likealog-icon.png")
Image.open(LIKEALOG / "framed-5-night.webp").save(OUT / "likealog-shot.webp", quality=85, method=6); print("wrote likealog-shot.webp")
k = Image.open(KYRTN / "kyrtn-phone.jpg").convert("RGB")
k.resize((720, round(k.height * 720 / k.width)), Image.LANCZOS).save(OUT / "kyrtn-shot.webp", quality=82, method=6); print("wrote kyrtn-shot.webp")
