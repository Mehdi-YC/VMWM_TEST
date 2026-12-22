#!/usr/bin/env bash
# Install the lab session scripts, wallpaper and per-WM configs into a running
# VM. Idempotent: safe to run again on the same VM. Logs to logs/provision.log.
# Usage: provision.sh <vm-name>
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

VM="${1:-}"
[[ -n "$VM" ]] || die "usage: provision.sh <vm-name>"
vm_running "$VM" || die "VM '$VM' is not running (start it with run-vm.sh $VM first)"

SSH_CMD=("$LAB_DIR/scripts/lab-ssh.sh" "$VM")
LOG="$LOG_DIR/provision-$VM.log"
mkdir -p "$LOG_DIR" "$RUN_DIR/tmp"

info "uploading configs to $VM"
STAGE='$HOME/vmwm-stage'
tar -C "$LAB_DIR/configs" -cf - . | "${SSH_CMD[@]}" "rm -rf ~/vmwm-stage && mkdir -p ~/vmwm-stage && tar -xf - -C ~/vmwm-stage"
tar -C "$LAB_DIR/shared/wallpapers" -cf - . | "${SSH_CMD[@]}" "rm -rf ~/vmwm-stage/wallpapers && mkdir -p ~/vmwm-stage/wallpapers && tar -xf - -C ~/vmwm-stage/wallpapers"
if [[ -x "$LAB_DIR/prebuilt/x86_64/dwl" && -x "$LAB_DIR/prebuilt/x86_64/dwlb" ]]; then
  tar -C "$LAB_DIR/prebuilt/x86_64" -cf - dwl dwlb \
    | "${SSH_CMD[@]}" "mkdir -p ~/vmwm-stage/prebuilt && tar -xf - -C ~/vmwm-stage/prebuilt"
fi

info "installing configs inside $VM (log: $LOG)"
"${SSH_CMD[@]}" 'bash -s' >"$LOG" 2>&1 <<'REMOTE'
set -euo pipefail
STAGE="$HOME/vmwm-stage"

# System-wide session helpers and wallpaper (root-owned)
sudo install -Dm755 "$STAGE/bin/vmwm-session"   /usr/local/bin/vmwm-session
sudo install -Dm755 "$STAGE/bin/vmwm-autostart" /usr/local/bin/vmwm-autostart
sudo install -Dm755 "$STAGE/bin/vmwm-use"       /usr/local/bin/vmwm-use
sudo install -Dm755 "$STAGE/bin/vmwm-bg"        /usr/local/bin/vmwm-bg
sudo install -Dm755 "$STAGE/bin/vmwm-radius"    /usr/local/bin/vmwm-radius
sudo install -Dm755 "$STAGE/bin/vmwm-noctalia-state" /usr/local/bin/vmwm-noctalia-state
sudo install -Dm755 "$STAGE/bin/vmwm-dwl-start" /usr/local/bin/vmwm-dwl-start
# Minimal dwl + dwlb binaries (prebuilt x86_64, built from vendor sources)
if [[ -x "$STAGE/prebuilt/dwl" && -x "$STAGE/prebuilt/dwlb" ]]; then
  sudo install -Dm755 "$STAGE/prebuilt/dwl"  /usr/local/bin/dwl
  sudo install -Dm755 "$STAGE/prebuilt/dwlb" /usr/local/bin/dwlb
