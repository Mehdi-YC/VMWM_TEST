#!/usr/bin/env bash
# VMWM creativity - Hyprland colour-theme switcher ("just a bash script").
#
# Installed in the guest as /usr/local/bin/vmwm-hypr-theme by
# creativity/install-creativity.sh; assets live in
# /usr/local/share/vmwm/creativity/themes/<theme>/.
#
# Themes are drop-in: any folder with hyprland.lua, noctalia-settings.toml,
# palette.json and wallpaper.png is discovered automatically. Optional
# theme.conf adds order/title/description/accent for the wmenu picker.
#
# It swaps Hyprland / Noctalia / foot / starship / yazi configs, restarts the
# shell and applies the theme wallpaper (no apps are auto-started).
#
# Usage: vmwm-hypr-theme [next|prev|pick|current|list|<theme>]
# Noctalia bar: click the palette icon -> wmenu theme/radius picker;
# right-click -> next theme. Hyprland shortcut: Super+Alt+T -> picker.

set -uo pipefail

if [[ -n "${VMWM_CREATIVITY_THEMES:-}" ]]; then
  THEMES_DIR="$VMWM_CREATIVITY_THEMES"
elif [[ -d "$HOME/.local/share/vmwm/creativity/themes" ]]; then
  THEMES_DIR="$HOME/.local/share/vmwm/creativity/themes"
else
  THEMES_DIR="/usr/local/share/vmwm/creativity/themes"
fi
DEFAULT_THEME="bw"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
STATE_DIR="$CONFIG_HOME/vmwm-creativity"
STATE_FILE="$STATE_DIR/theme"

