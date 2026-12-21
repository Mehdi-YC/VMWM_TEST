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
4 themes (`hacker`, `bw`, `simple`, `old-era`) built without adding
any package; the main-branch Hyprland/Noctalia configs stay as they are.
Switch inside the VM with `vmwm-hypr-theme [next|prev|<theme>]`, the Noctalia
palette icon, or `Super+Alt+T`. Details: [`creativity/README.md`](creativity/README.md).

| hacker | bw | simple |
| --- | --- | --- |
| ![hacker](screenshots/creativity/hacker.png) | ![bw](screenshots/creativity/bw.png) | ![simple](screenshots/creativity/simple.png) |

| old-era |
| --- |
| ![old-era](screenshots/creativity/old-era.png) |

Every theme also has its own **lock screen widgets/transition**
(`screenshots/creativity/lockscreen-<theme>.png`), an animated cycle
(`screenshots/creativity/theme-cycle.gif`) and an interactive gallery page:
[`creativity/gallery/index.html`](creativity/gallery/index.html).

## Status

- [x] Arch cloud image downloaded + SHA256 verified, provisioned frozen template `base_completed.qcow2`
- [x] 6 compositors: Hyprland (creativity theme sessions only), Sway, niri, labwc, Wayfire, and minimal **dwl** (dwl + dwlb bar + wmenu search, no Noctalia, lowest RAM)
- [x] Minimal apps: foot, fish + starship, fastfetch, yazi, helix, rustup, bun, firefox, htop, thunar
- [x] Dev/containers: opencode (+ripgrep), git, podman (rootless), podman-compose, lazydocker
- [x] French AZERTY (`fr`/`azerty`) keyboard in every compositor, creativity theme, Hyprland main config and Ly/console
- [x] Noctalia top bar: full length, 2 px corners, theme `vmwm` (slate + cyan `#45aed1`)
- [x] Bar right side: color picker, screenshot, annotate + hoverable shortcut cheat-sheet (keyboard icon)
- [x] Shortcuts mirroring host `~/.config/hypr/hyprland.lua`
- [x] Simple animations (Hyprland, niri, Wayfire) + touchpad gestures (Hyprland, Sway, niri, Wayfire)
- [x] 3 wallpapers (lab / nature / black & white tree) and per-WM screenshot folders
- [x] Shell experiment: Noctalia vs Waybar (`screenshots/shell-waybar/`)
- [x] Creativity folder: bash Hyprland theme switcher (hacker, bw, simple, old-era) + `screenshots/creativity/`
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
| `configs/` | source of truth: fish, foot, starship, Noctalia (settings + palette), 6 compositors (incl. dwl/dwlb compile-time configs) |
| `vendor/` | vendored dwl + dwlb upstream sources (offline build, licences included) |
| `prebuilt/x86_64/` | tested stripped `dwl` + `dwlb` binaries (installed by `provision.sh`, checksums in `prebuilt/README.md`) |
| `shared/wallpaper.png`, `shared/wallpapers/` | `lab.png` (current VMWM LAB), `nature.png`, `bw-tree.png` |
| `scripts/` | run/stop/ssh/screenshot/provision/build-dwl/capture/experiment helpers |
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

# one VM holds every compositor (Hyprland theme sessions, Sway, Niri, labwc, Wayfire)
# and every creativity Hyprland theme; pick one in the Ly login manager.
./scripts/run-vm.sh creativity         # boot the single lab VM (virgl + egl-headless)
./scripts/lab-ssh.sh creativity        # shell in the VM (user lab, no password)
./scripts/screenshot.sh creativity     # grim screenshot -> screenshots/creativity-<ts>.png
./scripts/stop-vm.sh creativity        # clean in-guest poweroff (or: stop-vm.sh --all)

# wallpaper / default session fallback helpers
./scripts/lab-ssh.sh creativity 'sudo vmwm-bg nature && sudo reboot'

# optional plain VNC console instead of virgl (niri needs virgl)
VMWM_GL=0 ./scripts/run-vm.sh creativity   # VNC on 127.0.0.1:5901

