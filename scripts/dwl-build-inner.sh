#!/usr/bin/env bash
# Build and install dwl + dwlb on the target machine (Arch or Fedora).
# Run from the repository (`scripts/dwl-build-inner.sh`) or from the lab VM
# with DWL_CONFIG_DIR pointing at a copy of configs/. `scripts/build-dwl.sh`
# uploads the configs and runs this inside a running VM.
#
# Environment:
#   DWL_CONFIG_DIR  directory containing dwl/config.h and dwlb/config.h
#   DWL_PREFIX      install prefix (default /usr/local)
#   DWL_BINDIR      install directory for the binaries (default $DWL_PREFIX/bin)
#   DWL_SKIP_PKGS   set to 1 to skip package installation (caller installed them)
#   DWL_VENDOR_DIR  directory containing vendored dwl/ and dwlb/ sources
#                   (default: ../vendor next to this script)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${DWL_CONFIG_DIR:-$SCRIPT_DIR/../configs}"
PREFIX="${DWL_PREFIX:-/usr/local}"
BINDIR="${DWL_BINDIR:-$PREFIX/bin}"
SKIP_PKGS="${DWL_SKIP_PKGS:-0}"

# Pinned upstream revisions tested with the lab configs (Arch wlroots 0.20).
DWL_REPO="https://codeberg.org/dwl/dwl.git"
DWL_COMMIT="666a0c4e029ca69d92b9239a9c6a722c517ac196"
DWLB_REPO="https://github.com/kolunmi/dwlb.git"
DWLB_COMMIT="48dbe00bdb98a1ae6a0e60558ce14503616aa759"

info() { printf '==> %s\n' "$*"; }
die()  { printf 'error: %s\n' "$*" >&2; exit 1; }

[[ -f "$CONFIG_DIR/dwl/config.h" ]]  || die "missing $CONFIG_DIR/dwl/config.h"
[[ -f "$CONFIG_DIR/dwlb/config.h" ]] || die "missing $CONFIG_DIR/dwlb/config.h"

if [[ "$SKIP_PKGS" != "1" ]]; then
  if command -v pacman >/dev/null 2>&1; then
    info "installing dwl/dwlb build + runtime packages (pacman)"
    sudo pacman -S --needed --noconfirm \
      make pkgconf gcc git wmenu tllist swaybg \
      wlroots0.20 wayland-protocols wayland libinput libxkbcommon pixman fcft \
      >/dev/null
  elif command -v dnf >/dev/null 2>&1; then
    info "installing dwl/dwlb build + runtime packages (dnf)"
    sudo dnf install -y \
      gcc make pkgconf-pkg-config git wmenu tllist-devel swaybg \
      wlroots-devel wayland-devel wayland-protocols-devel libinput-devel \
      libxkbcommon-devel pixman-devel fcft-devel >/dev/null
  else
    die "unsupported distribution (need pacman or dnf)"
  fi
fi

pkg-config --exists wlroots-0.20 || die "wlroots-0.20 development files are required for this dwl revision"

BUILD_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/vmwm-dwl"
mkdir -p "$BUILD_DIR"
VENDOR_DIR="${DWL_VENDOR_DIR:-$SCRIPT_DIR/../vendor}"

fetch_rev() { # <repo> <dir> <commit>
  local repo="$1" dir="$2" commit="$3"
  if [[ ! -d "$dir/.git" ]]; then
    info "cloning $(basename "$dir")"
    git clone -q "$repo" "$dir"
  fi
  if ! git -C "$dir" cat-file -e "$commit^{commit}" 2>/dev/null; then
    git -C "$dir" fetch -q origin "$commit" 2>/dev/null || git -C "$dir" fetch -q origin || true
  fi
  git -C "$dir" checkout -q "$commit" || die "cannot check out $commit in $dir"
  git -C "$dir" clean -fdq
}

if [[ -f "$VENDOR_DIR/dwl/dwl.c" && -f "$VENDOR_DIR/dwlb/dwlb.c" ]]; then
  info "using vendored dwl/dwlb sources ($VENDOR_DIR)"
  rm -rf "$BUILD_DIR/dwl" "$BUILD_DIR/dwlb"
  cp -a "$VENDOR_DIR/dwl" "$BUILD_DIR/dwl"
  cp -a "$VENDOR_DIR/dwlb" "$BUILD_DIR/dwlb"
else
  info "vendored sources not found; fetching pinned upstream revisions"
  fetch_rev "$DWL_REPO"  "$BUILD_DIR/dwl"  "$DWL_COMMIT"
  fetch_rev "$DWLB_REPO" "$BUILD_DIR/dwlb" "$DWLB_COMMIT"
fi

cp "$CONFIG_DIR/dwl/config.h"  "$BUILD_DIR/dwl/config.h"
cp "$CONFIG_DIR/dwlb/config.h" "$BUILD_DIR/dwlb/config.h"

info "building dwl"
make -C "$BUILD_DIR/dwl" clean >/dev/null 2>&1 || true
make -C "$BUILD_DIR/dwl" >/dev/null
info "building dwlb"
make -C "$BUILD_DIR/dwlb" clean >/dev/null 2>&1 || true
make -C "$BUILD_DIR/dwlb" >/dev/null

strip "$BUILD_DIR/dwl/dwl" "$BUILD_DIR/dwlb/dwlb" 2>/dev/null || true

install_pfx() {
  local src="$1" dest="$2"
  mkdir -p "$(dirname "$dest")" 2>/dev/null || true
  if [[ -w "$(dirname "$dest")" ]]; then
    install -m755 "$src" "$dest"
  else
    sudo install -Dm755 "$src" "$dest"
  fi
}
install_pfx "$BUILD_DIR/dwl/dwl"   "$BINDIR/dwl"
install_pfx "$BUILD_DIR/dwlb/dwlb" "$BINDIR/dwlb"
info "installed: $BINDIR/dwl ($(du -h "$BINDIR/dwl" | cut -f1)) and $BINDIR/dwlb ($(du -h "$BINDIR/dwlb" | cut -f1))"
