#!/usr/bin/env python3
"""Generate THE theme's window open/close smoke animation data.

Uses the CC0 "Smoke particle pack" black smoke sprites by Kenney
(https://kenney.nl, CC0; see fx/kenney/LICENSE-Kenney-CC0.txt) composited into
soft, billowing black smoke clouds and animated.

Output: creativity/themes/the/fx/frames.bin.z  (zlib-compressed raw RGBA frames)
Canvas: 180x112 px, 12 frames. Guest runtime: themes/the/the-fx-render.py
(pure stdlib Python 3, ships in the base image) stretches the frames to the
exact rectangle of the window that opened/closed and draws them as truecolor
ANSI half-blocks in a transparent foot overlay.

Run: python3 creativity/make-fx-frames.py
"""
from __future__ import annotations

import math
import random
import struct
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "themes" / "the" / "fx"
SPRITES = OUT / "kenney"
CW, CH = 180, 112
FRAMES = 12


def load_sprites():
    sprites = []
    for p in sorted(SPRITES.glob("blackSmoke*.png")):
        im = Image.open(p).convert("RGBA")
        sprites.append(im)
    return sprites


def build_particles(seed=90210):
    rng = random.Random(seed)
    parts = []
    # back layer: big billows covering the window area
    for i in range(17):
        px = rng.uniform(CW * 0.15, CW * 0.85)
        py = rng.uniform(CH * 0.16, CH * 0.84)
        size = rng.uniform(CW * 0.24, CW * 0.40)
        ang = rng.uniform(0, math.tau)
        spd = rng.uniform(0.35, 0.95)
        life = rng.uniform(0.55, 1.0)
        spin = rng.uniform(-0.5, 0.5)
        op = rng.uniform(0.82, 1.0)
        parts.append((px, py, size, ang, spd, life, spin, op, 0, rng.randrange(100)))
    # front layer: smaller puffs for dense cauliflower billows
    for i in range(20):
        cx = rng.uniform(CW * 0.2, CW * 0.8)
        cy = rng.uniform(CH * 0.22, CH * 0.78)
        px = cx + rng.uniform(-CW * 0.10, CW * 0.10)
        py = cy + rng.uniform(-CH * 0.10, CH * 0.10)
        size = rng.uniform(CW * 0.11, CW * 0.22)
        ang = rng.uniform(0, math.tau)
        spd = rng.uniform(0.25, 0.8)
        life = rng.uniform(0.5, 1.0)
        spin = rng.uniform(-0.8, 0.8)
        op = rng.uniform(0.75, 1.0)
        parts.append((px, py, size, ang, spd, life, spin, op, 1, rng.randrange(100)))
    return parts


def render_frame(sprites, parts, i, total):
    t = i / (total - 1)
    rng = random.Random(1000 + i)
    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    cx, cy = CW / 2, CH / 2
    # back layer first, then front layer
    for layer in (0, 1):
        for (px, py, size, ang, spd, life, spin, op, pl, sid) in parts:
            if pl != layer:
                continue
            # per-particle time: fade out after its life fraction
            tt = min(1.0, t / max(0.15, life))
            # expand outward, swirl and rise
            ease = 1 - (1 - tt) ** 1.7
            bx = px + math.cos(ang) * 10.0 * spd * ease
            by = py + math.sin(ang) * 7.5 * spd * ease - 10.0 * ease * (0.4 + 0.6 * spd)
            # swirl
            bx += math.cos(ang + math.pi / 2) * math.sin(tt * math.pi) * 5.0 * spd
            by += math.sin(ang + math.pi / 2) * math.sin(tt * math.pi) * 4.0 * spd
            # scale breathes out
            scale = (0.72 + 0.42 * ease) * (1.0 - 0.10 * tt)
            # opacity fades, especially near end
            fade = (1.0 - tt ** 2.2) if t > 0.35 else 1.0
            fade *= 0.55 + 0.45 * (1.0 - t * 0.5)
            alpha = max(0.0, min(1.0, op * fade))
            if alpha <= 0.02:
                continue
            spr = sprites[sid % len(sprites)]
            w = max(4, int(size * scale * (spr.width / spr.height if layer == 0 else 1.0)))
            h = max(4, int(size * scale))
            # respect sprite aspect: use uniform scale based on side
            side = max(4, int(size * scale))
            spr2 = spr.resize((side, side), Image.Resampling.BICUBIC)
            if spin != 0.0:
                spr2 = spr2.rotate(math.degrees(spin * (0.4 + tt)) % 360, resample=Image.Resampling.BICUBIC, expand=True)
            # apply opacity & a slightly cool, lifted grey tint so black smoke reads on dark UI
            r, g, b, a = spr2.split()
            a = a.point(lambda v, k=alpha: int(v * k))
            r = r.point(lambda v: min(255, int(v * 1.12 + 4)))
            g = g.point(lambda v: min(255, int(v * 1.15 + 6)))
            b = b.point(lambda v: min(255, int(v * 1.24 + 12)))
            spr2 = Image.merge("RGBA", (r, g, b, a))
            x = int(bx - spr2.width / 2)
            y = int(by - spr2.height / 2)
            patch = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            patch.paste(spr2, (x, y), spr2)
            canvas = Image.alpha_composite(canvas, patch)

    # subtle magician sparkles
    d = ImageDraw.Draw(canvas, "RGBA")
    for s in range(16):
        sx = rng.uniform(CW * 0.1, CW * 0.9)
        sy = rng.uniform(CH * 0.12, CH * 0.88) - 12 * t
        tw = 0.5 + 0.5 * math.sin(t * 32 + s * 2.1)
        al = int(255 * max(0.0, (1 - t * 0.9)) * (0.25 + 0.75 * tw))
        if al < 40:
            continue
        col = (255, 238, 190, al) if s % 3 == 0 else (244, 244, 250, al)
        x2, y2 = int(sx), int(sy)
        d.point((x2, y2), fill=col)
        if s % 5 == 0 and t < 0.55:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d.point((x2 + ox, y2 + oy), fill=(col[0], col[1], col[2], int(al * 0.7)))

    # final fade out of everything
    fade_all = 1.0 if t < 0.62 else max(0.0, 1.0 - (t - 0.62) / 0.38)
    if fade_all < 1.0:
        r, g, b, a = canvas.split()
        a = a.point(lambda v: int(v * fade_all))
        canvas = Image.merge("RGBA", (r, g, b, a))
    return canvas.tobytes()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sprites = load_sprites()
    if not sprites:
        raise SystemExit(f"no Kenney smoke sprites found in {SPRITES}")
    parts = build_particles()
    raw = bytearray(struct.pack("<III", CW, CH, FRAMES))
    for i in range(FRAMES):
        raw += render_frame(sprites, parts, i, FRAMES)
    comp = zlib.compress(bytes(raw), 9)
    (OUT / "frames.bin.z").write_bytes(comp)
    print(f"wrote {OUT / 'frames.bin.z'} ({len(comp) // 1024} KiB, {FRAMES} frames of {CW}x{CH} RGBA)")


if __name__ == "__main__":
    main()