# rebuild all per-WM overlays + 18 screenshots from scratch (manual only —
# screenshots/ is a frozen baseline, do not rerun unless asked)
./scripts/capture-all.sh
# Waybar shell experiment (throwaway overlay, ~4 min)
./scripts/experiment-shells.sh
```

VM access: SSH `lab@127.0.0.1:2222` (key `ssh/id_lab`, passwordless `sudo`).
TTY1 runs the minimal **Ly** TUI display manager (`ly@tty1`), which lists all
compositors and creativity Hyprland themes from `/usr/share/wayland-sessions`
and `/usr/local/share/wayland-sessions`. Each entry launches
`/usr/local/bin/vmwm-session <compositor> [theme]`, which installs the
matching configs and starts the session inside `dbus-run-session`.
`/usr/local/bin/vmwm-autostart` starts only Noctalia (top bar, launcher,
notifications, wallpaper) — no demo apps are auto-started. `vmwm-bg` picks
`/etc/vmwm/background` (`lab`, `nature`, `bw-tree`). Screenshots come from
`grim` inside the compositor because QEMU `egl-headless` has no host surface
to dump.

Other helpers: `scripts/fetch-image.sh`, `scripts/init.sh`,
`scripts/provision.sh <vm>`, `scripts/new-vm.sh <name> --backing base_completed`,
`scripts/make-wallpaper.sh`, `scripts/make-wallpapers.py`.

## Guest software (minimal, official `extra` repo)

- Compositors: `hyprland` 0.57.2 (only the `Hyprland · <theme> (creativity)`
  sessions are exposed in Ly), `sway` 1.12, `niri` 26.04, `labwc` 0.20.3,
  `wayfire` 0.11.0, and **dwl** (`666a0c4`, Codeberg `dwl/dwl` against
  `wlroots0.20`) with **dwlb** (`48dbe0`, `kolunmi/dwlb`) as the bar and
  **wmenu-run** as search/launcher. Their source is vendored in `vendor/`
  (offline build), tested binaries live in `prebuilt/x86_64/` (installed by
  `scripts/provision.sh <vm>`), and `scripts/build-dwl.sh <vm>` rebuilds from
  `configs/dwl/config.h` and `configs/dwlb/config.h`.
- Shell / bar / launcher / wallpaper: `noctalia` 5.8.0 (single native Wayland shell)
- Terminal & shell: `foot` 1.29.0, `fish` 4.9.3 (login shell), `starship` 1.28.1
- Requested apps: `yazi` 26.9.1 (Rust file manager), `helix` 25.07.1 (`hx`, Rust),
  `rustup` 1.29.4 (Rust toolchain installer, run `rustup default stable` on demand),
  `bun` 1.4.5, `firefox` 162.0.1, `fastfetch`, `htop` 3.5.3
- GUI file manager: `thunar` 4.20.11 with `gvfs` 1.62 (trash, USB mounting,
  network), `tumbler` 4.20.2 (thumbnails), `thunar-volman` 4.20, `xdg-utils`
  1.2.1. GTK3 (and Thunar) use Adwaita-dark + a per-theme accent selection
  in `~/.config/gtk-3.0/{settings.ini,gtk.css}`.
- Dev / containers: `opencode` 2.6.7 (+ `ripgrep` 16.0), `git` 2.56.1,
  `podman` 6.2.1 (rootless, `passt` + `crun` + `netavark`, user unit
  `podman.socket` enabled), `podman-compose` 1.6.0, `lazydocker` 0.25.2.
  `DOCKER_HOST=unix:///run/user/1000/podman/podman.sock` is exported in fish
  when the socket exists, so `lazydocker` (and docker clients) see podman.
  Package count with all of this: **530** (`pacman -Q`, 55 explicit).
- Helpers only: `grim`, `slurp`, `wl-clipboard`, `xorg-xwayland`, `swaybg`
  (Waybar experiment), `wmenu`/`bemenu` (dwl search), `tllist`, `make`,
  `pkgconf`, `JetBrainsMono Nerd Font`, `DejaVu Sans`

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
- **Windows**: 3 px borders, active `#45aed1`, rounding 8 px default
  (Hyprland, niri, labwc; adjustable 0/4/8/12 px), gaps 8 inner / 12 outer (niri 10), slim dark titlebars on
  labwc/Wayfire; foot dark translucent theme (JetBrainsMono Nerd Font 14 pt).
