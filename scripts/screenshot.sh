#!/usr/bin/env bash
# Grab a PNG screenshot of a running VM's display.
#  - VMs started without VMWM_GL: QEMU monitor "screendump".
#  - VMs started with VMWM_GL=1 (virtio-vga-gl + egl-headless): compositor
#    side capture via grim over SSH (the host has no QEMU surface to dump).
# Output defaults to screenshots/<vm>-<ts>.png
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: screenshot.sh <vm-name> [output.png]"
vm_running "$VM" || die "VM '$VM' is not running"
MON="$(vm_monitor "$VM")"
OUT="${2:-$LAB_DIR/screenshots/$VM-$(date +%Y%m%d-%H%M%S).png}"
mkdir -p "$(dirname "$OUT")" "$LAB_DIR/screenshots" "$RUN_DIR/tmp"
GPU_MODE="$(cat "$RUN_DIR/$VM.gpu" 2>/dev/null || echo vga)"

if [[ "$GPU_MODE" == "gl" ]]; then
  TMP_PNG="$RUN_DIR/tmp/$VM-grim-$$.png"
  rm -f "$TMP_PNG"
  "$LAB_DIR/scripts/lab-ssh.sh" "$VM" '
    export XDG_RUNTIME_DIR=/run/user/1000
    export WAYLAND_DISPLAY="$(basename "$(ls /run/user/1000/wayland-? 2>/dev/null | head -1)")"
    grim -t png -
  ' > "$TMP_PNG" 2>"$RUN_DIR/tmp/$VM-grim-$$.err" || true
  if [[ ! -s "$TMP_PNG" ]] || ! magick identify "$TMP_PNG" >/dev/null 2>&1; then
    cat "$RUN_DIR/tmp/$VM-grim-$$.err" >&2 || true
    rm -f "$TMP_PNG" "$RUN_DIR/tmp/$VM-grim-$$.err"
    die "grim screenshot failed (is a compositor running and allowed to screencopy?)"
  fi
  mv "$TMP_PNG" "$OUT"
  rm -f "$RUN_DIR/tmp/$VM-grim-$$.err"
  info "screenshot saved (grim): $OUT"
  exit 0
fi

TMP_PPM="$RUN_DIR/tmp/$VM-screendump-$$.ppm"
rm -f "$TMP_PPM"
printf 'screendump %s\n' "$TMP_PPM" | timeout 10 socat - "UNIX-CONNECT:$MON" >/dev/null
for _ in $(seq 1 40); do
  [[ -s "$TMP_PPM" ]] && break
  sleep 0.1
done
[[ -s "$TMP_PPM" ]] || die "screendump produced no file"
magick "$TMP_PPM" "$OUT"
rm -f "$TMP_PPM"
info "screenshot saved (qemu screendump): $OUT"
