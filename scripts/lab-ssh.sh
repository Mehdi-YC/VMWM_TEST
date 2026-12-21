#!/usr/bin/env bash
# Run a command in the VM over SSH using the lab-only key and known_hosts.
# Commands are piped through bash so scripts stay POSIX-safe even though the
# guest login shell is fish. Usage: lab-ssh.sh <vm-name> [command...]
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: lab-ssh.sh <vm-name> [command...]"
shift
if [[ $# -gt 0 ]]; then
  # SSH hands the command to the remote login shell (fish); run our POSIX
  # command through bash via base64 so no fish quoting rules get involved.
  SCRIPT="$*"
  ENC="$(printf '%s' "$SCRIPT" | base64 -w0)"
  # Script goes through a process-substitution fd so ssh stdin stays free
  # for callers piping data (tar uploads, config files).
  exec ssh "${ssh_base_opts[@]}" "$LAB_USER@127.0.0.1" \
    "bash -c \"bash <(echo $ENC | base64 -d)\""
else
  exec ssh "${ssh_base_opts[@]}" -t "$LAB_USER@127.0.0.1"
fi