- **Animations** (snappy): Hyprland speed **2** (200 ms) for all leaves,
  popin/slide/fade/border curves + vertical workspace slide; niri default
  open/close/movement animations; Wayfire `animate` plugin defaults
  (zoom 400 ms). Sway and labwc have no built-in animations. Noctalia
  adds its own panel/launcher transitions. The creativity themes also use
  speed 2.
- **No demo auto-start**: `vmwm-autostart` starts only Noctalia; open foot,
  yazi (`Super+E`), Thunar (`Super+Shift+E`) and htop (`foot -e htop`)
  yourself.
- **dwl (minimal / lowest RAM)**: the `dwl` session deliberately skips
  Noctalia, wallpaper daemon and other autostarted services. `dwl` draws only
  a flat `#0b1220` root color and 2 px slate/cyan borders; `dwlb` is a
  separate ~80 KB bar with 4 workspaces, window title and a tiny shell clock
  loop (`date` every 20 s); `Super+P` opens `wmenu-run` (fallback
  `bemenu-run`) for application search. Same `Super` shortcuts as the other
  sessions where dwl supports them (tiling, tags 1–4 and AZERTY `& é " '`,
  `Super+j/k` or arrows to cycle windows, `Super+h/l` to resize master,
  `Super+i/d` master count, `Super+Shift+Q` quits dwl). Touchpad defaults:
  tap-to-click, tap-and-drag, 2-finger scroll.
- **Thunar (GUI file manager)**: `Super+Shift+E` opens Thunar (yazi stays on
  `Super+E`). Uses dark Adwaita with the current theme's accent for selection
  (`~/.config/gtk-3.0/`, generated per theme); trash, USB auto-mount and
  network browsing work through `gvfs`.
- **Corner radius widget**: the bar's **radius** widget (`border-radius`
  icon) cycles the corner radius through **0, 4, 8 and 12 px** via
  `vmwm-radius` and applies it everywhere: Hyprland windows, Noctalia
  panels/bar/launcher (`corner_radius_scale`) and GTK3 apps like Thunar
  (`~/.config/gtk-3.0/vmwm-radius.css`). The chosen radius persists across
  theme switches and sessions.
- **yazi** uses a custom square, flat theme (`configs/yazi/theme.toml`):
  no rounded pill/capsule separators, no file/folder icons, a flat cyan
  highlight bar (`#45aed1` on `#04121b`), square `NOR`/size badges and
  understated slate separators.
- **Wallpapers**: `lab` (VMWM LAB, current), `nature` (mountain lake sunrise,
  generated by `scripts/make-wallpapers.py`), `bw-tree` (black & white lone
  tree, generated by `scripts/make-wallpapers.py`).

## Shortcuts (same as host `~/.config/hypr/hyprland.lua`)

Apps: `Super+Return` terminal (foot), `Super+E` file manager (yazi),
`Super+Shift+E` GUI file manager (Thunar),
`Super+B` browser (Firefox), `Super+P` / **tap `Super` alone** Noctalia
launcher (`noctalia msg panel-toggle launcher`; on dwl `Super+P` opens
`wmenu-run` search), `Super+C` Noctalia color picker,
`Print` region screenshot → annotate editor, `Shift+Print` fullscreen
screenshot, `Super+Shift+D` live screen annotation (`noctalia msg annotate`),
`Super+Q` close, `Super+Space` toggle floating, `Super+M` fullscreen,
`Super+Arrows` focus, `Super+Shift+Arrows` move window, `Super+1..4` /
`Super+Shift+1..4` workspaces, `Super+T` toggle split, `Super+LMB` move /
`Super+RMB` resize. On Wayfire `Super+C` is the 3D **cube** (color picker is
`Super+Shift+C`) and `Super+Tab` is the **expo** workspace overview. Hover the
keyboard icon on the top bar to see this list.

