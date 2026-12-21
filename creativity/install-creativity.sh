#!/usr/bin/env bash
# Upload the creativity theme switcher + theme assets into a running lab VM
# and register one Wayland session entry per theme (for Ly / display managers).
# Usage: creativity/install-creativity.sh <vm-name>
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
cat "$LAB_DIR/configs/bin/vmwm-radius" | "${SSH_CMD[@]}" "cat > ~/creativity-stage/vmwm-radius"

info "installing /usr/local/bin/vmwm-hypr-theme + /usr/local/bin/vmwm-radius + sessions"
"${SSH_CMD[@]}" 'bash -s' <<'REMOTE'
set -euo pipefail
STAGE="$HOME/creativity-stage"
sudo install -Dm755 "$STAGE/theme-switcher.sh" /usr/local/bin/vmwm-hypr-theme
sudo install -Dm755 "$STAGE/vmwm-radius" /usr/local/bin/vmwm-radius
sudo rm -f /usr/local/bin/vmwm-border
sudo rm -rf /usr/local/share/vmwm/creativity
sudo mkdir -p /usr/local/share/vmwm/creativity/themes /usr/local/share/wayland-sessions
sudo cp -a "$STAGE/themes/." /usr/local/share/vmwm/creativity/themes/
sudo chmod -R a+rX /usr/local/share/vmwm/creativity

# Register one Hyprland session entry per creativity theme (for Ly)
sudo rm -f /usr/local/share/wayland-sessions/vmwm-hyprland-*.desktop
for d in "$STAGE"/themes/*/; do
  t="$(basename "$d")"
  tmp="$STAGE/session-$t.desktop"
  {
    echo "[Desktop Entry]"
    echo "Name=Hyprland · $t (creativity)"
    echo "Comment=VMWM creativity Hyprland session — $t theme + Noctalia"
    echo "Exec=/usr/local/bin/vmwm-session hyprland $t"
    echo "Type=Application"
    echo "DesktopNames=Hyprland"
    echo "Keywords=tiling;wayland;compositor;vmwm;creativity;"
  } > "$tmp"
  sudo install -Dm644 "$tmp" "/usr/local/share/wayland-sessions/vmwm-hyprland-$t.desktop"
done

rm -rf "$STAGE"
echo "CREATIVITY_INSTALL_OK"
REMOTE

info "installed: use 'vmwm-hypr-theme next|prev|current|list|<theme>' inside $VM"