usage() {
  cat <<'EOF'
Usage: vmwm-hypr-theme [next|prev|pick|current|list|<theme>]

Switch the VMWM creativity Hyprland theme (Hyprland + Noctalia + foot +
starship + yazi + wallpaper). Themes are auto-discovered from the themes
directory; drop in a new folder to add one. No packages are added.

  next      switch to the next theme
  prev      switch to the previous theme
  pick      open the wmenu theme + border-radius picker (default for click)
  current   print the active theme
  list      list available themes
  <theme>   activate a specific theme

Noctalia bar: palette icon click = wmenu picker, right-click = next.
Shortcut: Super+Alt+T = wmenu picker, Super+Alt+N = next.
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

theme_field() { # <name> <key> [fallback]
  local name="$1" key="$2" fallback="${3:-}" val=""
  if [[ -f "$THEMES_DIR/$name/theme.conf" ]]; then
    val="$(sed -n "s/^${key}=//p" "$THEMES_DIR/$name/theme.conf" 2>/dev/null | head -1)"
  fi
  printf '%s\n' "${val:-$fallback}"
}

discover_themes() {
  local d name order
  for d in "$THEMES_DIR"/*/; do
    [[ -d "$d" ]] || continue
    name="$(basename "$d")"
    [[ -f "$d/hyprland.lua" && -f "$d/noctalia-settings.toml" && \
       -f "$d/palette.json" && -f "$d/wallpaper.png" ]] || continue
    order="$(theme_field "$name" order 100)"
    [[ "$order" =~ ^[0-9]+$ ]] || order=100
    printf '%s\t%s\n' "$order" "$name"
  done | sort -t $'\t' -k1,1n -k2,2 | cut -f2
}

mapfile -t THEME_LIST < <(discover_themes)
if [[ ${#THEME_LIST[@]} -eq 0 ]]; then
  THEME_LIST=("$DEFAULT_THEME")
fi

current_theme() {
  local t="" x
  [[ -f "$STATE_FILE" ]] && t="$(tr -d '[:space:]' < "$STATE_FILE")"
  for x in "${THEME_LIST[@]}"; do
    if [[ "$x" == "$t" ]]; then printf '%s\n' "$t"; return 0; fi
  done
  for x in "${THEME_LIST[@]}"; do
    if [[ "$x" == "$DEFAULT_THEME" ]]; then printf '%s\n' "$x"; return 0; fi
  done
  printf '%s\n' "${THEME_LIST[0]}"
}

pick_theme() {
  if ! command -v wmenu >/dev/null 2>&1; then
    echo "vmwm-hypr-theme: wmenu not found (use 'vmwm-hypr-theme next' or a theme name)" >&2
    return 1
  fi
  local cur theme title desc marker accent mode bg fg sel_bg sel_fg
  local radius cur_radius
  local -a menu=()
  cur="$(current_theme)"
  cur_radius=""
  if [[ -f "$STATE_DIR/radius" ]]; then
    cur_radius="$(tr -d '[:space:]' < "$STATE_DIR/radius" || true)"
  fi
  [[ "$cur_radius" =~ ^(0|4|8|12)$ ]] || cur_radius=8
  accent="$(theme_field "$cur" accent "#8be9c7")"
  mode="$(tr -d '[:space:]' < "$THEMES_DIR/$cur/mode" 2>/dev/null || echo dark)"
  if [[ "$mode" == "light" ]]; then
    bg="#f4efe6"; fg="#1e1c18"; sel_bg="$accent"; sel_fg="#161616"
  else
    bg="#0b1016"; fg="#e8edf2"; sel_bg="$accent"; sel_fg="#0b1016"
  fi

  for theme in "${THEME_LIST[@]}"; do
    title="$(theme_field "$theme" title "$theme")"
    desc="$(theme_field "$theme" description "")"
    if [[ "$theme" == "$cur" ]]; then marker="●"; else marker="○"; fi
    if [[ -n "$desc" ]]; then
      menu+=("$marker $theme — $title · $desc")
    else
      menu+=("$marker $theme — $title")
    fi
  done
  for radius in 0 4 8 12; do
    if [[ "$radius" == "$cur_radius" ]]; then marker="●"; else marker="○"; fi
    menu+=("$marker $radius px — border radius")
  done

  local sel choice
  sel="$(printf '%s\n' "${menu[@]}" | wmenu -i -l 16 -p "theme / radius" \
    -f "JetBrainsMono Nerd Font 11" \
    -N "$fg" -n "$bg" -M "$sel_fg" -m "$sel_bg" -S "$accent" -s "$bg" 2>/dev/null)" || return 1
  [[ -n "$sel" ]] || return 1
  choice="$(printf '%s\n' "$sel" | awk '{print $2}')"
  if [[ "$sel" == *"border radius"* ]]; then
    if [[ "$choice" =~ ^(0|4|8|12)$ ]] && command -v vmwm-radius >/dev/null 2>&1; then
      vmwm-radius "$choice" >/dev/null 2>&1 || true
    fi
    return 0
  fi
  if [[ -d "$THEMES_DIR/$choice" ]]; then
    printf '%s\n' "$choice"
    return 0
  fi
  return 1
}

arg="${1:-next}"
case "$arg" in
  -h|--help|help) usage; exit 0 ;;
  list) printf '%s\n' "${THEME_LIST[@]}"; exit 0 ;;
  current|status) current_theme; exit 0 ;;
esac

if [[ "$arg" == "pick" || "$arg" == "menu" ]]; then
  picked="$(pick_theme)" || exit 0
  [[ -n "$picked" ]] || exit 0
  if [[ "$picked" == "$(current_theme)" ]]; then
    log "theme already '$picked'"
    exit 0
  fi
  arg="$picked"
fi

cur="$(current_theme)"
idx=0
for i in "${!THEME_LIST[@]}"; do
  [[ "${THEME_LIST[$i]}" == "$cur" ]] && idx=$i
done
n="${#THEME_LIST[@]}"
case "$arg" in
  next) target="${THEME_LIST[$(((idx + 1) % n))]}" ;;
  prev) target="${THEME_LIST[$(((idx - 1 + n) % n))]}" ;;
  *)
    if [[ -d "$THEMES_DIR/$arg" ]]; then
      target="$arg"
    else
      echo "vmwm-hypr-theme: unknown theme '$arg'" >&2
      usage >&2
      exit 2
    fi
    ;;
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
    /^[[:space:]]*\[+(lockscreen|desktop_widgets|dock|bar)/ { skip = 1; next }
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

# 5) Show a small theme card with the wallpaper thumbnail as preview/feedback.
if command -v notify-send >/dev/null 2>&1; then
  title="$(theme_field "$target" title "$target")"
  desc="$(theme_field "$target" description "switched")"
  notify-send -a "VMWM Theme" -i "$src/wallpaper.png" -t 2500 \
    "Theme · $title" "${desc:-switched}" >/dev/null 2>&1 || true
fi

log "theme set to '$target' ($mode)"
