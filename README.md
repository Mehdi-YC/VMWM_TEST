# VMWM_TEST

Self-contained Arch Linux VM lab for trying several Wayland window managers
with the **same minimal app set**, the **same shortcuts as the host Hyprland
config** (`~/.config/hypr/hyprland.lua`), **Noctalia Shell** as the top bar
following the lab colour theme, simple animations, touchpad gestures where the
compositor supports them, and screenshots on three wallpapers.

Everything lives inside `/Xtra/VMWM_TEST`. Nothing is installed or modified
on the host (no `sudo`, no libvirt, no packages, no `~/.ssh` edits), and
`./teardown.sh` deletes the whole directory, leaving nothing behind.

## Preview

| Hyprland · lab | Hyprland · nature | Hyprland · bw-tree |
| --- | --- | --- |
| ![Hyprland lab](screenshots/hyprland/lab.png) | ![Hyprland nature](screenshots/hyprland/nature.png) | ![Hyprland bw-tree](screenshots/hyprland/bw-tree.png) |

| Noctalia launcher (`Super+P`) | Hover keyboard icon → shortcut sheet |
| --- | --- |
| ![Noctalia launcher](screenshots/hyprland/launcher.png) | ![Shortcut tooltip](screenshots/hyprland/shortcuts-tooltip.png) |

| Waybar experiment (Sway) | Waybar experiment (niri) |
| --- | --- |
| ![Waybar on Sway](screenshots/shell-waybar/waybar-sway.png) | ![Waybar on niri](screenshots/shell-waybar/waybar-niri.png) |

More in [`screenshots/`](screenshots/): every WM × 3 wallpapers.

### Creativity: Hyprland theme switcher

A separate `creativity/` folder adds a bash-only Hyprland theme switcher with
5 themes (`hacker`, `bw`, `simple`, `old-era`, `playful`) built without adding
any package; the main-branch Hyprland/Noctalia configs stay as they are.
Switch inside the VM with `vmwm-hypr-theme [next|prev|<theme>]`, the Noctalia
palette icon, or `Super+Alt+T`. Details: [`creativity/README.md`](creativity/README.md).

| hacker | bw | simple |
| --- | --- | --- |
| ![hacker](screenshots/creativity/hacker.png) | ![bw](screenshots/creativity/bw.png) | ![simple](screenshots/creativity/simple.png) |

| old-era | playful |
| --- | --- |
| ![old-era](screenshots/creativity/old-era.png) | ![playful](screenshots/creativity/playful.png) |

## Status

- [x] Arch cloud image downloaded + SHA256 verified, provisioned frozen template `base_completed.qcow2`
- [x] 6 WMs: Hyprland, Sway, niri, River (classic), labwc, Wayfire
- [x] Minimal apps: foot, fish + starship, fastfetch, yazi, helix, rustup, bun, firefox, htop
- [x] Noctalia top bar: full length, 2 px corners, theme `vmwm` (slate + cyan `#45aed1`)
- [x] Bar right side: color picker, screenshot, annotate + hoverable shortcut cheat-sheet (keyboard icon)
- [x] Shortcuts mirroring host `~/.config/hypr/hyprland.lua`
- [x] Simple animations (Hyprland, niri, Wayfire) + touchpad gestures (Hyprland, Sway, niri, Wayfire)
- [x] 3 wallpapers (lab / nature / black & white tree) and per-WM screenshot folders
- [x] Shell experiment: Noctalia vs Waybar (`screenshots/shell-waybar/`)
- [x] Creativity folder: bash Hyprland theme switcher (hacker, bw, simple, old-era, playful) + `screenshots/creativity/`
- [x] `teardown.sh` removes everything without host residue

## Requirements (host)

Already present on this machine: `qemu-system-x86_64` (virgl), `qemu-img`,
`/dev/kvm` (world rw), `socat`, `magick`, `python3` (+ Pillow for
`make-wallpapers.py`), `curl`, `ssh-keygen`, `tar`. No root needed.
`setup-host.sh` is the original host-check script from the planning phase
(optional, unused by the workflow below).

## Layout

