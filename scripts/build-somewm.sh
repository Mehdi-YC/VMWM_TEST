#!/usr/bin/env bash
# Build and install SomeWM (pinned upstream release) inside a running lab VM.
# Usage: build-somewm.sh <vm-name>
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: build-somewm.sh <vm-name>"
vm_running "$VM" || die "VM '$VM' is not running (start it with run-vm.sh $VM first)"
SSH_CMD=("$LAB_DIR/scripts/lab-ssh.sh" "$VM")
LOG="$LOG_DIR/build-somewm-$VM.log"
mkdir -p "$LOG_DIR"
TAG="${SOMEWM_TAG:-v2.1.0}"

info "building SomeWM $TAG inside $VM (log: $LOG)"
"${SSH_CMD[@]}" "SOMEWM_TAG='$TAG' bash -s" 2>&1 <<'REMOTE' | tee "$LOG"
set -euo pipefail
TAG="${SOMEWM_TAG:-v2.1.0}"
if command -v pacman >/dev/null 2>&1; then
  sudo pacman -S --needed --noconfirm meson ninja luajit lua51-lgi >/dev/null
elif command -v dnf >/dev/null 2>&1; then
  sudo dnf install -y meson ninja-build luajit luajit-devel lua-lgi >/dev/null
fi
SRC="$HOME/somewm-src"
if [[ ! -d "$SRC/.git" ]]; then
  git clone --depth 1 --branch "$TAG" https://github.com/trip-zip/somewm "$SRC"
fi
cd "$SRC"
make
sudo make install
somewm --version | head -2 || true
echo "SOMEWM_BUILD_OK"
REMOTE
grep -q SOMEWM_BUILD_OK "$LOG" || die "SomeWM build failed (see $LOG)"
info "SomeWM ready in $VM"
