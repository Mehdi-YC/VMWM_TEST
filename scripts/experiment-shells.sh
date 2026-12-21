#!/usr/bin/env bash
# Shell experiment: compare Noctalia (default lab shell) with Waybar as the
# top bar on two compositors (Sway and niri). Runs in a throwaway overlay
# (images/shell-waybar.qcow2) backed by base_completed.qcow2 so the base VM and the
# per-WM overlays stay untouched/minimal.
# Results: screenshots/shell-waybar/waybar-sway.png, screenshots/shell-waybar/waybar-niri.png
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="shell-waybar"
wait_ssh() {
  for _ in $(seq 1 60); do
    "$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'echo SSH_OK' 2>/dev/null | grep -q SSH_OK && return 0
    sleep 3
  done
  return 1
}

"$LAB_DIR/scripts/stop-vm.sh" "$VM" >/dev/null 2>&1 || true
rm -f "$LAB_DIR/images/$VM.qcow2"
"$LAB_DIR/scripts/new-vm.sh" "$VM" --backing base_completed >/dev/null
VMWM_GL=1 "$LAB_DIR/scripts/run-vm.sh" "$VM" >/dev/null
wait_ssh || die "$VM: SSH did not come up"

info "installing waybar in throwaway overlay $VM"
"$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'sudo pacman -S --needed --noconfirm waybar' >"$LOG_DIR/experiment-waybar-install.log" 2>&1

info "writing waybar configs (niri + sway variants) and demo autostart"
"$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'bash -s' <<'REMOTE'
set -euo pipefail
mkdir -p "$HOME/.config/waybar" "$HOME/.local/bin"

cat > "$HOME/.config/waybar/style.css" <<'CSS'
* {
  font-family: "JetBrainsMono Nerd Font", "DejaVu Sans", sans-serif;
  font-size: 13px;
  border: none;
  min-height: 0;
}
window#waybar {
  background: #0f172a;
  color: #e2e8f0;
  border-radius: 2px;
}
.modules-left { padding-left: 12px; }
.modules-right { padding-right: 12px; }
#workspaces button {
  padding: 0 8px; margin: 4px 3px; color: #94a3b8;
  background: transparent; border-radius: 2px;
}
#workspaces button.focused, #workspaces button.active {
  background: #45aed1; color: #04121b; font-weight: bold;
}
#workspaces button.urgent { background: #a78bfa; color: #1a1033; }
#clock { color: #e2e8f0; font-weight: bold; padding: 0 8px; }
#pulseaudio, #network, #tray, #language { padding: 0 10px; color: #cbd5e1; }
#tray > .passive { -gtk-icon-effect: dim; }
CSS

cat > "$HOME/.config/waybar/config.jsonc" <<'JSON'
{
  "layer": "top",
  "position": "top",
  "height": 34,
  "spacing": 6,
  "modules-left": ["sway/workspaces"],
  "modules-center": ["clock"],
  "modules-right": ["network", "pulseaudio", "sway/language"],
  "clock": { "format": "{:%H:%M}" },
  "sway/language": { "format": "{}" },
  "network": { "format-wifi": "{essid}", "format-ethernet": "eth0", "format-disconnected": "offline" },
  "pulseaudio": { "format": "{icon} {volume}%", "format-muted": "muted", "format-icons": { "default": ["", "", ""] } }
}
JSON

cat > "$HOME/.config/waybar/config-niri.jsonc" <<'JSON'
{
  "layer": "top",
  "position": "top",
  "height": 34,
  "spacing": 6,
  "modules-left": ["niri/workspaces"],
  "modules-center": ["clock"],
  "modules-right": ["network", "pulseaudio"],
  "clock": { "format": "{:%H:%M}" },
  "network": { "format-wifi": "{essid}", "format-ethernet": "eth0", "format-disconnected": "offline" },
  "pulseaudio": { "format": "{icon} {volume}%", "format-muted": "muted", "format-icons": { "default": ["", "", ""] } }
}
JSON

cat > "$HOME/.local/bin/vmwm-waybar-autostart" <<'SH'
#!/usr/bin/env bash
# Waybar experiment autostart: wallpaper + waybar + the same two demo windows.
WM="$1"
WALL="/usr/local/share/vmwm/wallpapers/lab.png"
swaybg -i "$WALL" -m fill >/dev/null 2>&1 &
sleep 1
if [[ "$WM" == "niri" ]]; then
  waybar -c "$HOME/.config/waybar/config-niri.jsonc" -s "$HOME/.config/waybar/style.css" >"$HOME/waybar.log" 2>&1 &
else
  waybar -c "$HOME/.config/waybar/config.jsonc" -s "$HOME/.config/waybar/style.css" >"$HOME/waybar.log" 2>&1 &
fi
sleep 1
foot --app-id=vmwm-yazi --title="vmwm: yazi" -e yazi "$HOME/lab-demo" >/dev/null 2>&1 &
sleep 1.3
foot --app-id=vmwm-htop --title="vmwm: htop" -e htop >/dev/null 2>&1 &
sleep 1.3
foot --app-id=vmwm-fastfetch --title="vmwm: $WM" -e fish -C '
  fastfetch -l arch --logo-type small --key-width 10 --structure "Title:OS:Kernel:Uptime:Packages:Shell:Display:WM:Terminal:CPU:GPU:Memory:Disk"
' >/dev/null 2>&1 &
SH
chmod +x "$HOME/.local/bin/vmwm-waybar-autostart"

# Point Sway at the waybar autostart (instead of Noctalia)
sed -i 's|exec /usr/local/bin/vmwm-autostart sway|exec /home/lab/.local/bin/vmwm-waybar-autostart sway|' "$HOME/.config/sway/config"
# For niri we swap the spawn-at-startup line at test time
cp "$HOME/.config/niri/config.kdl" "$HOME/.config/niri/config.kdl.orig"
REMOTE

for wm in sway niri; do
  info "capturing waybar on $wm"
  if [[ "$wm" == "niri" ]]; then
    "$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'sed -i "s|/usr/local/bin/vmwm-autostart niri|/home/lab/.local/bin/vmwm-waybar-autostart niri|" "$HOME/.config/niri/config.kdl"'
  fi
  "$LAB_DIR/scripts/lab-ssh.sh" "$VM" "echo '$wm' | sudo tee /etc/vmwm/session >/dev/null && sudo reboot" >/dev/null 2>&1 || true
  sleep 8
  wait_ssh || die "$VM: SSH did not come back after reboot ($wm)"
  sleep 16
  mkdir -p "$LAB_DIR/screenshots/shell-waybar"
  "$LAB_DIR/scripts/screenshot.sh" "$VM" "$LAB_DIR/screenshots/shell-waybar/waybar-$wm.png"
  "$LAB_DIR/scripts/lab-ssh.sh" "$VM" 'pkill -x waybar || true'
done

"$LAB_DIR/scripts/stop-vm.sh" "$VM" >/dev/null
info "shell experiment finished"
