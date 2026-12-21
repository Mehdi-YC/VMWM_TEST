#!/usr/bin/env python3
"""Build the THE theme wallpaper: real misty-forest photo (Fanal, Madeira,
Wikimedia Commons, CC BY-SA 4.0, see SOURCES.md) + original vector overlays
(THE wordmark, Tux/Linux penguin, Wukong/Zed/Yasuo/Akali emblems). No people.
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

    # THE title (gold gradient via mask)
    draw.text((78, 88), "THE", font=serif, fill=(0, 0, 0, 160))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((74, 84), "THE", font=serif, fill=255)
    tg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tp = tg.load()
    for y in range(60, 300):
        f = max(0, min(1, (y - 84) / 190))
        col = (int(255 - 15 * f), int(225 - 45 * f), int(160 - 70 * f), 255)
        for x in range(60, 470):
            tp[x, y] = col
    img.paste(tg, (0, 0), mask)
    draw = ImageDraw.Draw(img, "RGBA")

    def diamond(cx, cy, r, fill=None, outline=None, w=2):
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        if fill is not None:
            draw.polygon(pts, fill=fill)
        if outline is not None:
            draw.line(pts + [pts[0]], fill=outline, width=w)

    def spaced(x, y, text, fnt, fill, gap=3):
        cx = x
        for ch in text:
            draw.text((cx, y), ch, font=fnt, fill=fill)
            cx += draw.textlength(ch, font=fnt) + gap

    spaced(82, 292, "LEAGUE OF LEGENDS × LINUX", sans_b, PARCH, 3)
    draw.line([(82, 324), (520, 324)], fill=(240, 179, 91, 180), width=2)
    cx, cy = 82, 340
    for name, col in [("WUKONG", GOLD), ("ZED", RED), ("YASUO", TEAL), ("AKALI", GREEN)]:
        draw.text((cx, cy), name, font=mono, fill=col)
        cx += draw.textlength(name, font=mono) + 8
        draw.text((cx, cy), "◆", font=mono, fill=(243, 230, 200, 140))
        cx += draw.textlength("◆", font=mono) + 8

    # Tux penguin (Linux), original vector drawing
    tx, ty, tw, th = 470, 120, 92, 112
    draw.ellipse([tx + 8, ty + 10, tx + tw - 8, ty + th], fill=(10, 12, 18, 245), outline=(240, 179, 91, 210), width=2)
    draw.ellipse([tx + 22, ty + 42, tx + tw - 22, ty + th - 8], fill=(243, 230, 200, 245))
    draw.ellipse([tx - 8, ty + 40, tx + 18, ty + 92], fill=(10, 12, 18, 245))
    draw.ellipse([tx + tw - 18, ty + 40, tx + tw + 8, ty + 92], fill=(10, 12, 18, 245))
    draw.ellipse([tx + 27, ty + 22, tx + 41, ty + 36], fill=(255, 255, 255, 255))
    draw.ellipse([tx + 51, ty + 22, tx + 65, ty + 36], fill=(255, 255, 255, 255))
    draw.ellipse([tx + 32, ty + 26, tx + 38, ty + 33], fill=(8, 10, 16, 255))
    draw.ellipse([tx + 54, ty + 26, tx + 60, ty + 33], fill=(8, 10, 16, 255))
    draw.polygon([(tx + 39, ty + 36), (tx + 53, ty + 36), (tx + 46, ty + 47)], fill=(240, 179, 91, 255))
    draw.ellipse([tx + 14, ty + th - 8, tx + 42, ty + th + 6], fill=(240, 179, 91, 255))
    draw.ellipse([tx + 50, ty + th - 8, tx + 78, ty + th + 6], fill=(240, 179, 91, 255))
    draw.text((tx + 8, ty + th + 12), "LINUX", font=mono_s, fill=(243, 230, 200, 220))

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

    def badge(cx, cy, color, sym, name):
        r = 44
        diamond(cx, cy, r + 10, fill=(7, 10, 20, 170))
        diamond(cx, cy, r + 10, outline=color[:3] + (230,), w=2)
        sym(cx, cy, color)
        tw_ = draw.textlength(name, font=mono)
        draw.text((cx - tw_ / 2, cy + r + 18), name, font=mono, fill=color)

    bx, by = 112, 690
    for name, col, sym in [("WUKONG", GOLD, sym_wukong), ("ZED", RED, sym_zed),
                           ("YASUO", TEAL, sym_yasuo), ("AKALI", GREEN, sym_akali)]:
        badge(bx, by, col, sym, name)
        bx += 128

    tag = "◆ THE // Hyprland · Linux · League"
    tw_ = draw.textlength(tag, font=mono_s)
    draw.text((W - 30 - tw_, H - 34), tag, font=mono_s, fill=(243, 230, 200, 170))

    img.convert("RGB").save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    make()
