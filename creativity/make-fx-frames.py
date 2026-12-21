#!/usr/bin/env python3
"""Generate THE theme's window open/close smoke animation data.

Output: creativity/themes/the/fx/frames.bin.z  (zlib-compressed raw RGBA frames)
Canvas: 160x100 px, 14 frames. Guest runtime: themes/the/the-fx-render.py
(pure stdlib Python 3, ships in the base image) stretches the frames to the
exact rectangle of the window that opened/closed and draws them as truecolor
ANSI half-blocks in a transparent foot overlay.

Look: realistic billowing jet-black smoke (cumulus lobes, soft lacy wisps,
cool grey/silver rim highlights, faint gold/white sparkles) that rolls over
the window and clears to reveal it. No extra packages needed.
Run: python3 creativity/make-fx-frames.py
"""
from __future__ import annotations

import math
import random
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "themes" / "the" / "fx"
CW, CH = 160, 100
FRAMES = 12


# --------------------------------------------------------------------------- #
# tiny value-noise / fbm (pure Python)
# --------------------------------------------------------------------------- #
def _h(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 144665) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    a = _h(ix, iy, seed)
    b = _h(ix + 1, iy, seed)
    c = _h(ix, iy + 1, seed)
    d = _h(ix + 1, iy + 1, seed)
    return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fy


def fbm(x, y, seed=0, octaves=4):
    v = 0.0
    amp = 0.5
    norm = 0.0
    for o in range(octaves):
        v += vnoise(x, y, seed + o * 17) * amp
        norm += amp
        x *= 2.03
        y *= 2.03
        amp *= 0.5
    return v / norm


# --------------------------------------------------------------------------- #
# smoke cloud structure
# --------------------------------------------------------------------------- #
def build_cloud(seed=2026):
    rng = random.Random(seed)
    big, lobes = [], []
    # big billows covering the window area (leaving a ragged margin)
    for _ in range(8):
        bx = rng.uniform(CW * 0.16, CW * 0.84)
        by = rng.uniform(CH * 0.2, CH * 0.8)
        br = rng.uniform(CW * 0.12, CW * 0.20)
        big.append((bx, by, br, rng.uniform(0.75, 1.15), rng.uniform(0, math.tau)))
    # cauliflower lobes orbiting each big billow
    for (bx, by, br, amp, ph) in big:
        n = rng.randint(5, 8)
        for j in range(n):
            a = j / n * math.tau + rng.uniform(-0.4, 0.4)
            dist = br * rng.uniform(0.45, 0.95)
            lx = bx + math.cos(a) * dist
            ly = by + math.sin(a) * dist * 0.78
            lr = br * rng.uniform(0.32, 0.55)
            lobes.append((lx, ly, lr, rng.uniform(0.55, 1.0)))
    return big, lobes


BIG, LOBES = build_cloud()


def build_density(t):
    # smoke expands a little, swirls and rolls upward as it clears
    ease = 1 - (1 - t) ** 1.8
    big_t = []
    for (bx, by, br, amp, ph) in BIG:
        ox = math.sin(ph + t * 1.6) * CW * 0.05 * ease
        oy = math.cos(ph + t * 1.3) * CH * 0.04 * ease - CH * 0.06 * ease
        big_t.append((bx + ox, by + oy, br * (0.88 + 0.25 * ease), amp))
    lobes_t = []
    for idx, (lx, ly, lr, amp) in enumerate(LOBES):
        ph = idx * 1.618
        ox = math.sin(ph + t * 2.0) * CW * 0.035 * ease
        oy = math.cos(ph + t * 1.7) * CH * 0.03 * ease - CH * 0.055 * ease
        lobes_t.append((lx + ox, ly + oy, lr * (0.85 + 0.35 * ease), amp))

    # clearing threshold: solid sheet at the start, breaks into lacy wisps
    req = 0.10 + 0.72 * (t ** 1.15)
    fade_all = 1.0 if t < 0.60 else max(0.0, 1.0 - (t - 0.60) / 0.40)

    dens = [[0.0] * CW for _ in range(CH)]
    for y in range(CH):
        for x in range(CW):
            # curl-like domain warp (evolves with time)
            wx = x + (fbm(x * 0.022, y * 0.022, 5 + int(t * 2), 2) - 0.5) * 26.0
            wy = y + (fbm(x * 0.022 + 40, y * 0.022, 9 + int(t * 2), 2) - 0.5) * 20.0
            d = 0.0
            for (bx, by, br, amp) in big_t:
                dx = (wx - bx) / br
                dy = (wy - by) / (br * 0.82)
                q = dx * dx + dy * dy
                if q < 5.0:
                    d += amp * math.exp(-q * 1.15)
            dl = 0.0
            for (lx, ly, lr, amp) in lobes_t:
                dx = (wx - lx) / lr
                dy = (wy - ly) / (lr * 0.85)
                q = dx * dx + dy * dy
                if q < 4.5:
                    dl += amp * math.exp(-q * 1.25)
            # organic modulation with fbm (lumpy density, not flat blobs)
            n1 = fbm(wx * 0.055, wy * 0.055, 31 + int(t * 3), 3)
            n2 = fbm(wx * 0.13, wy * 0.13, 67 + int(t * 4), 2)
            d = d * (0.68 + 0.62 * n1) + dl * (0.40 + 0.35 * n2)
            # ragged wispy border
            edge = min(x / CW, 1 - x / CW, y / CH, 1 - y / CH) * 2.0
            ragged = (fbm(x * 0.09, y * 0.09, 101, 3) - 0.42) * 0.36
            d += ragged * (0.5 + 0.5 * n1)
            val = d - req * (0.82 + 0.28 * (0.5 + 0.5 * n1))
            if val > 0:
                dens[y][x] = val
    return dens, fade_all


