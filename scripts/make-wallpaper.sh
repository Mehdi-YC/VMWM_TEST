#!/usr/bin/env bash
# Generate the shared wallpaper used by every WM in the lab.
set -euo pipefail
LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$LAB_DIR/shared/wallpapers/lab.png"
mkdir -p "$LAB_DIR/shared/wallpapers"

FONT_BOLD="$(fc-match -f '%{file}' 'DejaVu Sans:bold' 2>/dev/null || true)"
FONT_REG="$(fc-match -f '%{file}' 'DejaVu Sans' 2>/dev/null || true)"
[[ -f "$FONT_BOLD" ]] || FONT_BOLD="/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"
[[ -f "$FONT_REG" ]] || FONT_REG="/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf"

magick -size 1280x800 gradient:'#0b1220-#16233b' \
  \( -size 1280x800 xc:none -stroke '#38bdf822' -strokewidth 1 \
     -draw "$(for x in $(seq 0 64 1280); do echo -n "line $x,0 $x,800 "; done; for y in $(seq 0 64 800); do echo -n "line 0,$y 1280,$y "; done)" \) -composite \
  \( -size 1280x800 radial-gradient:'#38bdf855-#00000000' -resize 900x900\! \) -geometry +700-260 -composite \
  \( -size 520x8 xc:'#38bdf8' \) -geometry +80+430 -composite \
  \( -size 360x8 xc:'#22d3ee' \) -geometry +80+446 -composite \
  \( -size 220x8 xc:'#a78bfa' \) -geometry +80+462 -composite \
  -font "$FONT_BOLD" -fill '#e2e8f0' -pointsize 92 -annotate +76+390 'VMWM LAB' \
  -font "$FONT_REG" -fill '#94a3b8' -pointsize 28 -annotate +80+530 'Wayland window manager comparison' \
  -fill '#64748b' -pointsize 20 -annotate +80+750 'Hyprland · Sway · niri · labwc · Wayfire' \
  "$OUT"

cp -f "$OUT" "$LAB_DIR/shared/wallpaper.png"
echo "wallpaper written: $OUT ($(magick identify -format '%wx%h' "$OUT"))"
