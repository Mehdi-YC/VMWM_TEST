#!/usr/bin/env bash
# VMWM portable installer — Hyprland + Noctalia lab desktop on a real machine.
#
# Supports Arch Linux (pacman) and Fedora (dnf). Everything is installed
# user-level: configs in ~/.config, scripts in ~/.local/bin, themes and
# wallpapers in ~/.local/share/vmwm, Wayland sessions in
# ~/.local/share/wayland-sessions. Sudo is only needed for packages,
# --with-ly and the optional --extra-wms SomeWM install into /usr/local.
#
# Usage: ./install.sh [options]
#   --no-packages     skip distro package installation
#   --no-configs      skip configs / scripts / themes installation
#   --minimal         skip optional stacks (Thunar stack + container tools)
#   --extra-wms       also install Wayfire + Noctalia, SomeWM and minimal dwl
#                     (dwl + dwlb bar + wmenu search, no Noctalia)
#   --theme NAME      initial creativity theme (hacker|bw|simple|old-era|
#                     default, default: bw; the Hyprland login entry always
#                     opens in bw and themes switch live inside)
#   --monitor NAME    force the Noctalia output connector (default: detected
#                     from Hyprland/DRM, fallback eDP-1)
#   --kb-layout L     override the keyboard layout (default: fr)
#   --kb-variant V    override the keyboard variant (default: azerty; empty
#                     string clears it: --kb-variant= )
#   --with-ly         install/configure the Ly TUI display manager and
#                     register the sessions system-wide
#   --yes, -y         do not ask for confirmation
#   --dry-run         print what would be done, change nothing
#   -h, --help        show this help

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"

DO_PACKAGES=1
DO_CONFIGS=1
MINIMAL=0
EXTRA_WMS=0
WITH_LY=0
ASSUME_YES=0
DRY_RUN=0
THEME="bw"
MONITOR=""
KB_LAYOUT="fr"
KB_VARIANT="azerty"
KB_LAYOUT_SET=0
KB_VARIANT_SET=0

CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN="${XDG_BIN_HOME:-$HOME/.local/bin}"
SHARE="$DATA/vmwm"

if [[ -t 1 ]]; then
  C_INFO=$'\e[36m'; C_WARN=$'\e[33m'; C_ERR=$'\e[31m'; C_OFF=$'\e[0m'
else
  C_INFO=""; C_WARN=""; C_ERR=""; C_OFF=""
fi
info() { printf '%s==>%s %s\n' "$C_INFO" "$C_OFF" "$*"; }
warn() { printf '%s[!]%s %s\n' "$C_WARN" "$C_OFF" "$*" >&2; }
die()  { printf '%serror:%s %s\n' "$C_ERR" "$C_OFF" "$*" >&2; exit 1; }

usage() { sed -n '2,28p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --no-packages) DO_PACKAGES=0 ;;
    --no-configs)  DO_CONFIGS=0 ;;
    --minimal)     MINIMAL=1 ;;
    --extra-wms)   EXTRA_WMS=1 ;;
    --with-ly)     WITH_LY=1 ;;
    --theme)       THEME="${2:?missing value for --theme}"; shift ;;
    --theme=*)     THEME="${1#*=}" ;;
    --monitor)     MONITOR="${2:?missing value for --monitor}"; shift ;;
    --monitor=*)   MONITOR="${1#*=}" ;;
    --kb-layout)   KB_LAYOUT="${2:?missing value for --kb-layout}"; KB_LAYOUT_SET=1; shift ;;
    --kb-layout=*) KB_LAYOUT="${1#*=}"; KB_LAYOUT_SET=1 ;;
    --kb-variant)  KB_VARIANT="${2:?missing value for --kb-variant}"; KB_VARIANT_SET=1; shift ;;
    --kb-variant=*) KB_VARIANT="${1#*=}"; KB_VARIANT_SET=1 ;;
    --yes|-y)      ASSUME_YES=1 ;;
    --dry-run)     DRY_RUN=1 ;;
    -h|--help)     usage; exit 0 ;;
    *)             die "unknown option: $1 (see --help)" ;;
  esac
  shift
done

case "$THEME" in
  hacker|bw|simple|old-era|default) ;;
  *) die "--theme must be one of: hacker, bw, simple, old-era, default" ;;
esac

# A non-fr layout without an explicit --kb-variant means no variant.
if [[ "$KB_LAYOUT_SET" -eq 1 && "$KB_VARIANT_SET" -eq 0 && "$KB_LAYOUT" != "fr" ]]; then
  KB_VARIANT=""
fi

[[ -f "$REPO_DIR/configs/hypr/hyprland.lua" ]] || die "run install.sh from the VMWM_TEST repository root"

# ---------------------------------------------------------------------------
# Distribution / package manager detection
# ---------------------------------------------------------------------------
OS_ID=""; OS_LIKE=""; OS_NAME="unknown"
if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  OS_ID="${ID:-}"; OS_LIKE="${ID_LIKE:-}"; OS_NAME="${PRETTY_NAME:-${NAME:-$ID}}"
fi

