#!/usr/bin/env python3
"""Generate THE theme's window open/close smoke animation data.

Output: creativity/themes/the/fx/frames.bin.z  (zlib-compressed raw RGBA frames)
Canvas: 144x90 px, 12 frames. Guest runtime: creativity/themes/the/the-fx-render.py
(pure stdlib Python 3, which ships in the base image) stretches the frames to the
exact rectangle of the window that opened/closed and draws them as truecolor
ANSI half-blocks in a transparent foot overlay.

Look: a full-window puff of jet-black magician smoke with cool silver-violet
rim light, swirling tendrils, ragged wisps that clear to reveal the window and
tiny gold/white magic sparkles. No extra packages needed (bash + foot + python3).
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
CW, CH = 144, 90
FRAMES = 12


def build_puffs(seed=777):
    rng = random.Random(seed)
    puffs = []
    # grid of billowing puffs across the whole window + a few big ones
    for gy in range(3):
        for gx in range(5):
            px = (gx + 0.5) / 5 * CW + rng.uniform(-7, 7)
            py = (gy + 0.5) / 3 * CH + rng.uniform(-6, 6)
            rad = rng.uniform(10.0, 17.0)
            amp = rng.uniform(0.75, 1.15)
            ph = rng.uniform(0, math.tau)
            puffs.append((px, py, rad, amp, ph))
    for _ in range(4):
        puffs.append((CW / 2 + rng.uniform(-24, 24), CH / 2 + rng.uniform(-16, 16),
                      rng.uniform(15, 22), rng.uniform(0.8, 1.1), rng.uniform(0, math.tau)))
    return puffs


PUFFS = build_puffs()


def density_at(x, y, t):
    # smoke rises and swirls as it clears
    wx = x + math.sin(y * 0.11 + t * 4.2) * 5.0 + math.sin((x + y) * 0.07 - t * 2.8) * 3.4
    wy = y + math.cos(x * 0.10 - t * 3.6) * 4.4 + math.sin((x - y) * 0.08 + t * 2.2) * 3.0
    wy += t * 8.0  # lift smoke up while sampling (so it appears to rise)
    d = 0.0
    for (px, py, rad, amp, ph) in PUFFS:
        # puffs drift slightly apart/up over time
        ox = px + math.sin(ph + t * 2.0) * 5.0 * t
        oy = py - (0.6 + 0.4 * math.sin(ph)) * 9.0 * t
        dx = wx - ox
        dy = (wy - oy) * 1.15
        sig = rad * (0.82 + 0.35 * t)
        d2 = dx * dx + dy * dy
        if d2 > sig * sig * 5.5:
            continue
        d += amp * math.exp(-d2 / (2.0 * sig * sig))
    if d <= 0.0:
        return 0.0
    # ragged wisps / swirls
    u, v = x / CW, y / CH
    edge = min(u, 1 - u, v, 1 - v) * 2.0  # 0 at edge, 1 at half
    ragged = (math.sin(x * 0.31 + y * 0.17 + t * 5.0)
              + 0.6 * math.sin(x * 0.13 - y * 0.27 + t * 3.3 + 1.7)) * 0.5
    # keep a solid billowing body early, break into wisps as it clears
    threshold = 0.16 + 0.92 * (t ** 1.05) + (1 - min(1.0, edge * 4.5)) * 0.18
    dd = d * (1.0 + 0.35 * ragged) - threshold * (0.75 + 0.35 * (0.5 + 0.5 * ragged))
    if dd <= 0.0:
        return 0.0
    dd *= (1.0 - 0.55 * (t ** 0.9))
    # tendrils
    ridge = abs(math.sin(x * 0.21 + y * 0.15 + t * 5.4 + math.sin(y * 0.12) * 2.0))
    dd += (ridge ** 3.2) * 0.18 * (0.35 + 0.65 * t)
    return max(0.0, dd)


def render_frame(i):
    t = i / (FRAMES - 1)
    dens = [[density_at(x, y, t) for x in range(CW)] for y in range(CH)]
    # fade very end
    fade_all = 1.0 if t < 0.55 else max(0.0, 1.0 - (t - 0.55) / 0.43)

    def smp(x, y):
        if 0 <= x < CW and 0 <= y < CH:
            return dens[y][x]
        return 0.0

    px_buf = bytearray(CW * CH * 4)
    for y in range(CH):
        for x in range(CW):
            d = dens[y][x]
            if d <= 0.04:
                continue
            # volumetric lighting from density gradient (light coming from top-left)
            gx = smp(x - 1, y) - smp(x + 1, y)
            gy = smp(x, y - 1) - smp(x, y + 1)
            rim = max(0.0, gx * 0.72 + gy * 0.85) * 1.9
            # body: near-black core -> deep violet-grey -> lilac wisps at edges
            if d < 0.22:
                f = d / 0.22
                base = (int(62 + 40 * f), int(56 + 36 * f), int(92 + 44 * f))
            elif d < 0.55:
                f = (d - 0.22) / 0.33
                base = (int(46 - 28 * f), int(42 - 26 * f), int(68 - 42 * f))
            else:
                base = (10, 9, 15)
            hl = min(1.0, rim * 1.25) * (0.32 + 0.68 * (1 - t * 0.85))
            r = base[0] + int((198 - base[0]) * hl * 0.88)
            g = base[1] + int((190 - base[1]) * hl * 0.88)
            b = base[2] + int((232 - base[2]) * hl * 0.88)
            k = 0.86 + 0.14 * min(1.0, d * 1.5)
            r = int(r * k); g = int(g * k); b = int(b * k)
            # thin wisps are softer; fade_all dissolves the whole cloud at the end
            a0 = 255 if d > 0.10 else int(min(255, 110 + (d - 0.04) / 0.06 * 145))
            a = int(a0 * fade_all)
            idx = (y * CW + x) * 4
            px_buf[idx:idx + 4] = bytes((min(255, r), min(255, g), min(255, b), a))

    # magic sparkles (white/gold twinkling stars drifting up around the cloud)
    rng = random.Random(31415)
    cx, cy = CW / 2, CH / 2

    def put(x, y, col):
        if 0 <= x < CW and 0 <= y < CH:
            idx = (y * CW + x) * 4
            px_buf[idx:idx + 4] = bytes((*col, 255))

    for s in range(46):
        ang = rng.uniform(0, math.tau)
        spd = rng.uniform(0.35, 1.15)
        delay = rng.uniform(0.0, 0.35)
        tt = max(0.0, min(1.0, (t - delay) / 0.65))
        if tt <= 0.0:
            continue
        # spread across the whole rectangle
        bx = rng.uniform(4, CW - 5)
        by = rng.uniform(4, CH - 5)
        sx = bx + math.cos(ang) * tt * 11.0 * spd
        sy = by + math.sin(ang) * tt * 7.0 * spd - tt * 9.0
        tw = 0.5 + 0.5 * math.sin(t * 32.0 + s * 2.3)
        al = (1.0 - tt * 0.85) * (0.35 + 0.65 * tw)
        if al < 0.16:
            continue
        gold = (s % 3 != 0)
        col = (255, 236, 180) if gold else (242, 242, 255)
        col = tuple(int(c * al) for c in col)
        x2, y2 = int(round(sx)), int(round(sy))
        put(x2, y2, (min(255, col[0] + 25), min(255, col[1] + 25), min(255, col[2] + 25)))
        if s % 4 == 0 and tt < 0.7:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(x2 + ox, y2 + oy, col)
    return px_buf


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("frame_*.ans"):
        old.unlink()
    raw = bytearray()
    raw += struct.pack("<III", CW, CH, FRAMES)
    for i in range(FRAMES):
        raw += render_frame(i)
    comp = zlib.compress(bytes(raw), 9)
    (OUT / "frames.bin.z").write_bytes(comp)
    print(f"wrote {OUT / 'frames.bin.z'} ({len(comp) // 1024} KiB, {FRAMES} frames of {CW}x{CH} RGBA)")


if __name__ == "__main__":
    main()