The VM uses **French AZERTY** (`fr`/`azerty`) like the host, including Ly and
the console. Workspace shortcuts work on both the digit and the AZERTY symbol
keys (`& é " '`). Only shortcuts with a real equivalent are bound:

| Shortcut | Hyprland | Sway | niri | labwc | Wayfire | dwl |
| --- | --- | --- | --- | --- | --- | --- |
| `Super+Return` foot | yes | yes | yes | yes | yes | yes |
| `Super+E` yazi | yes | yes | yes | yes | yes | yes |
| `Super+Shift+E` Thunar | yes | yes | yes | yes | yes | yes |
| `Super+B` Firefox | yes | yes | yes | yes | yes | yes |
| `Super+P` launcher/search | yes | yes | yes | yes | yes | `wmenu-run` search |
| Tap `Super` alone → launcher | yes | yes | – (no release bind) | yes (`onRelease`) | – | – (no release bind) |
| `Super+C` color picker | yes | yes | yes | yes | `Super+Shift+C` (`Super+C` = cube) | – |
| `Print` screenshot region → annotate | yes | yes | yes | yes | yes | – |
| `Shift+Print` fullscreen screenshot | yes | yes | yes | yes | yes | – |
| `Super+Shift+D` live annotation | yes | yes | yes | yes | yes | – |
| `Super+Q` close | yes | yes | yes | yes | yes | yes (quit: `Super+Shift+Q`) |
| `Super+Space` float / maximize | float | float | float | maximize | maximize | float |
| `Super+M` fullscreen | yes | yes | yes | yes | yes | yes |
| `Super+Arrows` focus | yes | yes | scrollable cols/windows | snap to edge | yes (simple-tile) | yes |
| `Super+Shift+Arrows` move | yes | move | move | — | grid slots | — |
| `Super+1..4` workspaces | yes | yes | yes | desktops | yes | yes (+ `& é " '`) |
| `Super+Shift+1..4` move to ws | yes | yes | yes | yes | yes | yes |
| `Super+T` layout | toggle split | toggle split | tabbed column | — | — | tile (`T`) / float (`F`) / monocle (`Shift+M`) |
| `Super+O` overview | — | — | toggle overview | — | — | — |
| `Super+Tab` workspace overview | — | — | previous workspace | — | expo | previous tag |
| `Super+C` cube / `Super+I` invert | — | — | — | — | cube + invert | — |
| `Super+R` column width presets | — | — | 25–100 % | — | — | — |
| `Super+Comma` / `Super+Period` | — | — | consume / expel | — | — | focus monitor (`Shift` tags to it) |
| `Super+LMB/RMB` drag/resize | yes | yes (floating_modifier) | — | — | yes | yes |

Niri extras: `Super+Shift+Slash` hotkey overlay, `Super+Home/End` first/last
column, `Super+Ctrl+F` expand column, `Super+Shift+C` center column,
`Super+U/I` or `Super+PageUp/Down` workspaces, `Super+wheel` scrolls workspaces
and columns, and the top-left hot corner opens the overview.

### Touchpad gestures

| Compositor | Gestures |
| --- | --- |
| Hyprland | 3-finger swipe horizontal / vertical → workspace (`hl.gesture`) |
| Sway | 3-finger swipe left/right → workspace next/prev; up → fullscreen; down → floating (`bindgesture`) |
| niri | built in: 3-finger horizontal swipe → workspaces; 4-finger swipe up → overview |
| Wayfire | `vswipe` plugin, 3-finger horizontal/vertical swipe between workspaces |
| labwc | no built-in gesture support (not bound) |
| dwl | no gesture engine; libinput tap-to-click, tap-and-drag and 2-finger scroll |

## Screenshots

Each WM folder holds the same session with **fastfetch (fish + starship),
yazi and htop** open, on the three backgrounds: `lab.png`, `nature.png`,
`bw-tree.png`.

