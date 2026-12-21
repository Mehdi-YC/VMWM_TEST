#!/usr/bin/env bash
# Start a lab VM (qcow2 disk image name without .qcow2) headless with
# KVM, serial log, VNC on 127.0.0.1 and SSH forwarded to 127.0.0.1:$SSH_PORT.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: run-vm.sh <vm-name>   (disk: images/<vm-name>.qcow2)"
DISK="$(vm_disk "$VM")"
[[ -f "$DISK" ]] || die "disk not found: $DISK (create it with new-vm.sh first)"
vm_running "$VM" && die "VM '$VM' is already running (pid $(cat "$(vm_pidfile "$VM")"))"

"$LAB_DIR/scripts/init.sh" >/dev/null
"$LAB_DIR/scripts/seed-server.sh" start >/dev/null

mkdir -p "$RUN_DIR" "$LOG_DIR" "$TMPDIR"
rm -f "$(vm_monitor "$VM")" "$(vm_pidfile "$VM")"

# Display/GPU: by default use virtio-vga-gl (virgl) + egl-headless so guests
# get a real EGL/GBM renderer (required by niri, smoother for Hyprland and
# Noctalia). Set VMWM_GL=0 for plain 2D virtio-vga + VNC on 127.0.0.1:5901.
if [[ "${VMWM_DISPLAY:-}" == "gtk" ]]; then
  # Visible QEMU window on the current desktop session (GTK + virgl).
  GPU_DEVICE="${VMWM_GPU:-virtio-vga-gl}"
  # Full-screen GTK window; grab keyboard on hover so Super/Alt shortcuts go to
  # the guest instead of the host desktop.
  DISPLAY_ARGS=(-display "gtk,gl=on,full-screen=on,grab-on-hover=on,show-menubar=off")
  GPU_MODE="gl"
elif [[ "${VMWM_GL:-1}" == "1" ]]; then
  GPU_DEVICE="${VMWM_GPU:-virtio-vga-gl}"
  DISPLAY_ARGS=(-display "egl-headless${VMWM_EGL_OPTS:-}")
  GPU_MODE="gl"
else
  GPU_DEVICE="${VMWM_GPU:-virtio-vga}"
  DISPLAY_ARGS=(-display none -vnc "127.0.0.1:$((VNC_PORT - 5900))")
  GPU_MODE="vga"
fi
echo "$GPU_MODE" > "$RUN_DIR/$VM.gpu"
QEMU_ARGS=(
  -name "vmwm-$VM"
  -machine q35,accel=kvm
  -cpu host
  -smp "$VM_CPUS"
  -m "$VM_MEM"
  -drive "file=$DISK,if=virtio,format=qcow2,cache=writeback"
  -netdev "user,id=net0,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22"
  -device virtio-net-pci,netdev=net0
  -device "$GPU_DEVICE"
  -device qemu-xhci -device usb-tablet
  -smbios "type=1,serial=ds=nocloud-net;s=http://10.0.2.2:${SEED_HTTP_PORT}/"
  -monitor "unix:$(vm_monitor "$VM"),server=on,wait=off"
  -serial "file:$LOG_DIR/$VM-serial.log"
  "${DISPLAY_ARGS[@]}"
  -pidfile "$(vm_pidfile "$VM")"
  -daemonize
)

info "starting VM '$VM' (gpu=$GPU_DEVICE, ssh 127.0.0.1:$SSH_PORT, serial log logs/$VM-serial.log)"
qemu-system-x86_64 "${QEMU_ARGS[@]}"
sleep 0.5
vm_running "$VM" || { cat "$LOG_DIR/$VM-serial.log" 2>/dev/null | tail -20; die "VM failed to start"; }
info "VM '$VM' running (pid $(cat "$(vm_pidfile "$VM")"))"