PM=""
case " $OS_ID $OS_LIKE " in
  *arch*|*" archlinux "*) PM="pacman" ;;
  *fedora*|*rhel*|*centos*) PM="dnf" ;;
esac
if [[ -z "$PM" ]]; then
  if command -v pacman >/dev/null 2>&1; then PM="pacman"
  elif command -v dnf >/dev/null 2>&1; then PM="dnf"; fi
fi

if [[ "$DO_PACKAGES" -eq 1 && -z "$PM" ]]; then
  die "unsupported distribution (${OS_NAME}). Supported: Arch Linux (pacman), Fedora (dnf). Use --no-packages to only install configs/scripts."
fi

SUDO=""
if [[ $EUID -ne 0 && "$DO_PACKAGES" -eq 1 ]]; then
  command -v sudo >/dev/null 2>&1 || die "sudo is required to install packages"
  SUDO="sudo"
fi

# ---------------------------------------------------------------------------
# Package lists
# ---------------------------------------------------------------------------
if [[ "$PM" == "pacman" ]]; then
  CORE_PKGS=(hyprland xdg-desktop-portal-hyprland noctalia foot fish starship
             htop fastfetch git curl grim slurp wl-clipboard unzip)
  FONT_PKGS=(ttf-jetbrains-mono-nerd ttf-dejavu noto-fonts)
  APP_PKGS=(yazi helix rustup)
  THUNAR_PKGS=(thunar gvfs tumbler thunar-volman xdg-utils)
  TOOL_PKGS=(opencode podman podman-compose lazydocker ripgrep)
  WM_PKGS=(wayfire xorg-xwayland)
  DWL_PKGS=(make pkgconf gcc git wmenu tllist wlroots0.20 wayland-protocols
            wayland libinput libxkbcommon pixman fcft swaybg)
  SOMEWM_PKGS=(base-devel git meson ninja pkgconf luajit lua51-lgi cairo pango
               gdk-pixbuf2 librsvg glib2 dbus wayland wayland-protocols
               libinput libxkbcommon pixman libdrm seatd libdisplay-info
               libliftoff hwdata mesa libglvnd lcms2 xorg-xwayland libxcb
               xcb-util xcb-util-wm xcb-util-renderutil xcb-util-errors
               udiskie libappindicator-gtk3)
  LY_PKG=(ly)
else
  CORE_PKGS=(hyprland xdg-desktop-portal-hyprland noctalia foot fish starship
             htop fastfetch git curl grim slurp wl-clipboard unzip)
  FONT_PKGS=(jetbrains-mono-fonts-all dejavu-sans-fonts google-noto-sans-fonts)
  APP_PKGS=(helix rustup)
  THUNAR_PKGS=(thunar gvfs tumbler thunar-volman xdg-utils)
  TOOL_PKGS=(podman podman-compose ripgrep)
  WM_PKGS=(wayfire xorg-x11-server-Xwayland)
  DWL_PKGS=(gcc make pkgconf-pkg-config git wmenu tllist-devel
            wlroots-devel wayland-devel wayland-protocols-devel libinput-devel
            libxkbcommon-devel pixman-devel fcft-devel swaybg)
  SOMEWM_PKGS=(gcc make git meson ninja-build pkgconf-pkg-config luajit
               luajit-devel lua-lgi cairo-devel pango-devel gdk-pixbuf2-devel
               librsvg2-devel glib2-devel dbus-devel wayland-devel
               wayland-protocols-devel libdrm-devel libinput-devel
               libxkbcommon-devel mesa-libgbm-devel libglvnd-egl-devel
               libglvnd-gles-devel pixman-devel systemd-devel libseat-devel
               libdisplay-info-devel libliftoff-devel lcms2-devel hwdata
               xorg-x11-server-Xwayland xorg-x11-server-Xwayland-devel
               libxcb-devel xcb-util-devel xcb-util-wm-devel
               xcb-util-renderutil-devel xcb-util-errors-devel
               udiskie libappindicator-gtk3)
  LY_PKG=(ly)
fi

