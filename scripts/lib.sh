#!/usr/bin/env bash
# Shared configuration/helpers for the VMWM lab. Everything this lab creates
# lives inside $LAB_DIR so removing that directory leaves no host residue.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_IMAGE="$LAB_DIR/images/Arch-Linux-x86_64-cloudimg.qcow2"
SSH_KEY="$LAB_DIR/ssh/id_lab"
SEED_DIR="$LAB_DIR/cloud-init"
RUN_DIR="$LAB_DIR/run"
LOG_DIR="$LAB_DIR/logs"
SSH_PORT="${VMWM_SSH_PORT:-2222}"
SEED_HTTP_PORT="${VMWM_SEED_HTTP_PORT:-8000}"
VNC_PORT="${VMWM_VNC_PORT:-5901}"
VM_MEM="${VMWM_MEM:-4096}"
VM_CPUS="${VMWM_CPUS:-4}"
LAB_USER="${VMWM_USER:-lab}"

# Keep any incidental tool caches/tmp files inside the lab as well.
export TMPDIR="$RUN_DIR/tmp"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$RUN_DIR/tmp"

die() { echo "error: $*" >&2; exit 1; }
info() { echo "==> $*"; }

vm_pidfile() { echo "$RUN_DIR/$1.pid"; }
vm_monitor() { echo "$RUN_DIR/$1.monitor"; }
vm_disk()    { echo "$LAB_DIR/images/$1.qcow2"; }

vm_running() {
  local pidfile; pidfile="$(vm_pidfile "$1")"
  [[ -f "$pidfile" ]] && kill -0 "$(cat "$pidfile")" 2>/dev/null
}

ssh_base_opts=(
  -F /dev/null
  -o UserKnownHostsFile="$LAB_DIR/ssh/known_hosts"
  -o StrictHostKeyChecking=no
  -o GlobalKnownHostsFile=/dev/null
  -o IdentitiesOnly=yes
  -i "$SSH_KEY"
  -o LogLevel=ERROR
  -o ConnectTimeout=5
  -p "$SSH_PORT"
)
