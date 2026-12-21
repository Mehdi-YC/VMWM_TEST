#!/usr/bin/env bash
# THE theme dynamic FX: full-window black magician-smoke burst.
# Triggered by Hyprland Lua window.open / window.close hooks.
# Spawns a transparent borderless foot overlay and lets the stdlib Python
# renderer draw the pre-rendered smoke frames stretched over the window rect.
# Only bash + foot + python3 (all in the base image, no extra packages).
#
# Usage: the-fx.sh open|close <x> <y> <width> <height>   (pixels)
set -u

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
x="${2:-480}"
y="${3:-300}"
w="${4:-960}"
h="${5:-600}"

# Only one smoke overlay at a time.
pkill -f -- "--app-id=the-fx" >/dev/null 2>&1 || true

exec foot --config="$BASE/the-fx.ini" --app-id=the-fx -d none -w 1920x1200 \
  -e python3 "$BASE/the-fx-render.py" "$x" "$y" "$w" "$h"