| Path | Contents |
| --- | --- |
| `images/Arch-Linux-x86_64-cloudimg.qcow2` | pristine Arch cloud image (read-only backing) |
| `images/base_completed.qcow2` | completed, frozen (read-only) base template: packages + configs + wallpapers |
| `images/wm-<wm>.qcow2` | per-WM overlay (small diff on `base_completed.qcow2`, selected session) |
| `images/shell-waybar.qcow2` | throwaway overlay for the Waybar shell experiment |
| `cloud-init/` | NoCloud user-data/meta-data served to the guest on first boot |
| `ssh/` | lab-only SSH key (`id_lab`) + `known_hosts` — never `~/.ssh` |
| `configs/` | source of truth: fish, foot, starship, Noctalia (settings + palette), 6 WMs |
| `shared/wallpaper.png`, `shared/wallpapers/` | `lab.png` (current VMWM LAB), `nature.png`, `bw-tree.png` |
| `scripts/` | run/stop/ssh/screenshot/provision/capture/experiment helpers |
| `screenshots/` | `<wm>/{lab,nature,bw-tree}.png`, `hyprland/launcher.png`, `shell-waybar/` |
| `logs/`, `run/` | logs + runtime pid/socket/tmp files (safe to delete when VMs are off) |

### Why is `base_completed.qcow2` 2.6 GB and each overlay ~70 MB?

All images are qcow2 copy-on-write layers, not independent disks:

```text
Arch-Linux-x86_64-cloudimg.qcow2   544 MB   pristine downloaded image (read-only backing)
└─ base_completed.qcow2            2.6 GB   read-only template: ALL installed packages + configs
   ├─ wm-hyprland.qcow2            ~70 MB   only blocks written after this overlay was created
   ├─ wm-sway.qcow2                ~75 MB
   ├─ wm-niri.qcow2                ~87 MB
   ├─ wm-river.qcow2               ~68 MB
   ├─ wm-labwc.qcow2               ~72 MB
   ├─ wm-wayfire.qcow2             ~70 MB
   └─ shell-waybar.qcow2          118 MB   includes the extra waybar package installed here
```

`base_completed.qcow2` stores every block changed while installing the WMs,
Noctalia, Firefox, yazi/helix/rustup/bun, fonts, provisioning, etc.
Each `wm-*.qcow2` only records the blocks that differ once that VM boots
(session file, logs, home-dir files, caches), so they stay tiny until an
overlay installs new packages or writes lots of data. All of it lives inside
the lab directory and is removed by `./teardown.sh`.

**Screenshots are a frozen baseline** (`screenshots/`): do not rerun
`capture-all.sh` or `experiment-shells.sh` unless explicitly requested.
`images/base_completed.qcow2` is frozen (`chmod 444`) and is never booted
directly — new VMs are created as overlays on top of it.

## Quick start

```bash
cd /Xtra/VMWM_TEST

./scripts/run-vm.sh wm-hyprland        # boot a WM overlay (virgl + egl-headless)
./scripts/lab-ssh.sh wm-hyprland       # shell in the VM (user lab, no password)
./scripts/screenshot.sh wm-hyprland    # grim screenshot -> screenshots/wm-hyprland-<ts>.png
./scripts/stop-vm.sh wm-hyprland       # clean in-guest poweroff (or: stop-vm.sh --all)

# switch compositor / wallpaper on any running VM (takes effect next boot;
# vmwm-bg also switches the Noctalia wallpaper live)
./scripts/lab-ssh.sh wm-hyprland 'sudo vmwm-use niri'
./scripts/lab-ssh.sh wm-hyprland 'sudo vmwm-bg nature && sudo reboot'

# optional plain VNC console instead of virgl (niri needs virgl)
VMWM_GL=0 ./scripts/run-vm.sh wm-hyprland   # VNC on 127.0.0.1:5901

# rebuild all per-WM overlays + 18 screenshots from scratch (manual only —
# screenshots/ is a frozen baseline, do not rerun unless asked)
./scripts/capture-all.sh
# Waybar shell experiment (throwaway overlay, ~4 min)
./scripts/experiment-shells.sh
```

