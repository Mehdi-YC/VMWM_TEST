#!/usr/bin/env bash
# VMWM creativity - Hyprland colour-theme switcher ("just a bash script").
#
# Installed in the guest as /usr/local/bin/vmwm-hypr-theme by
# creativity/install-creativity.sh; assets live in
# /usr/local/share/vmwm/creativity/themes/<theme>/.
#
# It swaps Hyprland / Noctalia / foot / starship / yazi configs, restarts the
# shell and applies the theme wallpaper (no apps are auto-started).
# No packages are installed: only files already present in the base image are
# used (Hyprland, Noctalia, foot, fish, starship, yazi, htop).
#
# Usage: vmwm-hypr-theme [next|prev|current|list|<theme>]
# Themes: hacker, bw, simple, old-era
# Noctalia bar: click the palette icon -> next, right-click -> previous
# Hyprland keybind: Super+Alt+T -> next

set -uo pipefail

if [[ -n "${VMWM_CREATIVITY_THEMES:-}" ]]; then
  THEMES_DIR="$VMWM_CREATIVITY_THEMES"
elif [[ -d "$HOME/.local/share/vmwm/creativity/themes" ]]; then
  THEMES_DIR="$HOME/.local/share/vmwm/creativity/themes"
else
  THEMES_DIR="/usr/local/share/vmwm/creativity/themes"
fi
THEME_LIST=(hacker bw simple old-era)
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
STATE_DIR="$CONFIG_HOME/vmwm-creativity"
STATE_FILE="$STATE_DIR/theme"

usage() {
  cat <<'EOF'
Usage: vmwm-hypr-theme [next|prev|current|list|<theme>]

Switch the VMWM creativity Hyprland theme (Hyprland + Noctalia + foot +
starship + yazi + wallpaper). No packages are added.

Themes: hacker, bw, simple, old-era

  next      switch to the next theme (default)
  prev      switch to the previous theme
  current   print the active theme
  list      list available themes
  <theme>   activate a specific theme

Noctalia bar: palette icon -> click = next, right-click = previous.
Shortcut: Super+Alt+T = next.
EOF
}

log() { printf '[vmwm-theme] %s\n' "$*"; }

mkdir -p "$STATE_DIR"

# Reach the running Wayland/Hyprland session even when called from SSH/cron.
if [[ -z "${XDG_RUNTIME_DIR:-}" && -d /run/user/1000 ]]; then
  export XDG_RUNTIME_DIR=/run/user/1000
fi
if [[ -z "${WAYLAND_DISPLAY:-}" && -n "${XDG_RUNTIME_DIR:-}" ]]; then
  wd="$(ls "$XDG_RUNTIME_DIR"/wayland-? 2>/dev/null | head -1 || true)"
  [[ -n "$wd" ]] && export WAYLAND_DISPLAY="$(basename "$wd")"
fi
if [[ -z "${HYPRLAND_INSTANCE_SIGNATURE:-}" && -d "${XDG_RUNTIME_DIR:-/nonexistent}/hypr" ]]; then
  sig="$(ls -t "$XDG_RUNTIME_DIR/hypr" | head -1 || true)"
  [[ -n "$sig" ]] && export HYPRLAND_INSTANCE_SIGNATURE="$sig"
fi

current_theme() {
  local t=""
  [[ -f "$STATE_FILE" ]] && t="$(tr -d '[:space:]' < "$STATE_FILE")"
  for x in "${THEME_LIST[@]}"; do
    if [[ "$x" == "$t" ]]; then printf '%s\n' "$t"; return 0; fi
  done
  printf 'bw\n'
}

arg="${1:-next}"
case "$arg" in
  -h|--help|help) usage; exit 0 ;;
  list) printf '%s\n' "${THEME_LIST[@]}"; exit 0 ;;
  current|status) current_theme; exit 0 ;;
esac

cur="$(current_theme)"
idx=0
for i in "${!THEME_LIST[@]}"; do
  [[ "${THEME_LIST[$i]}" == "$cur" ]] && idx=$i