MISSING_PKGS=()
install_pkgs() {
  local -a pkgs=("$@")
  [[ ${#pkgs[@]} -eq 0 ]] && return 0
  if [[ "$DRY_RUN" -eq 1 ]]; then
    info "would install ($PM): ${pkgs[*]}"
    return 0
  fi
  if [[ "$PM" == "pacman" ]]; then
    if $SUDO pacman -S --needed --noconfirm "${pkgs[@]}"; then return 0; fi
  else
    if $SUDO dnf install -y "${pkgs[@]}"; then return 0; fi
  fi
  # Batch failed (one package unavailable): retry one by one so the rest install.
  local p
  for p in "${pkgs[@]}"; do
    if [[ "$PM" == "pacman" ]]; then
      $SUDO pacman -S --needed --noconfirm "$p" >/dev/null 2>&1 || { warn "package unavailable: $p"; MISSING_PKGS+=("$p"); }
    else
      $SUDO dnf install -y "$p" >/dev/null 2>&1 || { warn "package unavailable: $p"; MISSING_PKGS+=("$p"); }
    fi
  done
}

github_asset() { # <owner/repo> <regex>
  curl -fsSL "https://api.github.com/repos/$1/releases/latest" 2>/dev/null \
    | grep -o '"browser_download_url": *"[^"]*"' \
    | cut -d'"' -f4 \
    | grep -E "$2" | head -1
}

install_opencode() {
  command -v opencode >/dev/null 2>&1 && return 0
  local arch url tmp bin
  case "$(uname -m)" in
    x86_64|amd64) arch="x64" ;;
    aarch64|arm64) arch="arm64" ;;
    *) warn "opencode: unsupported architecture $(uname -m)"; return 1 ;;
  esac
  url="$(github_asset anomalyco/opencode "opencode-linux-${arch}\\.tar\\.gz$" || true)"
  if [[ -z "$url" ]]; then warn "opencode: no release asset found"; return 1; fi
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would download opencode: $url -> $BIN/opencode"; return 0; fi
  tmp="$(mktemp -d)"
  if curl -fsSL "$url" -o "$tmp/opencode.tgz" && tar -xzf "$tmp/opencode.tgz" -C "$tmp"; then
    bin="$(find "$tmp" -type f -name opencode | head -1)"
    if [[ -n "$bin" ]]; then
      install -Dm755 "$bin" "$BIN/opencode"
      info "installed opencode -> $BIN/opencode"
    else
      warn "opencode: binary not found in archive"
    fi
  else
    warn "opencode: download failed ($url)"
  fi
  rm -rf "$tmp"
}

install_lazydocker() {
  command -v lazydocker >/dev/null 2>&1 && return 0
  local arch url tmp bin
  case "$(uname -m)" in
    x86_64|amd64) arch="x86_64" ;;
    aarch64|arm64) arch="arm64" ;;
    armv7l) arch="armv7" ;;
    *) warn "lazydocker: unsupported architecture $(uname -m)"; return 1 ;;
  esac
  url="$(github_asset jesseduffield/lazydocker "Linux_${arch}\\.tar\\.gz$" || true)"
  if [[ -z "$url" ]]; then warn "lazydocker: no release asset found"; return 1; fi
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would download lazydocker: $url -> $BIN/lazydocker"; return 0; fi
  tmp="$(mktemp -d)"
  if curl -fsSL "$url" -o "$tmp/lazydocker.tgz" && tar -xzf "$tmp/lazydocker.tgz" -C "$tmp"; then
    bin="$(find "$tmp" -type f -name lazydocker | head -1)"
    if [[ -n "$bin" ]]; then
      install -Dm755 "$bin" "$BIN/lazydocker"
      info "installed lazydocker -> $BIN/lazydocker"
    else
      warn "lazydocker: binary not found in archive"
    fi
  else
    warn "lazydocker: download failed ($url)"
  fi
  rm -rf "$tmp"
}

install_starship() {
  command -v starship >/dev/null 2>&1 && return 0
  local arch url tmp bin
  case "$(uname -m)" in
    x86_64|amd64) arch="x86_64" ;;
    aarch64|arm64) arch="aarch64" ;;
    *) warn "starship: unsupported architecture $(uname -m)"; return 1 ;;
  esac
  url="$(github_asset starship/starship "starship-${arch}-unknown-linux-musl\\.tar\\.gz$" || true)"
  if [[ -z "$url" ]]; then warn "starship: no release asset found"; return 1; fi
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would download starship: $url -> $BIN/starship"; return 0; fi
  tmp="$(mktemp -d)"
  if curl -fsSL "$url" -o "$tmp/starship.tgz" && tar -xzf "$tmp/starship.tgz" -C "$tmp"; then
    bin="$(find "$tmp" -type f -name starship | head -1)"
    if [[ -n "$bin" ]]; then
      install -Dm755 "$bin" "$BIN/starship"
      info "installed starship -> $BIN/starship"
    else
      warn "starship: binary not found in archive"
    fi
  else
    warn "starship: download failed ($url)"
  fi
  rm -rf "$tmp"
}