def render_frame(i):
    t = i / (FRAMES - 1)
    dens, fade_all = build_density(t)
    buf = bytearray(CW * CH * 4)

    def smp(x, y):
        if 0 <= x < CW and 0 <= y < CH:
            return dens[y][x]
        return 0.0

    for y in range(CH):
        for x in range(CW):
            d = dens[y][x]
            if d <= 0.003:
                continue
            # soft alpha, with lacy edges
            a = min(1.0, d / 0.085)
            a = a * a * (3 - 2 * a)
            lace = fbm(x * 0.11 + t * 2.5, y * 0.11 - t * 1.8, 301, 2)
            a *= 0.45 + 0.75 * lace
            a = min(1.0, a * fade_all)
            if a <= 0.03:
                continue
            # fake volumetric lighting: density gradient + bright rim on lit billow edges
            gx = smp(x + 1, y) - smp(x - 1, y)
            gy = smp(x, y + 1) - smp(x, y - 1)
            light = max(0.0, gx * 0.78 + gy * 0.90)      # light from top-left
            # second-derivative "billow top" term (convex bumps catch light)
            lap = (smp(x - 1, y) + smp(x + 1, y) + smp(x, y - 1) + smp(x, y + 1) - 4.0 * d)
            bump = max(0.0, -lap)
            # internal smoky texture
            tex = fbm(x * 0.16 + t * 3.0, y * 0.16 - t * 2.0, 211 + int(t * 5), 3)
            # brightness: deep black body, grey/silver billow highlights, soft grey wisps
            lum = 0.018
            lum += min(0.52, light * 13.0) * (0.55 + 0.45 * (1 - t * 0.5))
            lum += min(0.24, bump * 11.0)
            lum += (tex - 0.5) * 0.065
            # thin translucent edges are mid-grey (like the reference cloud tail)
            edge_soft = max(0.0, 1.0 - min(1.0, d / 0.16))
            lum += edge_soft * 0.085 * (0.45 + 0.55 * (1 - t * 0.4))
            # darken thick core -> jet black body
            lum *= (1.0 - 0.66 * min(1.0, max(0.0, d - 0.28) / 0.85))
            lum = max(0.012, min(0.85, lum))
            r = int(255 * lum * 0.985)
            g = int(255 * lum * 0.99)
            b = int(255 * lum * 1.035)
            idx = (y * CW + x) * 4
            buf[idx:idx + 4] = bytes((min(255, r), min(255, g), min(255, b), int(255 * a)))

    # very subtle magician sparkles (mostly pale white/gold, few)
    rng = random.Random(8821)

    def put(x, y, col):
        if 0 <= x < CW and 0 <= y < CH:
            idx = (y * CW + x) * 4
            px_buf_a = max(buf[idx + 3], 190)
            buf[idx:idx + 4] = bytes((*col, px_buf_a))

    for s in range(26):
        bx = rng.uniform(CW * 0.12, CW * 0.88)
        by = rng.uniform(CH * 0.12, CH * 0.85)
        ang = rng.uniform(0, math.tau)
        spd = rng.uniform(0.4, 1.0)
        delay = rng.uniform(0.0, 0.3)
        tt = max(0.0, min(1.0, (t - delay) / 0.65))
        if tt <= 0.0:
            continue
        sx = bx + math.cos(ang) * tt * 10 * spd
        sy = by + math.sin(ang) * tt * 8 * spd - tt * 8
        tw = 0.5 + 0.5 * math.sin(t * 34 + s * 2.4)
        al = (1.0 - tt * 0.85) * (0.3 + 0.7 * tw)
        if al < 0.25:
            continue
        gold = (s % 3 == 0)
        col = (255, 238, 190) if gold else (244, 244, 250)
        col = tuple(int(c * al) for c in col)
        x2, y2 = int(round(sx)), int(round(sy))
        put(x2, y2, col)
        if s % 5 == 0 and tt < 0.6:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(x2 + ox, y2 + oy, col)
    return buf


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("frame_*.ans"):
        old.unlink()
    raw = bytearray(struct.pack("<III", CW, CH, FRAMES))
    for i in range(FRAMES):
        raw += render_frame(i)
    comp = zlib.compress(bytes(raw), 9)
    (OUT / "frames.bin.z").write_bytes(comp)
    print(f"wrote {OUT / 'frames.bin.z'} ({len(comp) // 1024} KiB, {FRAMES} frames of {CW}x{CH} RGBA)")


if __name__ == "__main__":
    main()
