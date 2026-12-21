#!/usr/bin/env bash
# THE theme dynamic FX: Zed-shuriken + Akali/Zed shroud smoke burst drawn in a
# transparent borderless foot overlay. Triggered by Hyprland Lua window events.
# Only bash + foot (+ coreutils) - no extra packages.
#
# Usage (from Hyprland Lua):
#   the-fx.sh open|close <pixel-x> <pixel-y>
# Internal: the-fx.sh render open|close <x> <y>
set -u

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BW=72          # burst cells wide (matches make-fx-frames.py)
BH=24          # burst cells tall
DURATION_STEP=0.05

if [[ "${1:-}" == "render" ]]; then
  kind="${2:-open}"
  x="${3:-960}"
  y="${4:-600}"

  # Terminal grid of the fullscreen overlay (foot -w 1920x1200, font size 8).
  read -r rows cols < <(stty size 2>/dev/null || echo "75 320")
  [[ "${rows:-0}" =~ ^[0-9]+$ ]] || rows=75
  [[ "${cols:-0}" =~ ^[0-9]+$ ]] || cols=320
  W=${THE_FX_W:-1920}
  H=${THE_FX_H:-1200}
  cw=$(( W / cols ))
  ch=$(( H / rows ))
  (( cw < 1 )) && cw=1
  (( ch < 1 )) && ch=1
  orow=$(( y / ch - BH / 2 + 1 ))
  ocol=$(( x / cw - BW / 2 + 1 ))
  (( orow < 1 )) && orow=1
  (( ocol < 1 )) && ocol=1
  (( orow > rows - BH - 1 )) && orow=$(( rows - BH - 1 ))
  (( orow < 1 )) && orow=1
  (( ocol > cols - BW )) && ocol=$(( cols - BW + 1 ))
  (( ocol < 1 )) && ocol=1

  printf '\033[?25l\033[2J'
  for f in "$BASE"/fx/frame_*.ans; do
    printf '\033[%d;%dH' "$orow" "$ocol"
    while IFS= read -r line || [[ -n "$line" ]]; do
      printf '%s\033[%dD\n' "$line" "$BW"
    done < "$f"
    sleep "$DURATION_STEP"
  done
  printf '\033[?25h'
  exit 0
fi

kind="${1:-open}"
x="${2:-960}"
y="${3:-600}"

# Only one burst overlay at a time.
pkill -f -- "--app-id=the-fx" >/dev/null 2>&1 || true

exec foot --config="$BASE/the-fx.ini" --app-id=the-fx -d none -w 1920x1200 \
  -e bash "$BASE/the-fx.sh" render "$kind" "$x" "$y"