```text
screenshots/
  hyprland/  lab.png  nature.png  bw-tree.png  launcher.png  shortcuts-tooltip.png
  sway/      lab.png  nature.png  bw-tree.png
  niri/      lab.png  nature.png  bw-tree.png
  labwc/     lab.png  nature.png  bw-tree.png
  wayfire/   lab.png  nature.png  bw-tree.png
  shell-waybar/  waybar-sway.png  waybar-niri.png
  creativity/    hacker.png  bw.png  simple.png  old-era.png
                 lockscreen-<theme>.png  theme-cycle.gif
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
  all compositors; only Wayfire lacks workspace-pill integration (it shows a
  single workspace badge / nothing).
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
- River was removed from the lab: Ly exposes only the theme-aware Hyprland
  sessions, Sway, Niri, labwc, Wayfire and dwl. Old `screenshots/river/` files
  are kept as frozen baseline history.
- dwl is intentionally not in the base screenshot folders: it is the
  ultra-light session (`scripts/build-dwl.sh <vm>` builds/installs it, the
  session skips Noctalia entirely).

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
./scripts/lab-ssh.sh base_completed 'sudo pacman -Syu --noconfirm && sudo reboot'
# install: hyprland sway niri labwc wayfire wmenu noctalia foot fish
#          starship yazi helix rustup bun firefox fastfetch htop grim slurp
#          wl-clipboard xorg-xwayland fonts (see logs/base-pacman-*.log)
#          (dwl/dwlb binaries are installed from prebuilt/x86_64 by provision.sh)
./scripts/provision.sh base_completed
./scripts/lab-ssh.sh base_completed 'sudo reboot'
./scripts/stop-vm.sh base_completed && chmod 444 images/base_completed.qcow2
```

(When booting an old image for the first time, cloud-init takes ~30 s on
boot; that is normal.)


## Install on a real machine (Arch Linux / Fedora)

`./install.sh` turns a real Arch or Fedora desktop into the same Hyprland +
Noctalia setup as the VM lab. It installs packages (with per-package fallback
and upstream GitHub binaries for `starship`, `opencode`, `lazydocker`, `yazi`
when they are not packaged), copies the configs user-level into `~/.config`
(existing files are backed up as `.bak.<timestamp>`), installs the helper
scripts into `~/.local/bin`, themes/wallpapers into `~/.local/share/vmwm`,
and Wayland session entries into `~/.local/share/wayland-sessions`. Everything
is user-level: only the package step (and optional `--with-ly`) uses sudo.

```bash
git clone https://github.com/Mehdi-YC/VMWM_TEST.git ~/VMWM_TEST
cd ~/VMWM_TEST
./install.sh                       # Arch or Fedora, auto-detected
./install.sh --dry-run             # show what would be done
./install.sh --theme hacker        # start with a creativity theme
./install.sh --kb-layout fr --kb-variant azerty
./install.sh --monitor eDP-1       # force the Noctalia lock-screen output
./install.sh --minimal             # skip Thunar stack + container tools
./install.sh --extra-wms           # also Sway, niri, labwc, Wayfire + minimal dwl
./install.sh --no-packages         # configs/scripts/themes only
./install.sh --with-ly             # also configure the Ly TUI login manager
```

Then log out and pick a `Hyprland · <theme> (creativity)` session in your
display manager, or run `~/.local/bin/vmwm-session hyprland <theme>` from a TTY.
The installer writes the Wayland session files; for Ly run
`./install.sh --with-ly` (needs the `ly` package; on Fedora it is not in the
default repos, so install it first or use your existing display manager).

What gets installed:

- **Packages** — Hyprland + `xdg-desktop-portal-hyprland`, Noctalia, foot,
  fish, starship, firefox, htop, fastfetch, git, curl, grim, slurp,
  wl-clipboard; JetBrains Mono Nerd Font, DejaVu + Noto fonts; yazi, helix;
  Thunar + gvfs/tumbler/thunar-volman + xdg-utils; opencode (+ripgrep), podman,
  podman-compose, lazydocker. On Fedora `opencode`, `lazydocker` and `yazi`
  are fetched from GitHub releases; `podman.socket` is enabled as a user
  service and fish sets `DOCKER_HOST` when it exists. If Hyprland/Noctalia are
  missing on Fedora, the script prints the COPR hint:
  `sudo dnf copr enable lionheartp/Hyprland && sudo dnf install hyprland xdg-desktop-portal-hyprland noctalia-git`.
