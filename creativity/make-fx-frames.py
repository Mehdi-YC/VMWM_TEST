#!/usr/bin/env python3
"""Generate THE theme's window open/close smoke + shuriken burst frames.

Output: creativity/themes/the/fx/frame_00.ans .. frame_09.ans
Each frame is 24 lines x 72 terminal cells (upper/lower half-block pixels =
72x48 pixel canvas) of truecolor ANSI for the transparent foot overlay.

Runtime guest deps: bash + foot only (both in the base image, no packages).
Run: python3 creativity/make-fx-frames.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "themes" / "the" / "fx"
COLS, ROWS = 72, 24          # terminal cells for the burst
PW, PH = COLS, ROWS * 2      # pixel canvas (72 x 48)
FRAMES = 10

PALETTE = [
    (126, 242, 154),   # Akali green
    (95, 208, 201),    # Yasuo teal
    (170, 120, 255),   # shroud violet
    (224, 69, 90),     # Zed crimson
    (240, 179, 91),    # Wukong gold
]


def render_frame(t_index: int, kind: str = "open"):
    t = t_index / (FRAMES - 1)
    rng = random.Random(777 + t_index * 13 + (100 if kind == "close" else 0))
    cx, cy = PW / 2, PH / 2
    # moving metaball puffs
    puffs = []
    n = 11
    for i in range(n):
        ang = (i / n) * math.tau + rng.uniform(-0.25, 0.25)
        speed = rng.uniform(0.55, 1.25)
        ease = 1 - (1 - t) ** 2.2
        if kind == "close":
            # collapse inward then drift up as smoke
            dist = (1 - ease) * 15.0 + ease * 4.0
            drift = -ease * 6.0
        else:
            dist = ease * 15.0 * speed
            drift = -ease * 5.0 * speed
        px = cx + math.cos(ang) * dist
        py = cy + math.sin(ang) * dist * 0.72 + drift
        # swirl
        swirl = math.sin(t * math.pi + i) * 2.2
        px += math.cos(ang + math.pi / 2) * swirl
        py += math.sin(ang + math.pi / 2) * swirl
        rad = (3.2 + 3.8 * ease) * rng.uniform(0.8, 1.25) + (1.5 if kind == "open" else 1.0)
        fade = (1 - t) ** 0.85
        color = PALETTE[(i + (1 if kind == "close" else 0)) % len(PALETTE)]
        puffs.append((px, py, rad, fade, color))

    grid = [[None] * PW for _ in range(PH)]
    for y in range(PH):
        for x in range(PW):
            dens = 0.0
            best_d = 0.0
            best_col = PALETTE[0]
            for px, py, rad, fade, col in puffs:
                dx = x - px
                dy = (y - py) * 1.25
                # curl turbulence makes wisps instead of a round blob
                dx += math.sin(y * 0.55 + t_index * 0.9 + px) * 1.8
                dy += math.cos(x * 0.47 - t_index * 0.7 + py) * 1.2
                d2 = dx * dx + dy * dy
                if d2 > rad * rad * 5:
                    continue
                d = math.exp(-d2 / (2 * rad * rad * 0.82)) * fade
                dens += d
                if d > best_d:
                    best_d = d
                    best_col = col
            if dens < 0.075:
                continue
            # ragged smoke modulation (ridged noise) so edges break into wisps
            wisp = (math.sin(x * 1.9 + y * 0.7 + t_index * 1.7 + math.sin(y * 0.5) * 1.5)
                    + math.sin(x * 0.6 - y * 2.1 + t_index) * 0.7) * 0.5
            dens += wisp * 0.11
            if dens < 0.11:
                continue
            # two-tone shroud: Akali green <-> Zed violet/crimson depending on angle
            ang = math.atan2(y - cy, x - cx)
            mix = 0.5 + 0.5 * math.sin(ang + 0.5 + t * 1.1 + math.sin(t_index * 0.8) * 0.3)
            if mix < 0.5:
                f = mix * 2.0
                r = 126 + (170 - 126) * f; g = 242 + (120 - 242) * f; b = 154 + (255 - 154) * f
            else:
                f = (mix - 0.5) * 2.0
                r = 170 + (224 - 170) * f; g = 120 + (69 - 120) * f; b = 255 + (90 - 255) * f
            # dark smoky body, brighter ridges, fade with time
            lum = min(1.12, 0.26 + dens * 1.05) * (0.62 + 0.38 * (1 - t))
            grid[y][x] = (int(min(255, r * lum)), int(min(255, g * lum)), int(min(255, b * lum)))

    # spinning shuriken (Zed) flying up-right, sits above smoke
    if t_index <= 6:
        st = t_index / 6.0
        sx = cx + 4 + st * 16
        sy = cy - 2 - st * 11
        rot = st * math.pi * 1.6
        srad = 7.4 * (1 - 0.22 * st)
        bright = int(255 * (1 - 0.45 * st))
        col = (bright, bright, min(255, bright + 20))
        rim = (224, 69, 90)
        for y in range(int(sy - srad - 4), int(sy + srad + 5)):
            for x in range(int(sx - srad - 4), int(sx + srad + 5)):
                if not (0 <= x < PW and 0 <= y < PH):
                    continue
                dx, dy = x - sx, y - sy
                r = math.hypot(dx, dy)
                a = math.atan2(dy, dx) - rot
                # three-point blade star
                lobe = math.cos(a * 3)
                if 1.4 < r < srad * (0.55 + 0.55 * max(0.0, lobe) ** 2):
                    grid[y][x] = col if r < srad * 0.8 else rim
                elif r <= 1.5:
                    grid[y][x] = (255, 230, 170)

    # a couple of kunai streaks in the smoke
    if 2 <= t_index <= 6:
        for k_i, (ox, oy, ang) in enumerate([(-11, 3, -0.9), (9, 8, -2.2)]):
            st = (t_index - 2) / 4.0
            kx = cx + ox * (1 - 0.3 * st) + st * 9 * math.cos(ang)
            ky = cy + oy * (1 - 0.3 * st) + st * 6 * math.sin(ang)
            for s in range(4):
                px = int(round(kx + s * math.cos(ang)))
                py = int(round(ky + s * math.sin(ang)))
                if 0 <= px < PW and 0 <= py < PH:
                    grid[py][px] = (230, 230, 240) if s < 3 else (126, 242, 154)

    # convert pixel canvas to ANSI half-block rows (upper pixel = fg, lower = bg when both)
    lines = []
    for row in range(ROWS):
        out = []
        for col in range(COLS):
            top = grid[row * 2][col]
            bot = grid[row * 2 + 1][col]
            if top is None and bot is None:
                out.append("\x1b[0m ")
            elif top is not None and bot is None:
                out.append(f"\x1b[38;2;{top[0]};{top[1]};{top[2]}m\u2580\x1b[0m")
            elif top is None and bot is not None:
                out.append(f"\x1b[38;2;{bot[0]};{bot[1]};{bot[2]}m\u2584\x1b[0m")
            else:
                out.append(f"\x1b[38;2;{top[0]};{top[1]};{top[2]}m\x1b[48;2;{bot[0]};{bot[1]};{bot[2]}m\u2580\x1b[0m")
        lines.append("".join(out))
    return lines


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i in range(FRAMES):
        lines = render_frame(i, "open")
        (OUT / f"frame_{i:02d}.ans").write_text("\n".join(lines) + "\n")
    print(f"wrote {FRAMES} frames to {OUT} ({sum(p.stat().st_size for p in OUT.glob('*.ans')) // 1024} KiB)")


if __name__ == "__main__":
    main()