install_yazi() {
  command -v yazi >/dev/null 2>&1 && return 0
  command -v unzip >/dev/null 2>&1 || { warn "yazi: not packaged and unzip is missing (see https://github.com/sxyazi/yazi/releases)"; return 1; }
  local arch url tmp
  case "$(uname -m)" in
    x86_64|amd64) arch="x86_64" ;;
    aarch64|arm64) arch="aarch64" ;;
    *) warn "yazi: unsupported architecture $(uname -m)"; return 1 ;;
  esac
  url="$(github_asset sxyazi/yazi "yazi-${arch}-unknown-linux-gnu\\.zip$" || true)"
  if [[ -z "$url" ]]; then warn "yazi: no release asset found"; return 1; fi
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would download yazi: $url -> $BIN/yazi"; return 0; fi
  tmp="$(mktemp -d)"
  if curl -fsSL "$url" -o "$tmp/yazi.zip" && unzip -q "$tmp/yazi.zip" -d "$tmp"; then
    local f
    for f in yazi ya; do
      local bin; bin="$(find "$tmp" -type f -name "$f" | head -1)"
      [[ -n "$bin" ]] && install -Dm755 "$bin" "$BIN/$f"
    done
    info "installed yazi -> $BIN/yazi"
  else
    warn "yazi: download failed ($url)"
  fi
  rm -rf "$tmp"
}

install_bun() {
  if command -v bun >/dev/null 2>&1 && [[ "$(bun --version 2>/dev/null)" == 1.5.* ]]; then return 0; fi
  command -v unzip >/dev/null 2>&1 || { warn "bun: unzip is missing"; return 1; }
  local arch tmp
  case "$(uname -m)" in
    x86_64|amd64) arch="x64" ;;
    aarch64|arm64) arch="aarch64" ;;
    *) warn "bun: unsupported architecture $(uname -m)"; return 1 ;;
  esac
  local url="https://github.com/oven-sh/bun/releases/download/bun-v1.5.0/bun-linux-${arch}.zip"
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would download bun 1.5.0: $url -> $BIN/bun"; return 0; fi
  tmp="$(mktemp -d)"
  if curl -fsSL "$url" -o "$tmp/bun.zip" && unzip -q "$tmp/bun.zip" -d "$tmp"; then
    local bin; bin="$(find "$tmp" -type f -name bun | head -1)"
    if [[ -n "$bin" ]]; then
      install -Dm755 "$bin" "$BIN/bun"
      ln -sf bun "$BIN/bunx"
      info "installed bun 1.5.0 -> $BIN/bun"
    else
      warn "bun: binary not found in archive"
    fi
  else
    warn "bun: download failed ($url)"
  fi
  rm -rf "$tmp"
}

install_somewm() {
  command -v somewm >/dev/null 2>&1 && return 0
  local tag="${SOMEWM_TAG:-v2.1.0}" src
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would build SomeWM $tag from source (https://somewm.org/docs/getting-started/installation)"; return 0; fi
  src="$(mktemp -d)"
  if git clone --depth 1 --branch "$tag" https://github.com/trip-zip/somewm "$src/somewm" \
     && (cd "$src/somewm" && make) \
     && (cd "$src/somewm" && ${SUDO:-sudo} make install); then
    info "installed SomeWM $tag -> /usr/local/bin/somewm"
  else
    warn "SomeWM build failed; see https://somewm.org/docs/getting-started/installation"
  fi
  rm -rf "$src"
}

install_ladybird() {
  command -v ladybird >/dev/null 2>&1 && return 0
  case "$(uname -m)" in
    x86_64|amd64) ;;
    *) warn "ladybird: AppImage is x86_64 only (arch $(uname -m))"; return 1 ;;
  esac
  local url="https://download.ladybird.org/linux/2026.51.2/ladybird-2026.51.2-Linux-x86_64.AppImage"
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would download ladybird: $url -> $BIN/ladybird"; return 0; fi
  local tmp; tmp="$(mktemp -d)"
  if curl -fsSL "$url" -o "$tmp/ladybird.AppImage"; then
    install -Dm755 "$tmp/ladybird.AppImage" "$BIN/ladybird"
    mkdir -p "$DATA/applications"
    cat > "$DATA/applications/ladybird.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Ladybird
Comment=Web browser
Exec=ladybird %U
Icon=applications-internet
Terminal=false
Categories=Network;WebBrowser;
MimeType=text/html;x-scheme-handler/http;x-scheme-handler/https;
EOF
    info "installed ladybird -> $BIN/ladybird"
  else
    warn "ladybird: download failed ($url)"
  fi
  rm -rf "$tmp"
}

# ---------------------------------------------------------------------------
# Confirmation
# ---------------------------------------------------------------------------
if [[ "$ASSUME_YES" -eq 0 && "$DRY_RUN" -eq 0 ]]; then
  printf 'Install VMWM on %s (%s)%s? [Y/n] ' "$OS_NAME" "${PM:-no package manager}" \
    "$([[ "$DO_PACKAGES" -eq 1 ]] && printf ' + packages' || printf ' (configs only)')"
  read -r answer
  case "${answer:-y}" in
    y|Y|yes|YES) ;;
    *) echo "Aborted."; exit 0 ;;
  esac
fi

