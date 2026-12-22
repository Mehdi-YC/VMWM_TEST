#!/usr/bin/env python3
"""Generate the black & white tree lab wallpaper.

Run from the lab: python3 scripts/make-wallpapers.py
Outputs: shared/wallpapers/bw-tree.png

`shared/wallpapers/nature.png` is a real Wikimedia Commons photograph (see
creativity/SOURCES.md); it is intentionally NOT generated or overwritten here.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

LAB = Path(__file__).resolve().parent.parent
OUT = LAB / "shared" / "wallpapers"
W, H = 1280, 800


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, stops):
    """stops: list of (pos 0..1, (r,g,b)) -> RGB image"""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                c = lerp(c0, c1, (t - p0) / max(1e-6, p1 - p0))
                break
        else:
            c = stops[-1][1]
        for x in range(w):
            px[x, y] = c
    return img


def make_nature():
    # Legacy procedural generator kept for reference only; never called because
    # nature.png is the downloaded Moraine Lake photo.
    random.seed(7)
    horizon = 470
    img = vertical_gradient(
        (W, H),
        [
            (0.00, (8, 20, 42)),
            (0.22, (18, 46, 78)),
            (0.42, (52, 104, 134)),
            (0.53, (156, 150, 132)),
            (0.585, (232, 168, 112)),
            (0.60, (28, 62, 82)),
            (0.75, (14, 40, 62)),
            (1.00, (5, 13, 24)),
        ],
    ).convert("RGBA")

    draw = ImageDraw.Draw(img, "RGBA")

    # glow around low sun
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    sun = (905, 424)
    for r, a in [(230, 26), (160, 40), (100, 60), (56, 110)]:
        gd.ellipse([sun[0] - r, sun[1] - r * 0.72, sun[0] + r, sun[1] + r * 0.72],
                   fill=(255, 196, 132, a))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(glow)
    draw.ellipse([sun[0] - 30, sun[1] - 24, sun[0] + 30, sun[1] + 24], fill=(255, 226, 188, 235))

    # faint stars top
    for _ in range(90):
        x, y = random.uniform(0, W), random.uniform(0, 250)
        a = int(random.uniform(30, 120) * (1 - y / 260))
        draw.point((x, y), fill=(220, 235, 255, a))

    # far mountain ridges (behind horizon)
    def ridge(base_y, amp, seed, color, alpha=255):
        pts = [(0, H)]
        r = random.Random(seed)
        phase = r.uniform(0, 6)
        for x in range(0, W + 8, 8):
            y = base_y - amp * (
                0.55 * math.sin(x / 190.0 + phase)
                + 0.30 * math.sin(x / 77.0 + phase * 2.1)
                + 0.15 * math.sin(x / 31.0 + phase * 0.7)
            ) - r.uniform(-3, 3)
            pts.append((x, y))
        pts.append((W, H))
        draw.polygon(pts, fill=color + (alpha,))

    ridge(452, 70, 3, (86, 122, 148))
    ridge(470, 52, 11, (52, 86, 112))
    # mist band above the lake
    mist = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    md.rectangle([0, horizon - 26, W, horizon + 22], fill=(196, 214, 222, 70))
    mist = mist.filter(ImageFilter.GaussianBlur(22))
    img.alpha_composite(mist)

    draw = ImageDraw.Draw(img, "RGBA")

    # lake surface subtle horizontal streaks
    for _ in range(140):
        y = random.uniform(horizon + 6, H - 30)
        x = random.uniform(-30, W - 30)
        ln = random.uniform(30, 150) * (0.4 + (y - horizon) / (H - horizon))
        a = int(random.uniform(10, 42) * (1 - (y - horizon) / (H - horizon) * 0.6))
        draw.line([(x, y), (x + ln, y)], fill=(190, 214, 224, a), width=random.choice([1, 1, 2]))
    # sun reflection column
    for i in range(26):
        y = horizon + 8 + i * 11
        half = max(8, 46 - i * 1.3)
        a = max(8, 70 - i * 2)
        draw.line([(sun[0] - half, y), (sun[0] + half, y)], fill=(255, 204, 150, a), width=2)

    # left foreground shore with pines
    shore = [(0, 520), (0, H), (420, H), (360, 660), (250, 590), (120, 548)]
    draw.polygon(shore, fill=(6, 18, 28, 255))

    def pine(x, base_y, h, color=(5, 15, 23, 255)):
        tiers = 5
        top = base_y - h
        draw.rectangle([x - 2, base_y - h * 0.14, x + 2, base_y], fill=color)
        for t in range(tiers):
            ty = top + h * 0.72 * t / tiers
            y0 = ty
            y1 = top + h * 0.72 * (t + 1.35) / tiers
            half = h * (0.07 + 0.115 * (t + 1))
            draw.polygon([(x, y0), (x - half, y1), (x + half, y1)], fill=color)

    for x, by, h in [(40, 560, 170), (95, 585, 220), (155, 610, 190), (225, 650, 240),
                     (300, 690, 210), (365, 720, 160), (20, 640, 250)]:
        pine(x, by, h)

    # right foreground shore with pines
    shore_r = [(W, 560), (W, H), (1030, H), (1085, 690), (1150, 625), (1220, 585)]
    draw.polygon(shore_r, fill=(5, 15, 23, 255))
    for x, by, h in [(1258, 610, 230), (1205, 640, 190), (1150, 680, 210), (1090, 720, 170),
                     (1050, 750, 130)]:
        pine(x, by, h)

    # low fog layers over water
    fog = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fog)
    fd.ellipse([-200, horizon - 55, 620, horizon + 20], fill=(200, 220, 228, 48))
    fd.ellipse([560, horizon - 40, 1500, horizon + 34], fill=(200, 220, 228, 42))
    fog = fog.filter(ImageFilter.GaussianBlur(26))
    img.alpha_composite(fog)

    # soft vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -220, W + 260, H + 240], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img = Image.composite(img, dark, vig).convert("RGB")
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / "nature.png", optimize=True)


def make_bw_tree():
    random.seed(21)
    # pale overcast sky
    img = vertical_gradient(
        (W, H),
        [
            (0.0, (238, 238, 235)),
            (0.55, (206, 206, 202)),
            (0.78, (176, 176, 172)),
            (1.0, (118, 118, 115)),
        ],
    ).convert("RGBA")

    # soft cloud streaks
    clouds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    for _ in range(26):
        x, y = random.uniform(-100, W), random.uniform(60, 430)
        w, h = random.uniform(180, 420), random.uniform(24, 60)
        v = random.randint(225, 250)
        cd.ellipse([x, y, x + w, y + h], fill=(v, v, v, random.randint(18, 46)))
    clouds = clouds.filter(ImageFilter.GaussianBlur(26))
    img.alpha_composite(clouds)

    draw = ImageDraw.Draw(img, "RGBA")

    # rolling hill
    hill_pts = [(0, H)]
    for x in range(0, W + 8, 8):
        y = 655 - 38 * math.sin(x / 420.0 + 0.4) - 16 * math.sin(x / 130.0) - 60 * (x / W) ** 2
        hill_pts.append((x, y))
    hill_pts.append((W, H))
    draw.polygon(hill_pts, fill=(22, 22, 22, 255))

    # a few grass strokes on the hill
    for _ in range(380):
        x = random.uniform(0, W)
        y = 655 - 38 * math.sin(x / 420.0 + 0.4) - 16 * math.sin(x / 130.0) - 60 * (x / W) ** 2
        y += random.uniform(0, 26)
        ln = random.uniform(4, 14)
        ang = random.uniform(-0.7, 0.7)
        draw.line([(x, y), (x + math.sin(ang) * ln, y - math.cos(ang) * ln)],
                  fill=(22, 22, 22, random.randint(90, 200)), width=1)

    # lone bare tree (recursive branching)
    def branch(x, y, angle, length, width, depth):
        if depth <= 0 or length < 5:
            return
        x2 = x + math.sin(angle) * length
        y2 = y - math.cos(angle) * length
        draw.line([(x, y), (x2, y2)], fill=(16, 16, 16, 255), width=max(1, int(round(width))))
        n = 2 if depth > 1 else random.choice([2, 2, 3])
        for i in range(n):
            spread = random.uniform(0.28, 0.62)
            side = -1 if i == 0 else 1
            if n == 3 and i == 2:
                new_angle = angle + random.uniform(-0.16, 0.16)
                new_len = length * random.uniform(0.62, 0.72)
            else:
                new_angle = angle + side * spread + random.uniform(-0.1, 0.1)
                new_len = length * random.uniform(0.64, 0.8)
            # bias branches slightly upward / outward naturally
            new_angle = max(-1.45, min(1.45, new_angle))
            branch(x2, y2, new_angle, new_len, max(1.0, width * 0.68), depth - 1)

    root_x, root_y = 410, 632
    # trunk flaring into roots
    draw.polygon([(root_x - 30, root_y + 26), (root_x - 12, root_y - 130),
                  (root_x + 12, root_y - 130), (root_x + 34, root_y + 26)], fill=(16, 16, 16, 255))
    branch(root_x, root_y - 120, -0.05, 110, 15, 8)
    branch(root_x - 4, root_y - 60, -0.55, 92, 9, 7)
    branch(root_x + 4, root_y - 70, 0.6, 84, 8, 7)

    # a few tiny birds
    for bx, by, s in [(820, 190, 9), (860, 172, 7), (1040, 250, 8)]:
        draw.line([(bx - s, by), (bx, by - s * 0.55), (bx + s, by)], fill=(70, 70, 70, 190), width=2)

    # convert to grayscale + subtle grain + vignette
    gray = img.convert("L")
    px = gray.load()
    for _ in range(160000):
        x, y = random.randrange(W), random.randrange(H)
        v = px[x, y] + random.randint(-9, 9)
        px[x, y] = max(0, min(255, v))
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220, -180, W + 220, H + 200], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(170))
    dark = Image.new("L", (W, H), 70)
    gray = Image.composite(gray, dark, vig)
    gray.save(OUT / "bw-tree.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make_bw_tree()
    print("wallpaper written to", OUT / "bw-tree.png")
