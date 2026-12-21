#!/usr/bin/env bash
# Upload the creativity theme switcher + theme assets into a running lab VM.
# Usage: creativity/install-creativity.sh <vm-name>
# Does not modify the live main-branch configs until you run vmwm-hypr-theme.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../scripts/lib.sh
source "$LAB_DIR/scripts/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: creativity/install-creativity.sh <vm-name>"
vm_running "$VM" || die "VM '$VM' is not running (start it with scripts/run-vm.sh $VM)"

SSH_CMD=("$LAB_DIR/scripts/lab-ssh.sh" "$VM")

info "uploading creativity themes to $VM"
tar -C "$LAB_DIR/creativity" -cf - theme-switcher.sh themes | \
  "${SSH_CMD[@]}" "rm -rf ~/creativity-stage && mkdir -p ~/creativity-stage && tar -xf - -C ~/creativity-stage"

info "installing /usr/local/bin/vmwm-hypr-theme + /usr/local/share/vmwm/creativity"
"${SSH_CMD[@]}" 'bash -s' <<'REMOTE'
set -euo pipefail
STAGE="$HOME/creativity-stage"
sudo install -Dm755 "$STAGE/theme-switcher.sh" /usr/local/bin/vmwm-hypr-theme
sudo rm -rf /usr/local/share/vmwm/creativity
sudo mkdir -p /usr/local/share/vmwm/creativity/themes
sudo cp -a "$STAGE/themes/." /usr/local/share/vmwm/creativity/themes/
sudo chmod -R a+rX /usr/local/share/vmwm/creativity
rm -rf "$STAGE"
echo "CREATIVITY_INSTALL_OK"
REMOTE

info "installed: use 'vmwm-hypr-theme next|prev|current|list|<theme>' inside $VM"
