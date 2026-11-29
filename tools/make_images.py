"""Builds the images in ../img for the home page.

All three apps go in the same iPhone frame the Likealog site uses
(~/Projects/likealog/design/site/phone-frame.webp): Likealog's App Store shot 4-done.png, Recenter's
App Store shot 02-water.png, and a screenshot of Kyrtn's demo program (run tools/shoot-kyrtn.mjs first).

Usage: python3 tools/make_images.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HOME = Path.home()
OUT = Path(__file__).resolve().parent.parent / "img"
FRAME = HOME / "Projects/likealog/design/site/phone-frame.webp"
LIKEALOG = Path(__file__).resolve().parent.parent / "likealog/img"
RECENTER = HOME / "Recenter-neon"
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

def kyrtn_screen():
    """tools/shots/kyrtn-program.png (from tools/shoot-kyrtn.mjs) with room for the status bar on top."""
    shot = Image.open(Path(__file__).resolve().parent / "shots/kyrtn-program.png").convert("RGB")
    top = 150                                                   # 50pt of the program's own background
    canvas = Image.new("RGB", shot.size, shot.getpixel((4, 4)))
    canvas.paste(shot.crop((0, 0, shot.width, shot.height - top)), (0, top))
    out = Path(__file__).resolve().parent / "shots/kyrtn-screen.png"; canvas.save(out); return out

# every app on the same phone
framed(HOME / "Projects/likealog/design/app-store/4-done.png", "likealog-shot.webp")
framed(kyrtn_screen(), "kyrtn-shot.webp")
framed(RECENTER / "store-assets/screenshots/02-water.png", "recenter-shot.webp")
icon(RECENTER / "recenter-icon.png", "recenter-icon.png")
icon(LIKEALOG / "icon-256.png", "likealog-icon.png")