fi
sudo rm -f /usr/local/bin/vmwm-border
sudo mkdir -p /usr/local/share/vmwm/wallpapers
sudo cp -a "$STAGE/wallpapers/." /usr/local/share/vmwm/wallpapers/
sudo chmod 644 /usr/local/share/vmwm/wallpapers/*
sudo mkdir -p /etc/vmwm
[[ -f /etc/vmwm/background ]] || echo nature | sudo tee /etc/vmwm/background >/dev/null

# Per-WM user configs
mkdir -p "$HOME/.config"/{hypr,somewm,foot,fish,noctalia,yazi}
rm -rf "$HOME/.config/sway" "$HOME/.config/niri" "$HOME/.config/labwc"
rm -f "$HOME/.config/hypr/hyprland.conf" "$HOME/.config/hypr/hyprland.lua"
cp -a "$STAGE/hypr/."   "$HOME/.config/hypr/"
install -m644 "$STAGE/somewm/rc.lua"    "$HOME/.config/somewm/rc.lua"
install -m644 "$STAGE/wayfire.ini"      "$HOME/.config/wayfire.ini"
install -m644 "$STAGE/foot/foot.ini"    "$HOME/.config/foot/foot.ini"
install -m644 "$STAGE/fish/config.fish" "$HOME/.config/fish/config.fish"
install -m644 "$STAGE/starship.toml"    "$HOME/.config/starship.toml"
install -m644 "$STAGE/noctalia/settings.toml" "$HOME/.config/noctalia/settings.toml"
mkdir -p "$HOME/.config/gtk-3.0"
cp -a "$STAGE/gtk-3.0/." "$HOME/.config/gtk-3.0/"
install -m644 "$STAGE/yazi/yazi.toml" "$HOME/.config/yazi/yazi.toml"
install -m644 "$STAGE/yazi/theme.toml" "$HOME/.config/yazi/theme.toml"
mkdir -p "$HOME/.config/noctalia/palettes"
cp -a "$STAGE/noctalia/palettes/." "$HOME/.config/noctalia/palettes/"
install -m644 "$STAGE/bash_profile"     "$HOME/.bash_profile"

# Keep pristine copies of the main-branch configs so default sessions can
# restore them after a creativity theme session.
sudo mkdir -p /usr/local/share/vmwm/default-configs
sudo install -m644 "$HOME/.config/hypr/hyprland.lua"        /usr/local/share/vmwm/default-configs/hyprland.lua
sudo install -m644 "$HOME/.config/foot/foot.ini"            /usr/local/share/vmwm/default-configs/foot.ini
sudo install -m644 "$HOME/.config/starship.toml"            /usr/local/share/vmwm/default-configs/starship.toml
sudo install -m644 "$HOME/.config/yazi/theme.toml"          /usr/local/share/vmwm/default-configs/yazi-theme.toml
sudo install -m644 "$HOME/.config/noctalia/settings.toml"   /usr/local/share/vmwm/default-configs/noctalia-settings.toml
sudo install -m644 "$HOME/.config/noctalia/palettes/vmwm.json" /usr/local/share/vmwm/default-configs/vmwm.json
sudo install -m644 "$HOME/.config/gtk-3.0/settings.ini" /usr/local/share/vmwm/default-configs/gtk3-settings.ini
sudo install -m644 "$HOME/.config/gtk-3.0/gtk.css"      /usr/local/share/vmwm/default-configs/gtk3.css

# Register the VMWM lab Wayland sessions (all compositors in the same VM).
# Only one Hyprland entry is exposed, named "Hyprland": it starts in the bw
# theme (/usr/local/bin/vmwm-session hyprland bw) and themes are switched live.
if [[ -d "$STAGE/wayland-sessions" ]]; then
  sudo mkdir -p /usr/share/wayland-sessions
  sudo cp -a "$STAGE/wayland-sessions/." /usr/share/wayland-sessions/
  sudo chmod 644 /usr/share/wayland-sessions/*.desktop
fi
sudo rm -f /usr/share/wayland-sessions/hyprland.desktop \
           /usr/share/wayland-sessions/hyprland-uwsm.desktop \
           /usr/share/wayland-sessions/river.desktop \
           /usr/share/wayland-sessions/sway.desktop \
           /usr/share/wayland-sessions/niri.desktop \
           /usr/share/wayland-sessions/labwc.desktop \
           /usr/local/share/wayland-sessions/somewm.desktop
sudo rm -f /usr/local/share/wayland-sessions/vmwm-hyprland*.desktop
sudo mkdir -p /usr/local/share/wayland-sessions
sudo tee /usr/local/share/wayland-sessions/vmwm-hyprland.desktop >/dev/null <<'SESSION'
[Desktop Entry]
Name=Hyprland
Comment=VMWM Hyprland session — starts in the bw theme; switch live with Super+Alt+T or the palette icon
Exec=/usr/local/bin/vmwm-session hyprland bw
Type=Application
DesktopNames=Hyprland
Keywords=tiling;wayland;compositor;vmwm;creativity;
SESSION
sudo chmod 644 /usr/local/share/wayland-sessions/vmwm-hyprland.desktop
rm -rf "$HOME/.config/river"

# fish as the login/interactive shell (tty1 autostart hook lives in config.fish)
if [[ "$(getent passwd lab | cut -d: -f7)" != "/usr/bin/fish" ]]; then
  sudo chsh -s /usr/bin/fish lab
fi

# Small sample tree so yazi has something nice to preview
mkdir -p "$HOME/lab-demo/projects/src" "$HOME/lab-demo/dotfiles" "$HOME/lab-demo/notes"
[[ -f "$HOME/lab-demo/README.md" ]] || printf '# lab-demo\n\nScratch folder for the VMWM lab (yazi preview).\n' > "$HOME/lab-demo/README.md"
[[ -f "$HOME/lab-demo/projects/src/main.rs" ]] || printf 'fn main() {\n    println!("hello from the VMWM lab");\n}\n' > "$HOME/lab-demo/projects/src/main.rs"
[[ -f "$HOME/lab-demo/projects/Cargo.toml" ]] || printf '[package]\nname = "vmwm-demo"\nversion = "0.1.0"\nedition = "2024"\n' > "$HOME/lab-demo/projects/Cargo.toml"
[[ -f "$HOME/lab-demo/dotfiles/starship.toml" ]] || cp "$STAGE/starship.toml" "$HOME/lab-demo/dotfiles/starship.toml"
[[ -f "$HOME/lab-demo/notes/shortcuts.md" ]] || printf '# Shortcuts\n\nSuper+Return foot\nSuper+E yazi\nSuper+F thunar\nSuper+B ladybird\nSuper+P launcher\nSuper+Q close\nSuper+Space float\nSuper+M fullscreen\nSuper+1..5 workspaces\n' > "$HOME/lab-demo/notes/shortcuts.md"

# French AZERTY keyboard for Ly/console (vconsole) and X11/XWayland
if command -v localectl >/dev/null 2>&1; then
  sudo localectl set-keymap fr >/dev/null 2>&1 || true
  sudo localectl set-x11-keymap fr pc105 azerty >/dev/null 2>&1 || true
fi

# Display manager: Ly (minimal TUI DM listing Hyprland, Wayfire, dwl and
# SomeWM). Fallback to tty1 autologin if unavailable.
if ! command -v ly-dm >/dev/null 2>&1; then
  sudo pacman -S --needed --noconfirm ly >/dev/null 2>&1 || true
fi
if command -v ly-dm >/dev/null 2>&1; then
  sudo sed -i \
    -e 's|^waylandsessions = .*|waylandsessions = /usr/share/wayland-sessions:/usr/local/share/wayland-sessions|' \
    -e 's|^shell = true|shell = false|' \
    -e 's|^initial_info_text = .*|initial_info_text = VMWM lab|' \
    /etc/ly/config.ini
  sudo rm -f /etc/systemd/system/getty@tty1.service.d/autologin.conf
  sudo rmdir /etc/systemd/system/getty@tty1.service.d 2>/dev/null || true
  sudo systemctl daemon-reload
  sudo systemctl mask getty@tty1.service >/dev/null 2>&1 || true
  sudo systemctl enable ly@tty1.service >/dev/null 2>&1 || true
else
  sudo mkdir -p /etc/systemd/system/getty@tty1.service.d
  sudo install -m644 "$STAGE/getty-autologin.conf" \
       /etc/systemd/system/getty@tty1.service.d/autologin.conf
  sudo systemctl daemon-reload
fi

# Default session (changes only take effect on the next boot)
if [[ ! -f /etc/vmwm/session ]]; then
  sudo /usr/local/bin/vmwm-use hyprland
fi
rm -rf "$STAGE"
echo "PROVISION_OK"
REMOTE

grep -q PROVISION_OK "$LOG" || { tail -20 "$LOG" >&2; die "provisioning failed (see $LOG)"; }
info "configs installed in $VM"
info "validating configs"
"${SSH_CMD[@]}" 'if somewm --check "$HOME/.config/somewm/rc.lua" >/dev/null 2>&1; then echo "somewm config: OK"; else echo "somewm config: INVALID"; fi' 