VM access: SSH `lab@127.0.0.1:2222` (key `ssh/id_lab`, passwordless `sudo`).
TTY1 auto-logs in as `lab` (fish) and starts `/usr/local/bin/vmwm-session`,
which reads `/etc/vmwm/session` and launches the selected compositor inside
`dbus-run-session`. `/usr/local/bin/vmwm-autostart` starts Noctalia (top bar,
launcher, notifications, wallpaper) and three demo terminals: fastfetch in
fish + starship, yazi and htop. `vmwm-bg` picks `/etc/vmwm/background`
(`lab`, `nature`, `bw-tree`). Screenshots come from `grim` inside the
compositor because QEMU `egl-headless` has no host surface to dump.

Other helpers: `scripts/fetch-image.sh`, `scripts/init.sh`,
`scripts/provision.sh <vm>`, `scripts/new-vm.sh <name> --backing base_completed`,
`scripts/make-wallpaper.sh`, `scripts/make-wallpapers.py`.

## Guest software (minimal, official `extra` repo)

- Compositors: `hyprland` 0.57.2, `sway` 1.12, `niri` 26.04,
  `river-classic` 0.3.18 (`river` + `riverctl` + `rivertile`), `labwc` 0.20.3,
  `wayfire` 0.11.0
- Shell / bar / launcher / wallpaper: `noctalia` 5.8.0 (single native Wayland shell)
- Terminal & shell: `foot` 1.29.0, `fish` 4.9.3 (login shell), `starship` 1.28.1
- Requested apps: `yazi` 26.9.1 (Rust file manager), `helix` 25.07.1 (`hx`, Rust),
  `rustup` 1.29.4 (Rust toolchain installer, run `rustup default stable` on demand),
  `bun` 1.4.5, `firefox` 162.0.1, `fastfetch`, `htop` 3.5.3
- Helpers only: `grim`, `slurp`, `wl-clipboard`, `xorg-xwayland`, `swaybg`
  (Waybar experiment), `JetBrainsMono Nerd Font`, `DejaVu Sans`

## Look & feel

- **Noctalia** follows the lab colour theme: custom palette
  `configs/noctalia/palettes/vmwm.json` (format v2: slate surfaces
  `#0f172a`/`#16233b`, cyan primary `#45aed1`, purple `#a78bfa`, teal `#22d3ee`,
  Tokyo-Night-style terminal ramp) selected with `source = "custom"`,
  `custom_palette = "vmwm"`.
- **Top bar**: full length (`margin_ends = 0`), 2 px corners, 32 px tall,
  padding 16 / widget spacing 10; widgets: launcher + workspaces | clock |
  color picker, screenshot, annotate, shortcuts, network, session (no
  media/tray/clipboard/bluetooth/battery clutter).
  - Color picker (`color_picker` widget / `Super+C`): Noctalia loupe with
    hex + RGB preview, click copies `#RRGGBB`.
  - Screenshot (`screenshot` widget / `Print`): region capture → Noctalia
    annotation editor → saved to `~/Pictures/Screenshots` + clipboard;
    right-click the icon or `Shift+Print` for fullscreen. Set in
    `[shell.screenshot]` (`annotate = true`, `copy_to_clipboard = true`).
  - Annotate (`custom_button`, pencil glyph / `Super+Shift+D`):
    `noctalia msg annotate` live screen-annotation overlay (pen, highlighter,
    shapes, arrows, text, freeze with `Z`).
  - Shortcuts (`custom_button`, keyboard glyph): **hover it** to show the full
    shortcut cheat-sheet tooltip (`[widget.shortcuts] tooltip`), no click
    action.
- **Windows**: 3 px borders, active `#45aed1`, rounding 3 px (Hyprland, niri,
  labwc), gaps 8 inner / 12 outer (niri 10, River 8/12), slim dark titlebars on
  labwc/Wayfire; foot dark translucent theme (JetBrainsMono Nerd Font 9 pt).
- **Animations** (simple, visible): Hyprland popin/slide/fade/border curves +
  vertical workspace slide; niri default open/close/movement animations;
  Wayfire `animate` plugin defaults (zoom 400 ms). Sway, River and labwc have
  no built-in animations. Noctalia adds its own panel/launcher transitions.
