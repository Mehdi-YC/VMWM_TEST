#!/usr/bin/env bash
# Stop a running lab VM cleanly. Prefers an in-guest systemctl poweroff over
# SSH (flushes the qcow2 filesystem), then falls back to the QEMU monitor.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

case "${1:-}" in
  --all)
    for pf in "$RUN_DIR"/*.pid; do
      [[ -f "$pf" ]] || continue
      case "$pf" in */seed-http.pid) continue ;; esac
      "$0" "$(basename "$pf" .pid)" || true
    done
    "$LAB_DIR/scripts/seed-server.sh" stop || true
    exit 0
    ;;
esac

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: stop-vm.sh <vm-name> | --all"
if ! vm_running "$VM"; then
  info "VM '$VM' is not running"
  rm -f "$(vm_pidfile "$VM")" "$(vm_monitor "$VM")" "$RUN_DIR/$VM.gpu"
  exit 0
fi
MON="$(vm_monitor "$VM")"
PID="$(cat "$(vm_pidfile "$VM")")"

# 1) Graceful shutdown from inside the guest (flushes disk caches). The SSH
# connection drops as the machine powers off, so ignore its exit status.
if "$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'echo SSH_OK' 2>/dev/null | grep -q SSH_OK; then
  ("$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'sync; sudo systemctl poweroff' >/dev/null 2>&1 || true) &
  SSH_JOBS="$!"
  for _ in $(seq 1 96); do
    kill -0 "$PID" 2>/dev/null || break
    sleep 0.25
  done
  kill "$SSH_JOBS" 2>/dev/null || true
fi

# 2) Fallback: QEMU monitor quit
if kill -0 "$PID" 2>/dev/null && [[ -S "$MON" ]]; then
  printf 'quit\n' | timeout 5 socat - "UNIX-CONNECT:$MON" >/dev/null 2>&1 || true
  for _ in $(seq 1 20); do
    kill -0 "$PID" 2>/dev/null || break
    sleep 0.25
  done
fi

# 3) Last resort: signals
if kill -0 "$PID" 2>/dev/null; then
  info "VM '$VM' did not exit gracefully, terminating pid $PID"
  kill "$PID" 2>/dev/null || true
  sleep 1
  kill -9 "$PID" 2>/dev/null || true
fi
rm -f "$(vm_pidfile "$VM")" "$MON" "$RUN_DIR/$VM.gpu"
info "VM '$VM' stopped"
