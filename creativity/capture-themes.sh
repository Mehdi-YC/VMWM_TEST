#!/usr/bin/env bash
# Capture one screenshot per creativity theme into screenshots/creativity/.
#
# Uses a dedicated overlay (images/creativity.qcow2) backed by the frozen
# base_completed.qcow2; it never touches base_completed.qcow2, wm-*.qcow2 or
# any existing screenshot. Only run this when the user explicitly asks for
# new creativity screenshots (see AGENTS.md).
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../scripts/lib.sh
source "$LAB_DIR/scripts/lib.sh"

VM="creativity"
THEMES=(hacker bw simple old-era playful)

wait_ssh() {
  local vm="$1"
  for _ in $(seq 1 60); do
    if "$LAB_DIR/scripts/lab-ssh.sh" "$vm" 'echo SSH_OK' 2>/dev/null | grep -q SSH_OK; then
      return 0
    fi
    sleep 3
  done
  return 1
}

info "=== preparing creativity overlay ($VM) ==="
"$LAB_DIR/scripts/stop-vm.sh" "$VM" >/dev/null 2>&1 || true
rm -f "$LAB_DIR/images/$VM.qcow2"
"$LAB_DIR/scripts/new-vm.sh" "$VM" --backing base_completed >/dev/null
"$LAB_DIR/scripts/run-vm.sh" "$VM" >/dev/null
wait_ssh "$VM" || die "$VM: SSH did not come up"

"$LAB_DIR/creativity/install-creativity.sh" "$VM"
mkdir -p "$LAB_DIR/screenshots/creativity"

for theme in "${THEMES[@]}"; do
  info "=== theme: $theme ==="
  "$LAB_DIR/scripts/lab-ssh.sh" "$VM" "vmwm-hypr-theme $theme"
  sleep 5
  "$LAB_DIR/scripts/screenshot.sh" "$VM" "$LAB_DIR/screenshots/creativity/$theme.png"

  # Theme lock screen (30 s passwordless grace window in the lab themes: any key unlocks)
  info "=== lock screen: $theme ==="
  "$LAB_DIR/scripts/lab-ssh.sh" "$VM" \
    'export XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-1; noctalia msg session lock >/dev/null 2>&1 || true'
  sleep 3
  "$LAB_DIR/scripts/screenshot.sh" "$VM" "$LAB_DIR/screenshots/creativity/lockscreen-$theme.png"
  printf 'sendkey a\n' | timeout 5 socat - "UNIX-CONNECT:$LAB_DIR/run/$VM.monitor" >/dev/null 2>&1 || true
  sleep 2
done

"$LAB_DIR/scripts/stop-vm.sh" "$VM" >/dev/null
info "creativity screenshots finished -> screenshots/creativity/"
