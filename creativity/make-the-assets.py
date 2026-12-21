#!/usr/bin/env python3
"""Generate THE theme Wukong staff ornament assets (original vector art).

Outputs:
  themes/the/assets/wukong-staff.png       wide golden staff ornament (lockscreen sticker)
  themes/the/assets/wukong-staff-icon.png  square staff + cloud icon (Noctalia bar widget)
No people, no external images; run: python3 creativity/make-the-assets.py
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "themes" / "the" / "assets"

GOLD = (240, 179, 91)
GOLD_L = (255, 226, 150)
GOLD_D = (150, 96, 32)
RED = (224, 69, 90)
RED_D = (120, 28, 44)
PALE = (255, 240, 205)


def cloud(d: ImageDraw.ImageDraw, cx, cy, s, col, width=2):
    # little stylised cloud swirl (ruyi cloud motif)
    d.arc([cx - s, cy - s * 0.55, cx + s * 0.2, cy + s * 0.55], 150, 350, fill=col, width=width)
    d.arc([cx - s * 0.15, cy - s * 0.8, cx + s, cy + s * 0.35], 200, 30, fill=col, width=width)
    d.arc([cx + s * 0.25, cy - s * 0.25, cx + s * 1.2, cy + s * 0.75], 200, 20, fill=col, width=width)


def glow_layer(size, draw_fn, blur=8):
    g = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(g, "RGBA"))
    return g.filter(ImageFilter.GaussianBlur(blur))


def make_wide():
    W, H = 520, 56
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def glow(d):
        d.rounded_rectangle([34, 20, W - 34, 36], radius=8, fill=GOLD + (150,))

    img.alpha_composite(glow_layer((W, H), glow, 7))
    d = ImageDraw.Draw(img, "RGBA")
    # staff shaft: gold cylinder shading (3 horizontal bands)
    x0, x1, cy = 36, W - 36, 28
    d.rounded_rectangle([x0, cy - 8, x1, cy + 8], radius=8, fill=GOLD + (255,))
    d.rectangle([x0 + 8, cy - 8, x1 - 8, cy - 4], fill=GOLD_L + (255,))
    d.rectangle([x0 + 8, cy + 4, x1 - 8, cy + 8], fill=GOLD_D + (255,))
    # engraved crimson bands at both ends and middle
    for bx in [x0 + 10, x0 + 34, W // 2 - 10, x1 - 46, x1 - 22]:
        d.rounded_rectangle([bx, cy - 10, bx + 12, cy + 10], radius=4, fill=RED + (255,))
        d.line([(bx + 3, cy - 8), (bx + 3, cy + 8)], fill=GOLD_L + (255,), width=2)
        d.line([(bx + 9, cy - 8), (bx + 9, cy + 8)], fill=RED_D + (255,), width=2)
    # end caps with cloud finials
    for ex in (x0, x1):
        d.ellipse([ex - 12, cy - 14, ex + 12, cy + 14], fill=GOLD_L + (255,), outline=GOLD_D + (255,), width=2)
        d.ellipse([ex - 5, cy - 7, ex + 5, cy + 7], fill=RED + (255,), outline=GOLD + (255,), width=2)
    # ruyi cloud engravings along the shaft
    for i, cx in enumerate(range(110, W - 80, 74)):
        col = PALE + (220,) if i % 2 == 0 else GOLD_L + (230,)
        cloud(d, cx, cy - 1, 9, col, 2)
    # small sparks
    for sx, sy in [(70, 12), (W - 80, 44), (W // 2, 10), (W // 2 + 40, 46)]:
        d.polygon([(sx, sy - 5), (sx + 2, sy), (sx, sy + 5), (sx - 2, sy)], fill=PALE + (220,))
    img.save(OUT / "wukong-staff.png", optimize=True)


def make_icon():
    S = 96
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    def glow(d):
        d.line([(18, S - 18), (S - 18, 18)], fill=GOLD + (160,), width=16)

    img.alpha_composite(glow_layer((S, S), glow, 6))
    d = ImageDraw.Draw(img, "RGBA")
    # diagonal golden staff
    d.line([(16, S - 16), (S - 16, 16)], fill=GOLD + (255,), width=8)
    d.line([(18, S - 18), (S - 18, 18)], fill=GOLD_L + (255,), width=2)
    d.line([(14, S - 14), (S - 14, 14)], fill=GOLD_D + (255,), width=2)
    # crimson engraved bands
    for t in (0.2, 0.5, 0.8):
        cx = 16 + (S - 32) * t
        cy = S - 16 - (S - 32) * t
        d.line([(cx - 7, cy - 7), (cx + 7, cy + 7)], fill=RED + (255,), width=5)
        d.line([(cx - 7, cy - 7), (cx + 7, cy + 7)], fill=GOLD_L + (255,), width=1)
    # end caps
    for cx, cy in [(16, S - 16), (S - 16, 16)]:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=GOLD_L + (255,), outline=GOLD_D + (255,), width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED + (255,))
    # ruyi cloud behind the staff
    cloud(d, 61, 44, 13, PALE + (205,), 2)
    cloud(d, 38, 60, 9, GOLD_L + (200,), 2)
    img.save(OUT / "wukong-staff-icon.png", optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    make_wide()
    make_icon()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
