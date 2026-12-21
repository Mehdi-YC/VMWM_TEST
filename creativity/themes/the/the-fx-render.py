#!/usr/bin/env python3
"""THE theme window smoke renderer (runs inside the transparent foot overlay).

Stretches the pre-rendered black magician-smoke frames to the exact rectangle
of the window that opened/closed and prints them as truecolor ANSI half-blocks.
Pure stdlib Python 3 (ships in the base Arch image) - no extra packages.

Usage: the-fx-render.py <x> <y> <width> <height>   (pixels, logical screen)
"""
from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
import time
import zlib

BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES_FILE = os.path.join(BASE, "fx", "frames.bin.z")
FRAME_DELAY = 0.052


def main():
    try:
        x, y, w, h = (int(float(v)) for v in sys.argv[1:5])
    except Exception:
        x, y, w, h = 480, 300, 960, 600
    if w <= 8 or h <= 8:
        x, y, w, h = 480, 300, 960, 600

    try:
        cols, rows = os.get_terminal_size()
    except Exception:
        cols, rows = 256, 60
    cols = max(cols, 1)
    rows = max(rows, 1)

    # Logical screen size from Hyprland (fallback 1920x1200 lab display).
    W, H = 1920, 1200
    try:
        mons = json.loads(subprocess.check_output(["hyprctl", "monitors", "-j"],
                                                  stderr=subprocess.DEVNULL, timeout=1.5))
        if mons:
            m = mons[0]
            W = int(m.get("width", W))
            H = int(m.get("height", H))
    except Exception:
        pass

    try:
        with open(FRAMES_FILE, "rb") as f:
            raw = zlib.decompress(f.read())
        CW, CH, NF = struct.unpack_from("<III", raw, 0)
    except Exception:
        return
    frames = []
    off = 12
    for _ in range(NF):
        frames.append(raw[off:off + CW * CH * 4])
        off += CW * CH * 4

    cw = W / cols
    ch = H / rows

    # Slight overdraw so the smoke billows over the window border / gaps.
    pad_x = max(8, int(w * 0.035))
    pad_y = max(8, int(h * 0.035))
    rx0, ry0 = max(0, x - pad_x), max(0, y - pad_y)
    rx1, ry1 = min(W, x + w + pad_x), min(H, y + h + pad_y)
    if rx1 - rx0 < 8 or ry1 - ry0 < 8:
        return

    c0 = max(0, int(rx0 / cw))
    c1 = min(cols, int((rx1 + cw - 1) / cw))
    r0 = max(0, int(ry0 / ch))
    r1 = min(rows, int((ry1 + ch - 1) / ch))
    if c1 <= c0 or r1 <= r0:
        return

    out = sys.stdout.buffer

    def sample(buf, u, v):
        if u < 0.0:
            u = 0.0
        elif u > 1.0:
            u = 1.0
        if v < 0.0:
            v = 0.0
        elif v > 1.0:
            v = 1.0
        sx = int(u * CW)
        sy = int(v * CH)
        if sx >= CW:
            sx = CW - 1
        if sy >= CH:
            sy = CH - 1
        idx = (sy * CW + sx) * 4
        if buf[idx + 3] < 110:
            return None
        return buf[idx], buf[idx + 1], buf[idx + 2]

    out.write(b"\x1b[?25l\x1b[2J\x1b[0m")
    out.flush()
    rw = rx1 - rx0
    rh = ry1 - ry0
    for buf in frames:
        chunks = []
        for r in range(r0, r1):
            chunks.append(("\x1b[%d;%dH" % (r + 1, c0 + 1)).encode())
            yt = r * ch + ch * 0.25
            yb = r * ch + ch * 0.75
            vt = (yt - ry0) / rh
            vb = (yb - ry0) / rh
            row = bytearray()
            for c in range(c0, c1):
                u = (c * cw + cw * 0.5 - rx0) / rw
                t = sample(buf, u, vt)
                b = sample(buf, u, vb)
                if t is None and b is None:
                    row += b"\x1b[0m "
                elif t is not None and b is None:
                    row += b"\x1b[0m\x1b[38;2;%d;%d;%dm\xe2\x96\x80" % t
                elif t is None and b is not None:
                    row += b"\x1b[0m\x1b[38;2;%d;%d;%dm\xe2\x96\x84" % b
                else:
                    row += b"\x1b[0m\x1b[38;2;%d;%d;%dm\x1b[48;2;%d;%d;%dm\xe2\x96\x80" % (t + b)
            chunks.append(bytes(row))
        out.write(b"".join(chunks))
        out.flush()
        time.sleep(FRAME_DELAY)
    out.write(b"\x1b[0m")
    out.flush()


if __name__ == "__main__":
    main()
