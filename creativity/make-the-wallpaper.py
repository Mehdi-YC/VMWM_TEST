#!/usr/bin/env python3
"""Build the THE theme wallpaper: real misty-forest photo (Fanal, Madeira,
Wikimedia Commons, CC BY-SA 4.0, see SOURCES.md) + original vector overlays
(arcane rings + Wukong/Zed/Yasuo/Akali diamond emblems, no text/logo). No people.
Run: python3 creativity/make-the-wallpaper.py
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
THEME = ROOT / "themes" / "the"
SRC = THEME / "source.jpg"
OUT = THEME / "wallpaper.png"
W, H = 1280, 800


def font(pattern, size):
    try:
        p = subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def make():
    im = Image.open(SRC).convert("RGB")
    w, h = im.size
    nh = int(w / 1.6)
    y0 = (h - nh) // 2
    im = im.crop((0, y0, w, y0 + nh)).resize((W, H), Image.Resampling.LANCZOS)
    navy = Image.new("RGB", (W, H), (7, 10, 20))
    im = Image.blend(im, navy, 0.48)
    # darken more on the left (text side) and at the edges
    grad = Image.new("L", (W, H), 0)
    gp = grad.load()
    for x in range(W):
        for y in range(H):
            a = 190 - int(120 * x / W) + int(60 * abs(y - H * 0.45) / (H * 0.55))
            gp[x, y] = max(0, min(255, a))
    dark = Image.new("RGBA", (W, H), (4, 7, 15, 255))
    im = Image.composite(dark, im.convert("RGBA"), grad.point(lambda a: a * 0.78)).convert("RGB")
    img = im.convert("RGBA")

    def radial(cx, cy, r, color):
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(t).ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
        return t.filter(ImageFilter.GaussianBlur(r * 0.45))

    for cx, cy, r, col in [(210, 230, 260, (240, 179, 91, 70)), (90, 700, 220, (224, 69, 90, 60)),
                           (1180, 640, 260, (95, 208, 201, 55)), (1050, 120, 190, (126, 242, 154, 38))]:
        img.alpha_composite(radial(cx, cy, r, col))

    GOLD, RED, TEAL, GREEN = (240, 179, 91, 255), (224, 69, 90, 255), (95, 208, 201, 255), (126, 242, 154, 255)
    PARCH = (243, 230, 200, 235)
    serif = font("DejaVu Serif:bold", 168)
    sans_b = font("DejaVu Sans:bold", 18)
    mono = font("DejaVu Sans Mono:bold", 15)
    mono_s = font("DejaVu Sans Mono", 12)

    draw = ImageDraw.Draw(img, "RGBA")

    # subtle arcane summoner rings (original, fantasy-tech, no religious shapes)
    rcx, rcy = 1010, 430
    for r, a, wd in [(300, 34, 2), (255, 26, 1), (210, 44, 2), (160, 22, 1)]:
        draw.ellipse([rcx - r, rcy - r, rcx + r, rcy + r], outline=(240, 179, 91, a), width=wd)
    for k in range(12):
        ang = k * math.pi / 6
        draw.line([(rcx + math.cos(ang) * 255, rcy + math.sin(ang) * 255),
                   (rcx + math.cos(ang) * 300, rcy + math.sin(ang) * 300)], fill=(240, 179, 91, 50), width=2)
        dx = rcx + math.cos(ang + math.pi / 12) * 300
        dy = rcy + math.sin(ang + math.pi / 12) * 300
        draw.polygon([(dx, dy - 6), (dx + 6, dy), (dx, dy + 6), (dx - 6, dy)], outline=(95, 208, 201, 80))

    def diamond(cx, cy, r, fill=None, outline=None, w=2):
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        if fill is not None:
            draw.polygon(pts, fill=fill)
        if outline is not None:
            draw.line(pts + [pts[0]], fill=outline, width=w)

    def sym_wukong(cx, cy, col):
        draw.line([(cx - 22, cy + 20), (cx + 22, cy - 20)], fill=col, width=7)
        draw.line([(cx - 24, cy + 22), (cx - 16, cy + 14)], fill=(243, 230, 200, 255), width=7)
        draw.line([(cx + 16, cy - 14), (cx + 24, cy - 22)], fill=(243, 230, 200, 255), width=7)
        for ox, oy, rr in [(-16, -10, 9), (-7, -15, 7), (4, 15, 9)]:
            draw.arc([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], 180, 360, fill=(255, 220, 150, 230), width=2)

    def sym_zed(cx, cy, col):
        for k in range(3):
            a = k * 2 * math.pi / 3 - math.pi / 2
            p1 = (cx + math.cos(a) * 24, cy + math.sin(a) * 24)
            p2 = (cx + math.cos(a + 0.42) * 9, cy + math.sin(a + 0.42) * 9)
            p3 = (cx + math.cos(a - 0.42) * 9, cy + math.sin(a - 0.42) * 9)
            draw.polygon([p1, p2, p3], fill=col)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(7, 10, 20, 255), outline=col, width=2)

    def sym_yasuo(cx, cy, col):
        draw.line([(cx - 24, cy + 22), (cx + 20, cy - 22)], fill=col, width=4)
        draw.line([(cx - 15, cy + 16), (cx - 22, cy + 24)], fill=(243, 230, 200, 255), width=5)
        draw.line([(cx - 27, cy + 12), (cx - 10, cy + 29)], fill=(243, 230, 200, 255), width=3)
        for rr in (14, 22):
            draw.arc([cx - rr + 6, cy - rr - 4, cx + rr + 6, cy + rr - 4], 300, 120, fill=col[:3] + (220,), width=2)

    def sym_akali(cx, cy, col):
        draw.arc([cx - 10, cy - 26, cx + 26, cy + 14], 270, 60, fill=col, width=5)
        draw.line([(cx - 2, cy + 2), (cx - 22, cy + 26)], fill=(243, 230, 200, 235), width=4)
        draw.polygon([(cx + 10, cy + 4), (cx + 26, cy + 14), (cx + 12, cy + 20), (cx + 6, cy + 10)], fill=col)
        for ox, oy, rr in [(22, -14, 2), (26, -4, 1.5), (18, -22, 1.5)]:
            draw.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=col)

    def badge(cx, cy, color, sym):
        r = 48
        diamond(cx, cy, r + 10, fill=(7, 10, 20, 170))
        diamond(cx, cy, r + 10, outline=color[:3] + (230,), w=2)
        sym(cx, cy, color)

    bx, by = 108, 704
    for col, sym in [(GOLD, sym_wukong), (RED, sym_zed), (TEAL, sym_yasuo), (GREEN, sym_akali)]:
        badge(bx, by, col, sym)
        bx += 118

    img.convert("RGB").save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    make()