done
n="${#THEME_LIST[@]}"
case "$arg" in
  next) target="${THEME_LIST[$(((idx + 1) % n))]}" ;;
  prev) target="${THEME_LIST[$(((idx - 1 + n) % n))]}" ;;
  hacker|bw|simple|old-era) target="$arg" ;;
  *) echo "vmwm-hypr-theme: unknown theme '$arg'" >&2; usage >&2; exit 2 ;;
esac

src="$THEMES_DIR/$target"
if [[ ! -d "$src" ]]; then
  echo "vmwm-hypr-theme: theme directory missing: $src" >&2
  exit 1
fi
mode="$(tr -d '[:space:]' < "$src/mode" 2>/dev/null || echo dark)"

# 1) install the theme's config files
mkdir -p "$CONFIG_HOME/hypr" "$CONFIG_HOME/foot" "$CONFIG_HOME/yazi" "$CONFIG_HOME/noctalia/palettes" "$CONFIG_HOME/gtk-3.0"
install -m644 "$src/hyprland.lua"        "$CONFIG_HOME/hypr/hyprland.lua"
install -m644 "$src/foot.ini"            "$CONFIG_HOME/foot/foot.ini"
install -m644 "$src/starship.toml"       "$CONFIG_HOME/starship.toml"
install -m644 "$src/yazi-theme.toml"     "$CONFIG_HOME/yazi/theme.toml"
install -m644 "$src/palette.json"        "$CONFIG_HOME/noctalia/palettes/$target.json"
install -m644 "$src/noctalia-settings.toml" "$CONFIG_HOME/noctalia/settings.toml"
[[ -f "$src/gtk-3.0/settings.ini" ]] && install -m644 "$src/gtk-3.0/settings.ini" "$CONFIG_HOME/gtk-3.0/settings.ini"
[[ -f "$src/gtk-3.0/gtk.css" ]] && install -m644 "$src/gtk-3.0/gtk.css" "$CONFIG_HOME/gtk-3.0/gtk.css"
printf '%s\n' "$target" > "$STATE_FILE"

# 2) reload Hyprland (colours, gaps, rounding, blur, shadow, animations)
if command -v hyprctl >/dev/null 2>&1; then
  hyprctl reload >/dev/null 2>&1 || true
fi

# 3) restart Noctalia so palette / light-dark mode / bar style / lock screen
#    widgets are re-read. Drop GUI-saved lockscreen overrides so the theme's
#    own [lockscreen] / [lockscreen_widgets] tables take effect.
STATE_TOML="$HOME/.local/state/noctalia/settings.toml"
if [[ -f "$STATE_TOML" ]]; then
  awk '
    /^[[:space:]]*\[+lockscreen/ { skip = 1; next }
    /^[[:space:]]*\[/ { skip = 0 }
    !skip { print }
  ' "$STATE_TOML" > "$STATE_TOML.tmp" && mv "$STATE_TOML.tmp" "$STATE_TOML"
fi
# Pre-seed Noctalia's state so the restarted shell paints the new theme
# wallpaper/palette immediately (no flash of the previous image).
if command -v vmwm-noctalia-state >/dev/null 2>&1; then
  vmwm-noctalia-state "$src/wallpaper.png" "$target" "$mode" >/dev/null 2>&1 || true
fi
pkill -x noctalia >/dev/null 2>&1 || true
for _ in $(seq 1 25); do
  pgrep -x noctalia >/dev/null 2>&1 || break
  sleep 0.1
done
nohup noctalia -d >/dev/null 2>&1 &
for _ in $(seq 1 50); do
  noctalia msg wallpaper-get >/dev/null 2>&1 && break
  sleep 0.2
done
# Make the state-dir overrides follow the new palette + mode too.
noctalia msg color-scheme-set custom "$target" >/dev/null 2>&1 || true
noctalia msg theme-mode-set "$mode" >/dev/null 2>&1 || true
noctalia msg config-reload >/dev/null 2>&1 || true
sleep 0.4
noctalia msg wallpaper-set "$src/wallpaper.png" >/dev/null 2>&1 || true
sleep 0.8

# 4) Re-apply the persisted corner radius everywhere (Hyprland + Noctalia + GTK)
command -v vmwm-radius >/dev/null 2>&1 && vmwm-radius apply >/dev/null 2>&1 || true

log "theme set to '$target' ($mode)"
