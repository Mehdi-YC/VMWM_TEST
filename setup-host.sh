#!/usr/bin/env bash
# Host-side preparation for the Arch WM comparison lab.
# Does NOT create or start any VM. Safe to run repeatedly.
set -euo pipefail

BASE_DIR="${VMWM_BASE_DIR:-/Xtra}"
LAB_DIR="${VMWM_LAB_DIR:-$BASE_DIR/VMWM_TEST}"
MIN_FREE_GB="${VMWM_MIN_FREE_GB:-60}"
INSTALL_VIRT=0

usage() {
  cat <<'USAGE'
Usage: ./setup-host.sh [--install-virt] [--help]

Checks KVM support and free space on the target filesystem, creates the lab
directory layout under /Xtra/VMWM_TEST, and prints readiness details.
It never downloads an ISO or starts a VM.

Options:
  --install-virt   Also install Fedora's @virtualization package group and
                   enable libvirt. This requires sudo. Not run by default.
  -h, --help       Show this help.
USAGE
}

for arg in "$@"; do
  case "$arg" in
    --install-virt) INSTALL_VIRT=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $arg" >&2; usage >&2; exit 2 ;;
  esac
done

if [[ ! -d "$BASE_DIR" ]]; then
  echo "error: base directory not found: $BASE_DIR" >&2
  exit 1
fi

avail_kb="$(df -Pk "$BASE_DIR" | awk 'NR==2 {print $4}')"
avail_gib="$(awk -v kb="$avail_kb" 'BEGIN {printf "%.1f", kb / 1048576}')"
echo "Filesystem for $BASE_DIR: $(df -hT "$BASE_DIR" | awk 'NR==2 {print $2 " on " $1}')"
echo "Available space: ${avail_gib} GiB (required: ${MIN_FREE_GB} GiB)"

if ! awk -v kb="$avail_kb" -v need="$MIN_FREE_GB" 'BEGIN {exit !(kb >= need * 1048576)}'; then
  echo "error: not enough free space on $BASE_DIR" >&2
  exit 1
fi

echo "KVM device: $([[ -r /dev/kvm && -w /dev/kvm ]] && echo 'readable/writable' || echo 'unavailable')"
if grep -Eqm1 '(vmx|svm)' /proc/cpuinfo; then
  echo "CPU virtualization: present"
else
  echo "CPU virtualization: not detected in /proc/cpuinfo"
fi

if [[ "$INSTALL_VIRT" -eq 1 ]]; then
  if ! grep -q '^ID=fedora' /etc/os-release; then
    echo "error: --install-virt is written for Fedora hosts only" >&2
    exit 1
  fi
  echo "Installing Fedora @virtualization packages (sudo required)..."
  sudo dnf install -y @virtualization
  if systemctl list-unit-files libvirtd.service >/dev/null 2>&1; then
    sudo systemctl enable --now libvirtd || true
  fi
  if id -nG "$USER" | grep -qw libvirt; then
    echo "User $USER is already in the libvirt group."
  else
    sudo usermod -aG libvirt "$USER"
    echo "Added $USER to the libvirt group. Log out and back in before using virt-manager."
  fi
fi

mkdir -p \
  "$LAB_DIR/images" \
  "$LAB_DIR/isos" \
  "$LAB_DIR/shared" \
  "$LAB_DIR/screenshots" \
  "$LAB_DIR/logs" \
  "$LAB_DIR/scripts" \
  "$LAB_DIR/configs"

cat <<INFO

Lab directory ready: $LAB_DIR
  images/       qcow2 base disks, overlays and VM clones
  isos/         Arch Linux ISO
  shared/       shared files/tools passed into the guest
  screenshots/  per-WM screenshots for comparison
  logs/         install/build logs
  scripts/      per-WM setup and launch scripts
  configs/      exported WM/Hyprland configs

No VM has been created or started.
Next commands (when ready):
  dnf install -y @virtualization        # or rerun with --install-virt
  # download Arch ISO into $LAB_DIR/isos/
  virt-manager
INFO
