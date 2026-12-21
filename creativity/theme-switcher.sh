#!/usr/bin/env bash
# VMWM creativity - Hyprland colour-theme switcher ("just a bash script").
#
# Installed in the guest as /usr/local/bin/vmwm-hypr-theme by
# creativity/install-creativity.sh; assets live in
# /usr/local/share/vmwm/creativity/themes/<theme>/.
#
# It swaps Hyprland / Noctalia / foot / starship / yazi configs, restarts the
# shell + the three demo windows and applies the theme wallpaper.
# No packages are installed: only files already present in the base image are
# used (Hyprland, Noctalia, foot, fish, starship, yazi, htop).
#
# Usage: vmwm-hypr-theme [next|prev|current|list|<theme>]
# Themes: hacker, bw, simple, old-era, playful, the, the
# Noctalia bar: click the palette icon -> next, right-click -> previous
# Hyprland keybind: Super+Alt+T -> next

set -uo pipefail

THEMES_DIR="${VMWM_CREATIVITY_THEMES:-/usr/local/share/vmwm/creativity/themes}"
THEME_LIST=(hacker bw simple old-era playful the)
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
STATE_DIR="$CONFIG_HOME/vmwm-creativity"
STATE_FILE="$STATE_DIR/theme"
DEMO_FASTFETCH='fastfetch -l arch --logo-type small --key-width 10 --structure "Title:OS:Kernel:Uptime:Packages:Shell:Display:WM:Terminal:CPU:GPU:Memory:Disk"'

usage() {
  cat <<'EOF'
Usage: vmwm-hypr-theme [next|prev|current|list|<theme>]

Switch the VMWM creativity Hyprland theme (Hyprland + Noctalia + foot +
starship + yazi + wallpaper). No packages are added.

Themes: hacker, bw, simple, old-era, playful, the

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
  sig="$(ls "$XDG_RUNTIME_DIR/hypr" | head -1 || true)"
  [[ -n "$sig" ]] && export HYPRLAND_INSTANCE_SIGNATURE="$sig"
fi

current_theme() {
  local t=""
  [[ -f "$STATE_FILE" ]] && t="$(tr -d '[:space:]' < "$STATE_FILE")"
  for x in "${THEME_LIST[@]}"; do
    if [[ "$x" == "$t" ]]; then printf '%s\n' "$t"; return 0; fi
  done
  printf '%s\n' "${THEME_LIST[0]}"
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
  hacker|bw|simple|old-era|playful|the) target="$arg" ;;
  *) echo "vmwm-hypr-theme: unknown theme '$arg'" >&2; usage >&2; exit 2 ;;
esac

src="$THEMES_DIR/$target"
if [[ ! -d "$src" ]]; then
  echo "vmwm-hypr-theme: theme directory missing: $src" >&2
  exit 1
fi
mode="$(tr -d '[:space:]' < "$src/mode" 2>/dev/null || echo dark)"

# 1) install the theme's config files
mkdir -p "$CONFIG_HOME/hypr" "$CONFIG_HOME/foot" "$CONFIG_HOME/yazi" "$CONFIG_HOME/noctalia/palettes"
install -m644 "$src/hyprland.lua"        "$CONFIG_HOME/hypr/hyprland.lua"
install -m644 "$src/foot.ini"            "$CONFIG_HOME/foot/foot.ini"
install -m644 "$src/starship.toml"       "$CONFIG_HOME/starship.toml"
install -m644 "$src/yazi-theme.toml"     "$CONFIG_HOME/yazi/theme.toml"
install -m644 "$src/palette.json"        "$CONFIG_HOME/noctalia/palettes/$target.json"
install -m644 "$src/noctalia-settings.toml" "$CONFIG_HOME/noctalia/settings.toml"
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

# 4) restart the demo terminals (foot + starship + yazi + htop) so they pick
#    up the new foot palette, starship prompt and yazi theme. On a real
#    desktop set VMWM_THEME_DEMO=0 to keep your own open windows untouched.
if [[ "${VMWM_THEME_DEMO:-1}" == "1" ]]; then
  pkill -f "foot --app-id=vmwm-" >/dev/null 2>&1 || true
  sleep 0.5
  nohup foot --app-id=vmwm-fastfetch --title="vmwm: $target" -e fish -C "$DEMO_FASTFETCH" >/dev/null 2>&1 &
  sleep 1.3
  nohup foot --app-id=vmwm-yazi --title="vmwm: yazi" -e yazi "$HOME/lab-demo" >/dev/null 2>&1 &
  sleep 1.3
  nohup foot --app-id=vmwm-htop --title="vmwm: htop" -e htop >/dev/null 2>&1 &
  sleep 2
fi

log "theme set to '$target' ($mode)"
