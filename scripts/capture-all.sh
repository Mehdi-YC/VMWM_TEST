#!/usr/bin/env bash
# Recreate the per-WM overlay disks from the provisioned base image, boot each
# one with virtio-vga-gl / egl-headless, select its compositor and save
# comparison screenshots for the 3 wallpapers into screenshots/<wm>/<bg>.png:
#   lab.png      current VMWM LAB wallpaper
#   nature.png   mountain lake sunrise
#   bw-tree.png  black & white lone tree
# Every shot has the same 3 apps open: fastfetch (fish), yazi and htop.
# Usage: capture-all.sh [wm ...]     (default: all six WMs)
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

WMS=("$@")
if [[ ${#WMS[@]} -eq 0 ]]; then
  WMS=(hyprland sway niri river labwc wayfire)
fi
BACKGROUNDS=(lab nature bw-tree)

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

mkdir -p "$LAB_DIR/screenshots" "$LOG_DIR"
for wm in "${WMS[@]}"; do
  vm="wm-$wm"
  info "=== capturing $wm (VM: $vm) ==="
  "$LAB_DIR/scripts/stop-vm.sh" "$vm" >/dev/null 2>&1 || true
  rm -f "$LAB_DIR/images/$vm.qcow2"
  "$LAB_DIR/scripts/new-vm.sh" "$vm" --backing base_completed >/dev/null
  VMWM_GL=1 "$LAB_DIR/scripts/run-vm.sh" "$vm" >/dev/null
  wait_ssh "$vm" || die "$vm: SSH did not come up"
  if [[ "$wm" != "hyprland" ]]; then
    "$LAB_DIR/scripts/lab-ssh.sh" "$vm" "echo '$wm' | sudo tee /etc/vmwm/session >/dev/null && sudo reboot" >/dev/null 2>&1 || true
    sleep 8
    wait_ssh "$vm" || die "$vm: SSH did not come back after reboot"
  fi
  sleep 18
  mkdir -p "$LAB_DIR/screenshots/$wm"
  for bg in "${BACKGROUNDS[@]}"; do
    "$LAB_DIR/scripts/lab-ssh.sh" "$vm" "sudo vmwm-bg $bg" >/dev/null
    sleep 4
    "$LAB_DIR/scripts/screenshot.sh" "$vm" "$LAB_DIR/screenshots/$wm/$bg.png"
  done
  "$LAB_DIR/scripts/stop-vm.sh" "$vm" >/dev/null
done
info "all captures finished"
