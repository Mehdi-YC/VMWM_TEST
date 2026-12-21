#!/usr/bin/env bash
# Remove the whole VMWM lab. Everything the lab created (images, overlays,
# keys, logs, screenshots, VM processes) lives inside this directory, so this
# script stops the VMs and deletes the directory itself; nothing is left on
# the host. Usage: ./teardown.sh [--yes]
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ASSUME_YES=0
[[ "${1:-}" == "--yes" ]] && ASSUME_YES=1

if [[ "$ASSUME_YES" -ne 1 ]]; then
  echo "This will stop all VMWM lab VMs and delete: $LAB_DIR"
  read -r -p "Continue? [y/N] " reply
  [[ "$reply" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 1; }
fi

# Prefer the graceful lab stop script (in-guest poweroff) when available.
if [[ -x "$LAB_DIR/scripts/stop-vm.sh" ]]; then
  "$LAB_DIR/scripts/stop-vm.sh" --all >/dev/null 2>&1 || true
fi

RUN_DIR="$LAB_DIR/run"
if [[ -d "$RUN_DIR" ]]; then
  for pf in "$RUN_DIR"/*.pid; do
    [[ -f "$pf" ]] || continue
    pid="$(cat "$pf" 2>/dev/null || true)"
    case "$pf" in
      */seed-http.pid)
        [[ -n "$pid" ]] && kill "$pid" 2>/dev/null || true ;;
      *)
        if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
          mon="$RUN_DIR/$(basename "$pf" .pid).monitor"
          if [[ -S "$mon" ]] && command -v socat >/dev/null 2>&1; then
            printf 'quit\n' | timeout 5 socat - "UNIX-CONNECT:$mon" >/dev/null 2>&1 || true
          fi
          for _ in $(seq 1 20); do kill -0 "$pid" 2>/dev/null || break; sleep 0.25; done
          kill -0 "$pid" 2>/dev/null && kill "$pid" 2>/dev/null || true
          sleep 0.5
          kill -0 "$pid" 2>/dev/null && kill -9 "$pid" 2>/dev/null || true
        fi ;;
    esac
  done
fi

# Safety: only ever delete the lab directory itself.
cd /
case "$LAB_DIR" in
  */VMWM_TEST) rm -rf -- "$LAB_DIR" ;;
  *) echo "refusing to remove unexpected path: $LAB_DIR" >&2; exit 1 ;;
esac
echo "Removed $LAB_DIR"
