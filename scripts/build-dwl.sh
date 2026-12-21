#!/usr/bin/env bash
# Build and install the minimal dwl compositor + dwlb bar inside a running
# VMWM lab VM. Configs come from configs/dwl/config.h and configs/dwlb/config.h.
# Usage: build-dwl.sh <vm-name>
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: build-dwl.sh <vm-name>"
vm_running "$VM" || die "VM '$VM' is not running (start it with run-vm.sh $VM first)"
SSH_CMD=("$LAB_DIR/scripts/lab-ssh.sh" "$VM")
LOG="$LOG_DIR/build-dwl-$VM.log"
mkdir -p "$LOG_DIR"

info "uploading dwl/dwlb configs and builder to $VM"
tar -C "$LAB_DIR" -cf - \
  scripts/dwl-build-inner.sh configs/dwl configs/dwlb vendor \
  | "${SSH_CMD[@]}" "rm -rf ~/vmwm-dwl-build && mkdir -p ~/vmwm-dwl-build && tar -xf - -C ~/vmwm-dwl-build"

info "building dwl + dwlb inside $VM (log: $LOG)"
"${SSH_CMD[@]}" 'DWL_CONFIG_DIR="$HOME/vmwm-dwl-build/configs" bash "$HOME/vmwm-dwl-build/scripts/dwl-build-inner.sh"' 2>&1 | tee "$LOG"
grep -q 'installed:' "$LOG" || die "dwl build failed (see $LOG)"
info "dwl + dwlb ready in $VM"