- **Demo windows**: `vmwm-autostart` opens foot + fastfetch (fish + starship
  prompt), foot + yazi (`configs/yazi/yazi.toml` hides the parent column so it
  stays readable in narrow tiles) and foot + htop. Sway columns are resized
  after launch (`yazi 24% | fastfetch 36% | htop 40%`), niri uses per-app
  column-width rules, labwc uses explicit window rules.
- **yazi** uses a custom square, flat theme (`configs/yazi/theme.toml`):
  no rounded pill/capsule separators, no file/folder icons, a flat cyan
  highlight bar (`#45aed1` on `#04121b`), square `NOR`/size badges and
  understated slate separators.
- **Wallpapers**: `lab` (VMWM LAB, current), `nature` (mountain lake sunrise,
  generated by `scripts/make-wallpapers.py`), `bw-tree` (black & white lone
  tree, generated by `scripts/make-wallpapers.py`).

## Shortcuts (same as host `~/.config/hypr/hyprland.lua`)

Apps: `Super+Return` terminal (foot), `Super+E` file manager (yazi),
`Super+B` browser (Firefox), `Super+P` Noctalia launcher
(`noctalia msg panel-toggle launcher`), `Super+C` Noctalia color picker,
`Print` region screenshot → annotate editor, `Shift+Print` fullscreen
screenshot, `Super+Shift+D` live screen annotation (`noctalia msg annotate`),
`Super+Q` close, `Super+Space` toggle floating, `Super+M` fullscreen,
`Super+Arrows` focus, `Super+Shift+Arrows` move window, `Super+1..4` /
`Super+Shift+1..4` workspaces, `Super+T` toggle split, `Super+LMB` move /
`Super+RMB` resize. Hover the keyboard icon on the top bar to see this list.

The VM uses a **US layout** so the physical `1..4` keys trigger `Super+1..4`
directly (host config uses fr/azerty + symbol keysyms). Only shortcuts with a
real equivalent are bound:

| Shortcut | Hyprland | Sway | niri | River (classic) | labwc | Wayfire |
| --- | --- | --- | --- | --- | --- | --- |
| `Super+Return` foot | yes | yes | yes | yes | yes | yes |
| `Super+E` yazi | yes | yes | yes | yes | yes | yes |
| `Super+B` Firefox | yes | yes | yes | yes | yes | yes |
| `Super+P` Noctalia launcher | yes | yes | yes | yes | yes | yes |
| `Super+C` color picker | yes | yes | yes | yes | yes | yes |
| `Print` screenshot region → annotate | yes | yes | yes | yes | yes | yes |
| `Shift+Print` fullscreen screenshot | yes | yes | yes | yes | yes | yes |
| `Super+Shift+D` live annotation | yes | yes | yes | yes | yes | yes |
| `Super+Q` close | yes | yes | yes | yes | yes | yes |
| `Super+Space` float / maximize | float | float | float | float | maximize | maximize |
| `Super+M` fullscreen | yes | yes | yes | yes | yes | yes |
| `Super+Arrows` focus | yes | yes | yes | yes | snap to edge | yes (simple-tile) |
| `Super+Shift+Arrows` move | yes | yes | yes | yes | — | grid slots |
| `Super+1..4` workspaces | yes | yes | yes | tags 1/2/4/8 | desktops | yes |
| `Super+Shift+1..4` move to ws | yes | yes | yes | yes | yes | yes |
| `Super+T` toggle split | yes | yes | — | — | — | — |
| `Super+LMB/RMB` drag/resize | yes | yes (floating_modifier) | — | yes | — | yes |

### Touchpad gestures

| Compositor | Gestures |
| --- | --- |
| Hyprland | 3-finger swipe horizontal / vertical → workspace (`hl.gesture`) |
| Sway | 3-finger swipe left/right → workspace next/prev; up → fullscreen; down → floating (`bindgesture`) |
| niri | built in: 3-finger horizontal swipe → workspaces; 4-finger swipe up → overview |
| Wayfire | `vswipe` plugin, 3-finger horizontal/vertical swipe between workspaces |
| River, labwc | no built-in gesture support (not bound) |

## Screenshots

Each WM folder holds the same session with **fastfetch (fish + starship),
yazi and htop** open, on the three backgrounds: `lab.png`, `nature.png`,
`bw-tree.png`.