- **Keyboard** — configs default to **French AZERTY** (`kb_layout = "fr"`,
  `kb_variant = "azerty"`, plus AZERTY symbol workspace binds) in the main
  config and every theme; override with `--kb-layout us` / `--kb-variant`.
  `--with-ly` also sets the console keymap via `localectl`.
- **Configs** — `~/.config/{hypr/hyprland.lua, noctalia/settings.toml,
  noctalia/palettes/*.json, foot/foot.ini, starship.toml, yazi/{yazi,theme}.toml,
  gtk-3.0/{settings.ini,gtk.css}}`, plus a fish block that adds `~/.local/bin`
  to PATH and initialises starship (your existing `config.fish` is kept).
- **Scripts** — `~/.local/bin/{vmwm-session, vmwm-autostart,
  vmwm-hypr-theme, vmwm-radius, vmwm-dwl-start}`. They resolve the share
  directory from `VMWM_SHARE`, `~/.local/share/vmwm` or
  `/usr/local/share/vmwm`.
- **Themes** — all 4 creativity themes in
  `~/.local/share/vmwm/creativity/themes` with the lock-screen `output`
  retargeted from `Virtual-1` to your detected monitor, plus wallpapers, and
  pristine copies in `~/.local/share/vmwm/default-configs` for
  `vmwm-session hyprland`.
- **Sessions** — only one per creativity theme (`Hyprland · hacker`,
  `Hyprland · bw`, `Hyprland · simple`, `Hyprland · old-era`) in
  `~/.local/share/wayland-sessions/vmwm-hyprland*.desktop`; the plain non-theme
  Hyprland entry is removed. With `--extra-wms`, a `dwl (minimal)` session is
  also written (`vmwm-dwl.desktop`).
- **Minimal dwl (`--extra-wms`)** — builds dwl + dwlb from the vendored
  sources in `vendor/` (offline; falls back to `prebuilt/x86_64` on Arch
  x86_64), installs them into `~/.local/bin`, and registers the `dwl` session.
  It uses `wmenu-run` search and the dwlb bar with no Noctalia or wallpaper
  daemon. `configs/dwl/config.h` and `configs/dwlb/config.h` are copied to
  `~/.local/share/vmwm/dwl-configs/` for reference/rebuilds.

Notes:

- The Hyprland config autostart only runs `vmwm-autostart` (which launches
  Noctalia — no demo windows/apps). The fish config is not copied verbatim
  (the VM's version auto-starts Hyprland on tty1); the installer appends only
  the PATH/starship/podman block.
- Set your wallpaper once Noctalia is running:
  `noctalia msg wallpaper-set ~/Pictures/your-wallpaper.png`.
- Switch themes live with `vmwm-hypr-theme bw` (`hacker | bw | simple |
  old-era | next | prev`), the bar palette icon, or `Super+Alt+T`. The bar
  radius widget cycles 0 / 4 / 8 / 12 px everywhere (Hyprland, Noctalia, GTK).
- Per-theme lock-screen widgets use positions tuned for 1280×800; edit
  `~/.config/noctalia/settings.toml` or `noctalia msg lockscreen-widgets-edit`
  on larger monitors. Themes ship `grace_period_seconds = 30` for the lab;
  remove that line from the theme `noctalia-settings.toml` files (and re-run
  the switcher) if you do not want passwordless unlock after locking.
- Fedora: `podman-compose` provides `podman compose`; `yazi` needs `unzip` for
  the zip release; the COPR packages are `hyprland`,
  `xdg-desktop-portal-hyprland`, `noctalia-git` when the official repo is
  missing them.
- Regenerate themes/wallpapers locally with `python3 creativity/build-assets.py`
  (needs `python-pillow`) and the GIF with `python3 creativity/make-gif.py`
  if you change anything.