# ---------------------------------------------------------------------------
# 1) Packages
# ---------------------------------------------------------------------------
if [[ "$DO_PACKAGES" -eq 1 ]]; then
  info "installing packages with $PM"
  install_pkgs "${CORE_PKGS[@]}"
  install_pkgs "${FONT_PKGS[@]}"
  install_pkgs "${APP_PKGS[@]}"
  if [[ "$MINIMAL" -eq 0 ]]; then
    install_pkgs "${THUNAR_PKGS[@]}"
    install_pkgs "${TOOL_PKGS[@]}"
  fi
  if [[ "$EXTRA_WMS" -eq 1 ]]; then
    install_pkgs "${WM_PKGS[@]}"
    install_pkgs "${DWL_PKGS[@]}"
    install_pkgs "${SOMEWM_PKGS[@]}"
  fi
  if [[ "$WITH_LY" -eq 1 ]]; then
    install_pkgs "${LY_PKG[@]}"
  fi

  # Upstream fallbacks for tools not packaged (typically Fedora)
  if [[ "$MINIMAL" -eq 0 ]]; then
    install_opencode || true
    install_lazydocker || true
  fi
  install_starship || true
  install_yazi || true
  install_ladybird || true
  install_bun || true
  if [[ "$EXTRA_WMS" -eq 1 ]]; then
    install_somewm || true
  fi

  if [[ ${#MISSING_PKGS[@]} -gt 0 ]]; then
    warn "some packages were unavailable on ${OS_NAME}: ${MISSING_PKGS[*]}"
    case " ${MISSING_PKGS[*]} " in
      *" noctalia "*|*" hyprland "*)
        warn "if Hyprland/Noctalia are missing, enable a COPR on Fedora: sudo dnf copr enable lionheartp/Hyprland && sudo dnf install hyprland xdg-desktop-portal-hyprland noctalia-git" ;;
    esac
  fi
else
  info "skipping package installation (--no-packages)"
fi

# ---------------------------------------------------------------------------
# 2) Configs, scripts, themes (user-level)
# ---------------------------------------------------------------------------
detect_monitor() {
  local m=""
  if command -v hyprctl >/dev/null 2>&1; then
    m="$(hyprctl monitors -j 2>/dev/null | sed -n 's/.*"name": *"\([^"]*\)".*/\1/p' | head -1 || true)"
  fi
  if [[ -z "$m" ]]; then
    local d status name
    for d in /sys/class/drm/card*-*/status; do
      [[ -r "$d" ]] || continue
      status="$(cat "$d" 2>/dev/null || true)"
      [[ "$status" == "connected" ]] || continue
      name="$(basename "$(dirname "$d")")"
      name="${name#card*-}"
      if [[ "$name" != Writeback* ]]; then m="$name"; break; fi
    done
  fi
  printf '%s\n' "${m:-eDP-1}"
}

backup_and_install() { # <src> <dest> [mode]
  local src="$1" dest="$2" mode="${3:-644}"
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would install $dest"; return 0; fi
  mkdir -p "$(dirname "$dest")"
  if [[ -e "$dest" ]] && ! cmp -s "$src" "$dest"; then
    cp -a "$dest" "$dest.bak.$STAMP"
    info "backed up $dest -> $dest.bak.$STAMP"
  fi
  install -m "$mode" "$src" "$dest"
}

write_wayland_session() { # <file> <name> <comment> <exec>
  local file="$1" name="$2" comment="$3" exec_line="$4"
  if [[ "$DRY_RUN" -eq 1 ]]; then info "would write session $file"; return 0; fi
  mkdir -p "$DATA/wayland-sessions"
  cat > "$file" <<EOF
[Desktop Entry]
Name=$name
Comment=$comment
Exec=$exec_line
Type=Application
DesktopNames=Hyprland
Keywords=tiling;wayland;compositor;vmwm;creativity;
EOF
  chmod 644 "$file"
}

install_user_files() {
  info "installing VMWM user files (configs: $CFG, bin: $BIN, share: $SHARE)"
  if [[ -z "$MONITOR" ]]; then MONITOR="$(detect_monitor)"; fi
  info "Noctalia lock-screen output connector: $MONITOR"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    info "would copy wallpapers/themes to $SHARE, scripts to $BIN, configs to $CFG"
    return 0
  fi

  mkdir -p "$BIN" "$CFG" "$SHARE/wallpapers" "$SHARE/creativity/themes" \
           "$SHARE/default-configs" "$DATA/wayland-sessions"

  # Wallpapers + creativity themes (retarget lock-screen output to this machine)
  cp -a "$REPO_DIR/shared/wallpapers/." "$SHARE/wallpapers/"
  cp -a "$REPO_DIR/creativity/themes/." "$SHARE/creativity/themes/"
  find "$SHARE/creativity/themes" -name 'noctalia-settings.toml' -exec \
    sed -i "s/output = \"Virtual-1\"/output = \"$MONITOR\"/g" {} +

  # Scripts (user-level; they auto-detect ~/.local/share/vmwm)
  install -m755 "$REPO_DIR/configs/bin/vmwm-session"       "$BIN/vmwm-session"
  install -m755 "$REPO_DIR/configs/bin/vmwm-autostart"     "$BIN/vmwm-autostart"
  install -m755 "$REPO_DIR/creativity/theme-switcher.sh"   "$BIN/vmwm-hypr-theme"
  install -m755 "$REPO_DIR/configs/bin/vmwm-radius"        "$BIN/vmwm-radius"
  install -m755 "$REPO_DIR/configs/bin/vmwm-noctalia-state" "$BIN/vmwm-noctalia-state"
  install -m755 "$REPO_DIR/configs/bin/vmwm-dwl-start"     "$BIN/vmwm-dwl-start"

  # Main configs (existing files are backed up with .bak.<timestamp>)
  backup_and_install "$REPO_DIR/configs/hypr/hyprland.lua"          "$CFG/hypr/hyprland.lua"
  backup_and_install "$REPO_DIR/configs/noctalia/settings.toml"     "$CFG/noctalia/settings.toml"
  backup_and_install "$REPO_DIR/configs/noctalia/palettes/vmwm.json" "$CFG/noctalia/palettes/vmwm.json"
  backup_and_install "$REPO_DIR/configs/foot/foot.ini"              "$CFG/foot/foot.ini"
  backup_and_install "$REPO_DIR/configs/starship.toml"              "$CFG/starship.toml"
  backup_and_install "$REPO_DIR/configs/wayfire.ini"                 "$CFG/wayfire.ini"
  backup_and_install "$REPO_DIR/configs/somewm/rc.lua"               "$CFG/somewm/rc.lua"
  if [[ "$DRY_RUN" -eq 0 && -f "$CFG/wayfire.ini" ]]; then
    sed -i "s|/usr/local/bin/vmwm-autostart|$BIN/vmwm-autostart|g" "$CFG/wayfire.ini"
  fi
  backup_and_install "$REPO_DIR/configs/yazi/yazi.toml"             "$CFG/yazi/yazi.toml"
  backup_and_install "$REPO_DIR/configs/yazi/theme.toml"            "$CFG/yazi/theme.toml"
  backup_and_install "$REPO_DIR/configs/gtk-3.0/settings.ini"       "$CFG/gtk-3.0/settings.ini"
  backup_and_install "$REPO_DIR/configs/gtk-3.0/gtk.css"            "$CFG/gtk-3.0/gtk.css"
  mkdir -p "$SHARE/dwl-configs"
  backup_and_install "$REPO_DIR/configs/dwl/config.h"               "$SHARE/dwl-configs/dwl-config.h"
  backup_and_install "$REPO_DIR/configs/dwlb/config.h"              "$SHARE/dwl-configs/dwlb-config.h"

  # Pristine copies so `vmwm-session hyprland` can reset to the main defaults
  install -m644 "$CFG/hypr/hyprland.lua"          "$SHARE/default-configs/hyprland.lua"
  install -m644 "$CFG/foot/foot.ini"              "$SHARE/default-configs/foot.ini"
  install -m644 "$CFG/starship.toml"              "$SHARE/default-configs/starship.toml"
  install -m644 "$CFG/yazi/theme.toml"            "$SHARE/default-configs/yazi-theme.toml"
  install -m644 "$CFG/noctalia/settings.toml"     "$SHARE/default-configs/noctalia-settings.toml"
  install -m644 "$CFG/noctalia/palettes/vmwm.json" "$SHARE/default-configs/vmwm.json"
  install -m644 "$CFG/gtk-3.0/settings.ini"       "$SHARE/default-configs/gtk3-settings.ini"
  install -m644 "$CFG/gtk-3.0/gtk.css"            "$SHARE/default-configs/gtk3.css"

  # Keyboard layout (default fr/azerty; --kb-layout/--kb-variant override)
  # applied to the main config, the pristine copy and every theme config.
  local f
  for f in "$CFG/hypr/hyprland.lua" "$SHARE/default-configs/hyprland.lua" \
           "$SHARE"/creativity/themes/*/hyprland.lua; do
    [[ -f "$f" ]] || continue
    sed -i -E "s/kb_layout = \"[a-zA-Z0-9_-]*\"/kb_layout = \"$KB_LAYOUT\"/" "$f"
    sed -i -E "s/kb_variant = \"[a-zA-Z0-9_-]*\"/kb_variant = \"$KB_VARIANT\"/" "$f"
  done

  # Apply the requested initial theme (default = keep the main configs)
  if [[ "$THEME" != "default" && -d "$SHARE/creativity/themes/$THEME" ]]; then
    local src="$SHARE/creativity/themes/$THEME"
    install -m644 "$src/hyprland.lua"          "$CFG/hypr/hyprland.lua"
    install -m644 "$src/foot.ini"              "$CFG/foot/foot.ini"
    install -m644 "$src/starship.toml"         "$CFG/starship.toml"
    install -m644 "$src/yazi-theme.toml"       "$CFG/yazi/theme.toml"
    install -m644 "$src/palette.json"          "$CFG/noctalia/palettes/$THEME.json"
    install -m644 "$src/noctalia-settings.toml" "$CFG/noctalia/settings.toml"
    [[ -f "$src/gtk-3.0/settings.ini" ]] && install -m644 "$src/gtk-3.0/settings.ini" "$CFG/gtk-3.0/settings.ini"
    [[ -f "$src/gtk-3.0/gtk.css" ]] && install -m644 "$src/gtk-3.0/gtk.css" "$CFG/gtk-3.0/gtk.css"
    mkdir -p "$CFG/vmwm-creativity"
    printf '%s\n' "$THEME" > "$CFG/vmwm-creativity/theme"
    info "active creativity theme: $THEME"
  else
    rm -f "$CFG/vmwm-creativity/theme"
  fi

  # Create the shared corner-radius stylesheet (0/4/8/12 px, default 8) so the
  # GTK theme's @import works right away; the script also applies the saved
  # radius to Hyprland and Noctalia when a session is running.
  "$BIN/vmwm-radius" apply >/dev/null 2>&1 || true

  # fish: PATH, starship prompt, podman Docker socket for lazydocker
  local fish_cfg="$CFG/fish/config.fish"
  mkdir -p "$CFG/fish"
  if ! grep -q ">>> vmwm-lab >>>" "$fish_cfg" 2>/dev/null; then
    {
      echo ""
      echo "# >>> vmwm-lab >>>"
      echo "fish_add_path -g ~/.local/bin"
      if ! grep -q "starship init fish" "$fish_cfg" 2>/dev/null; then
        echo "if status is-interactive"
        echo "    starship init fish | source"
        echo "end"
      fi
      echo 'set -l _vmwm_uid (id -u)'
      echo 'if test -S /run/user/$_vmwm_uid/podman/podman.sock'
      echo '    set -gx DOCKER_HOST "unix:///run/user/$_vmwm_uid/podman/podman.sock"'
      echo 'end'
      echo "# <<< vmwm-lab <<<"
    } >> "$fish_cfg"
    info "fish: added vmwm-lab block to $fish_cfg"
  fi

  # User-level Wayland sessions (Ly picks these up when configured by --with-ly):
  # a single "Hyprland" entry that starts in bw and switches themes live.
  rm -f "$DATA/wayland-sessions"/vmwm-hyprland*.desktop
  write_wayland_session "$DATA/wayland-sessions/vmwm-hyprland.desktop" \
    "Hyprland" "VMWM Hyprland session — starts in the bw theme; switch live with Super+Alt+T or the palette icon" \
    "$BIN/vmwm-session hyprland bw"
  if [[ "$EXTRA_WMS" -eq 1 ]]; then
    # Build dwl + dwlb from the pinned upstream revisions with the lab configs.
    info "building minimal dwl + dwlb (pinned upstream, lab config)"
    if DWL_CONFIG_DIR="$REPO_DIR/configs" DWL_SKIP_PKGS=1 DWL_BINDIR="$BIN" \
         bash "$REPO_DIR/scripts/dwl-build-inner.sh"; then
      info "dwl + dwlb installed in $BIN"
    elif [[ "$PM" == "pacman" && "$(uname -m)" == "x86_64" ]] \
         && [[ -x "$REPO_DIR/prebuilt/x86_64/dwl" && -x "$REPO_DIR/prebuilt/x86_64/dwlb" ]]; then
      warn "dwl/dwlb build failed; installing the tested Arch x86_64 prebuilt binaries"
      install -Dm755 "$REPO_DIR/prebuilt/x86_64/dwl"  "$BIN/dwl"
      install -Dm755 "$REPO_DIR/prebuilt/x86_64/dwlb" "$BIN/dwlb"
    else
      warn "dwl/dwlb build failed (dwl session will not start; see message above)"
    fi
    write_wayland_session "$DATA/wayland-sessions/vmwm-dwl.desktop" \
      "dwl (minimal)" "VMWM minimal dwl session — dwlb bar + wmenu search (no Noctalia)" \
      "$BIN/vmwm-session dwl"
    # write_wayland_session defaults to Hyprland desktop names; fix that.
    if [[ "$DRY_RUN" -eq 0 ]]; then
      sed -i 's/^DesktopNames=.*/DesktopNames=dwl;wlroots/' "$DATA/wayland-sessions/vmwm-dwl.desktop"
      sed -i 's/^Keywords=.*/Keywords=tiling;wayland;compositor;vmwm;dwl;minimal;/' "$DATA/wayland-sessions/vmwm-dwl.desktop"
    fi
    write_wayland_session "$DATA/wayland-sessions/vmwm-wayfire.desktop" \
      "Wayfire" "VMWM Wayfire session — Noctalia shell" \
      "$BIN/vmwm-session wayfire"
    write_wayland_session "$DATA/wayland-sessions/vmwm-somewm.desktop" \
      "SomeWM" "VMWM SomeWM session — AwesomeWM-style Lua desktop" \
      "$BIN/vmwm-session somewm"
    if [[ "$DRY_RUN" -eq 0 ]]; then
      sed -i 's/^DesktopNames=.*/DesktopNames=Wayfire;wlroots/' "$DATA/wayland-sessions/vmwm-wayfire.desktop"
      sed -i 's/^Keywords=.*/Keywords=tiling;wayland;compositor;vmwm;wayfire;/' "$DATA/wayland-sessions/vmwm-wayfire.desktop"
      sed -i 's/^DesktopNames=.*/DesktopNames=somewm/' "$DATA/wayland-sessions/vmwm-somewm.desktop"
      sed -i 's/^Keywords=.*/Keywords=tiling;wayland;compositor;vmwm;somewm;/' "$DATA/wayland-sessions/vmwm-somewm.desktop"
    fi
  fi
  info "Wayland sessions written to $DATA/wayland-sessions"
}

if [[ "$DO_CONFIGS" -eq 1 ]]; then
  install_user_files
else
  info "skipping configs installation (--no-configs)"
fi

# ---------------------------------------------------------------------------
# 3) Podman user socket (Docker-compatible API for lazydocker/podman-compose)
# ---------------------------------------------------------------------------
if [[ "$DO_PACKAGES" -eq 1 && "$MINIMAL" -eq 0 ]]; then
  if command -v podman >/dev/null 2>&1 && command -v systemctl >/dev/null 2>&1; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      info "would enable podman.socket (user)"
    elif systemctl --user enable --now podman.socket >/dev/null 2>&1; then
      info "podman.socket enabled (Docker-compatible socket for lazydocker)"
    else
      warn "could not enable podman.socket now; run: systemctl --user enable --now podman.socket"
    fi
  fi
fi

# ---------------------------------------------------------------------------
# 4) Optional: Ly TUI display manager (system-wide, needs sudo)
# ---------------------------------------------------------------------------
if [[ "$WITH_LY" -eq 1 ]]; then
  if ! command -v ly-dm >/dev/null 2>&1; then
    warn "ly is not installed (package unavailable on ${OS_NAME}); skipping Ly configuration"
  elif [[ "$DRY_RUN" -eq 1 ]]; then
    info "would configure /etc/ly/config.ini + enable ly@tty1 (mask getty@tty1)"
  else
    SUDO="${SUDO:-sudo}"
    if [[ ! -f /etc/ly/config.ini ]]; then
      warn "/etc/ly/config.ini not found; skipping Ly configuration"
    else
      $SUDO cp -a /etc/ly/config.ini "/etc/ly/config.ini.bak.$STAMP"
      if command -v localectl >/dev/null 2>&1; then
        $SUDO localectl set-keymap "$KB_LAYOUT" >/dev/null 2>&1 || true
        $SUDO localectl set-x11-keymap "$KB_LAYOUT" pc105 "$KB_VARIANT" >/dev/null 2>&1 || true
      fi
      local_sessions="/usr/share/wayland-sessions:/usr/local/share/wayland-sessions:$DATA/wayland-sessions"
      $SUDO sed -i \
        -e "s|^#\\?waylandsessions = .*|waylandsessions = $local_sessions|" \
        -e "s|^#\\?shell = true|shell = false|" \
        /etc/ly/config.ini
      if ! grep -q '^waylandsessions' /etc/ly/config.ini; then
        echo "waylandsessions = $local_sessions" | $SUDO tee -a /etc/ly/config.ini >/dev/null
      fi
      $SUDO systemctl daemon-reload
      $SUDO systemctl enable ly@tty1.service >/dev/null 2>&1 || warn "could not enable ly@tty1"
      $SUDO systemctl mask getty@tty1.service >/dev/null 2>&1 || true
      info "Ly configured: pick Hyprland at login (starts in bw; switch themes inside)"
    fi
  fi
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
echo
info "Done."
cat <<EOF
  Configs     : $CFG/{hypr,noctalia,foot,yazi,gtk-3.0,fish,somewm,starship.toml,wayfire.ini}
  Scripts     : $BIN/{vmwm-session,vmwm-autostart,vmwm-hypr-theme,vmwm-radius,vmwm-noctalia-state,vmwm-dwl-start}
  Themes      : $SHARE/creativity/themes  (active: $THEME)
  Sessions    : $DATA/wayland-sessions/vmwm-hyprland.desktop  (single "Hyprland" entry, starts in bw)
  Next steps  :
    1. Ensure $BIN is in your PATH (fish config already adds it).
    2. Log out, then pick "Hyprland" in your display manager, or run:
       $BIN/vmwm-session hyprland bw
    3. Switch themes live: vmwm-hypr-theme next   (or Super+Alt+T in Hyprland)
    4. Tools: thunar (Super+F), opencode, podman, podman-compose,
       lazydocker (DOCKER_HOST is set in fish when podman.socket is active)
  Ly display manager: re-run with --with-ly to add the sessions to Ly.
EOF