```text
screenshots/
  hyprland/  lab.png  nature.png  bw-tree.png  launcher.png  shortcuts-tooltip.png
  sway/      lab.png  nature.png  bw-tree.png
  niri/      lab.png  nature.png  bw-tree.png
  river/     lab.png  nature.png  bw-tree.png
  labwc/     lab.png  nature.png  bw-tree.png
  wayfire/   lab.png  nature.png  bw-tree.png
  shell-waybar/  waybar-sway.png  waybar-niri.png
```

`hyprland/launcher.png` shows the Noctalia launcher opened with `Super+P`
(captured on the `bw-tree` wallpaper). `hyprland/shortcuts-tooltip.png` shows
the keyboard bar icon hovered with the full shortcut cheat-sheet open (also
demonstrates the right-side color picker / screenshot / annotate buttons).

### Shell experiment (Noctalia vs Waybar)

`scripts/experiment-shells.sh` installs Waybar only in the throwaway overlay
`images/shell-waybar.qcow2` (base image and WM overlays stay minimal) and runs
it on Sway and niri with the same slate/cyan theme and 3 windows. Results:
`screenshots/shell-waybar/waybar-sway.png`, `waybar-niri.png`.

Findings:

- **Noctalia** (default): one native binary gives the full-length bar with
  rounded-2 px capsules, workspace pills with per-compositor backends, clock,
  network, session/power, launcher (`Super+P`), notifications, wallpaper
  switching with transitions, OSDs and control center. Same config works on
  all 6 compositors; only River and Wayfire lack workspace-pill integration
  (they show a single workspace badge / nothing).
- **Waybar**: small and fast, but bar-only. Each compositor needs its own
  module names (`sway/workspaces` vs `niri/workspaces`), and a full desktop
  still needs extra tools for launcher (`fuzzel`), notifications (`mako`),
  wallpaper (`swaybg`), which the minimal lab deliberately does not install.
  Its workspace buttons are flat/triangular (no pill capsule) unless styled
  per compositor; clock and network/volume modules worked fine on both.
- Verdict: keep Noctalia as the single shell; Waybar overlay is only for the
  experiment and can be deleted or rebuilt with the script.

## Driver / notes

- VMs default to `-device virtio-vga-gl -display egl-headless` (QEMU virgl):
  niri refuses software EGL and Hyprland/Noctalia render smoother. `VMWM_GL=0`
  switches to plain `virtio-vga` + VNC on `127.0.0.1:5901`.
- `scripts/stop-vm.sh` powers off from inside the guest first (flushes qcow2),
  then falls back to QEMU monitor quit / signals.
- River is the official `river-classic` package (new `river` 0.5 is only the
  compositor, without a built-in window manager).

## Teardown

```bash
./teardown.sh          # asks for confirmation
./teardown.sh --yes    # no prompt
```

Stops every lab VM + the seed HTTP server, then removes `/Xtra/VMWM_TEST`
itself. Nothing outside that directory was created: lab SSH key in `ssh/`,
cloud-init data in `cloud-init/`, QEMU temp/cache files in `run/tmp`,
screenshots/logs/images all inside the lab; `~/.ssh`, shell config and system
packages on the host are untouched.

## Manual base rebuild (only if needed)

```bash
./scripts/fetch-image.sh           # download + verify Arch cloud image
./scripts/init.sh                  # lab SSH key + cloud-init files
./scripts/new-vm.sh base_completed # overlay backed by the cloud image
./scripts/run-vm.sh base_completed # boots into Hyprland; SSH on 127.0.0.1:2222
./scripts/lab-ssh.sh base 'sudo pacman -Syu --noconfirm && sudo reboot'
# install: hyprland sway niri river-classic labwc wayfire noctalia foot fish
#          starship yazi helix rustup bun firefox fastfetch htop grim slurp
#          wl-clipboard xorg-xwayland fonts (see logs/base-pacman-*.log)
./scripts/provision.sh base_completed
./scripts/lab-ssh.sh base_completed 'sudo reboot'
./scripts/stop-vm.sh base_completed && chmod 444 images/base_completed.qcow2
```

(When booting an old image for the first time, cloud-init takes ~30 s on
boot; that is normal.)
