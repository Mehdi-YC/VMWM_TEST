# VMWM_TEST

Self-contained Arch Linux VM lab for trying four Wayland setups with the
**same minimal app set** and the **same shortcuts as the host Hyprland config**
(`~/.config/hypr/hyprland.lua`):

- **Hyprland + Noctalia** (single **Hyprland** login entry, opens in the **bw** theme; switch themes live inside)
- **Wayfire + Noctalia**
- **dwl** (minimal: dwlb bar + wmenu search, no Noctalia, lowest RAM)
- **SomeWM** (AwesomeWM-style Lua desktop with its own wibar)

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

| Wayfire · lab | Wayfire · nature | Wayfire · bw-tree |
| --- | --- | --- |
| ![Wayfire lab](screenshots/wayfire/lab.png) | ![Wayfire nature](screenshots/wayfire/nature.png) | ![Wayfire bw-tree](screenshots/wayfire/bw-tree.png) |

| SomeWM · lab (own wibar) |
| --- |
| ![SomeWM lab](screenshots/somewm/lab.png) |

| hacker | bw | simple | old-era |
| --- | --- | --- | --- |
| ![hacker](screenshots/creativity/hacker.png) | ![bw](screenshots/creativity/bw.png) | ![simple](screenshots/creativity/simple.png) | ![old-era](screenshots/creativity/old-era.png) |

Every creativity theme also has its own lock screen
(`screenshots/creativity/lockscreen-<theme>.png`) and an animated cycle
(`screenshots/creativity/theme-cycle.gif`).

## Creativity: Hyprland theme switcher

A separate `creativity/` folder adds a bash-only Hyprland theme switcher with
**16 drop-in themes**: `hacker`, `bw`, `simple`, `old-era`, plus twelve static
(no-motion) modern experiments — `aurora` (floating bottom glass capsule bar
+ left dock + desktop clock), `sakura` (light left side rail + right dock),
`solstice` (right rail + bottom dock), `atelier` (abstract art, floating
top pill bar + left dock), `islands` (separate transparent floating icon
islands with no bar background), `lagoon` (blue glass control center +
floating dock), `paper` (beige editorial transparent top bar + paper side
dock), `folio` (minimal paper-like, no dock, pastel dune), `aubergine`
(Ubuntu-style aubergine top panel + left side dock), `luna` (Windows XP-style
blue bottom taskbar + green hill), `mica` (Windows 11-style centered acrylic
taskbar + blue nebula) and `aqua` (macOS-style translucent menu bar + glass
dock + Big Sur coast). Drop a valid folder into
`creativity/themes/` and it is discovered automatically — no hardcoded theme
list, no extra packages. Ly shows a single **Hyprland** entry that always opens
into the **bw** theme; switch inside the VM with the **wmenu picker**
(`vmwm-hypr-theme pick`, the Noctalia palette icon, or `Super+Alt+T`) which
lists themes **and** border-radius options in one menu, or use
`vmwm-hypr-theme [next|prev|<theme>]`. Details:
[`creativity/README.md`](creativity/README.md).

## Status

- [x] Arch cloud image downloaded + SHA256 verified, provisioned frozen template `base_completed.qcow2`
- [x] 4 compositors: Hyprland (single **Hyprland** entry, starts in bw, live theme switcher), Wayfire (Noctalia), minimal **dwl** (dwl + dwlb bar + wmenu search, no Noctalia), and **SomeWM** 2.1.0 (Lua desktop with system tray, built from source)
- [x] Minimal apps: foot, fish + starship, fastfetch, yazi, helix, rustup, **bun 1.5.0**, **Ladybird** 2026.51.2 (AppImage), htop, thunar
- [x] Dev/containers: opencode (+ripgrep), git, podman (rootless), podman-compose, lazydocker
- [x] French AZERTY (`fr`/`azerty`) keyboard in every compositor, creativity theme, Hyprland main config, SomeWM and Ly/console
- [x] Noctalia top bar: full length, 2 px corners, theme `vmwm` (slate + cyan `#45aed1`)
- [x] Bar right side: color picker, screenshot, annotate + hoverable shortcut cheat-sheet (keyboard icon)
- [x] Shortcuts mirroring host `~/.config/hypr/hyprland.lua`
- [x] Simple animations (Hyprland, Wayfire) + touchpad gestures (Hyprland, Wayfire)
- [x] 3 wallpapers (lab / nature / black & white tree)
- [x] Creativity folder: bash Hyprland theme switcher, 16 drop-in themes (hacker, bw, simple, old-era + static aurora, sakura, solstice, atelier, islands, lagoon, paper, folio, aubergine, luna, mica, aqua), unified wmenu theme/radius picker
- [x] `teardown.sh` removes everything without host residue

## Requirements (host)

Already present on this machine: `qemu-system-x86_64` (virgl), `qemu-img`,
`/dev/kvm` (world rw), `socat`, `magick`, `python3` (+ Pillow for
`make-wallpapers.py`), `curl`, `ssh-keygen`, `tar`. No root needed.

## Layout

| Path | Contents |
| --- | --- |
| `images/Arch-Linux-x86_64-cloudimg.qcow2` | pristine Arch cloud image (read-only backing) |
| `images/base_completed.qcow2` | completed, frozen (read-only) base template: packages + configs + wallpapers |
| `images/wm-<wm>.qcow2` | per-session overlay (small diff on `base_completed.qcow2`, selected session) |
| `cloud-init/` | NoCloud user-data/meta-data served to the guest on first boot |
| `ssh/` | lab-only SSH key (`id_lab`) + `known_hosts` — never `~/.ssh` |
| `configs/` | source of truth: fish, foot, starship, Noctalia (settings + palette), Hyprland, Wayfire, SomeWM, dwl/dwlb compile-time configs |
| `vendor/` | vendored dwl + dwlb upstream sources (offline build, licences included) |
| `prebuilt/x86_64/` | tested stripped `dwl` + `dwlb` binaries (installed by `provision.sh`, checksums in `prebuilt/README.md`) |
| `shared/wallpapers/` | `lab.png`, `nature.png` (default, 4K 3840×2400), `bw-tree.png` |
| `screenshots/` | `hyprland/`, `wayfire/`, `somewm/`, `creativity/` captures |
| `scripts/` | run/stop/ssh/provision/build-dwl/build-somewm/wallpaper helpers |
| `logs/`, `run/` | logs + runtime pid/socket/tmp files (safe to delete when VMs are off) |

### Why is `base_completed.qcow2` 2.6 GB and each overlay ~70 MB?

All images are qcow2 copy-on-write layers, not independent disks:

```text
Arch-Linux-x86_64-cloudimg.qcow2   544 MB   pristine downloaded image (read-only backing)
└─ base_completed.qcow2            2.6 GB   read-only template: ALL installed packages + configs
   └─ wm-*.qcow2                   ~70 MB   only blocks written after this overlay was created
```

`base_completed.qcow2` stores every block changed while installing the
compositors, Noctalia, yazi/helix/rustup/bun, fonts, provisioning, etc.
Each `wm-*.qcow2` only records the blocks that differ once that VM boots
(session file, logs, home-dir files, caches), so they stay tiny until an
overlay installs new packages or writes lots of data. All of it lives inside
the lab directory and is removed by `./teardown.sh`.

`images/base_completed.qcow2` is frozen (`chmod 444`) and is never booted
directly — new VMs are created as overlays on top of it.

## Quick start

```bash
cd /Xtra/VMWM_TEST

# one VM holds every compositor: Hyprland (starts in bw, themes switch live),
# Wayfire, dwl and SomeWM; pick one in the Ly login manager.
./scripts/run-vm.sh creativity         # boot the single lab VM (virgl + egl-headless)
VMWM_DISPLAY=gtk ./scripts/run-vm.sh creativity   # same, visible QEMU window
./scripts/lab-ssh.sh creativity        # shell in the VM (user lab, no password)
./scripts/stop-vm.sh creativity        # clean in-guest poweroff (or: stop-vm.sh --all)

# wallpaper / default session fallback helpers
./scripts/lab-ssh.sh creativity 'sudo vmwm-bg nature && sudo reboot'

# optional plain VNC console instead of virgl
VMWM_GL=0 ./scripts/run-vm.sh creativity   # VNC on 127.0.0.1:5901
```

VM access: SSH `lab@127.0.0.1:2222` (key `ssh/id_lab`, passwordless `sudo`).
TTY1 runs the minimal **Ly** TUI display manager (`ly@tty1`), which lists
**Hyprland** (one entry, starts in the bw theme), **Wayfire**, **SomeWM** and
**dwl** from `/usr/share/wayland-sessions` and
`/usr/local/share/wayland-sessions`. Each entry launches
`/usr/local/bin/vmwm-session <compositor> [theme]`, which installs the
matching configs and starts the session inside `dbus-run-session`; the chosen
theme/wallpaper is pre-seeded in Noctalia's state so the desktop opens on it
directly (no flash of an old image before switching).
`/usr/local/bin/vmwm-autostart` starts only Noctalia (top bar, launcher,
notifications, wallpaper) for Hyprland and Wayfire — dwl and SomeWM do not
run Noctalia (dwl uses dwlb/wmenu, SomeWM has its own wibar). No demo apps
are auto-started. `vmwm-bg` picks `/etc/vmwm/background` (`lab`, `nature`,
`bw-tree`). Screenshots come from `grim` inside the compositor because QEMU
`egl-headless` has no host surface to dump.

Other helpers: `scripts/fetch-image.sh`, `scripts/init.sh`,
`scripts/provision.sh <vm>`, `scripts/new-vm.sh <name> --backing base_completed`,
`scripts/make-wallpaper.sh`, `scripts/make-wallpapers.py`,
`scripts/build-dwl.sh <vm>`, `scripts/build-somewm.sh <vm>`.

## Guest software (minimal, official `extra` repo)

- Compositors:
  - `hyprland` 0.57.2 (only one `Hyprland` entry is exposed in Ly; it starts in the bw theme and themes switch live) + Noctalia
  - `wayfire` 0.11.0 + Noctalia
  - **dwl** (`666a0c4`, Codeberg `dwl/dwl` against `wlroots0.20`) with **dwlb** (`48dbe0`, `kolunmi/dwlb`) as the bar, **wmenu-run** as search/launcher and **swaybg** for the `/etc/vmwm/background` wallpaper. Source is vendored in `vendor/` (offline build), tested binaries live in `prebuilt/x86_64/` (installed by `scripts/provision.sh <vm>`), and `scripts/build-dwl.sh <vm>` rebuilds from `configs/dwl/config.h` and `configs/dwlb/config.h`.
  - **SomeWM** 2.1.0 (AwesomeWM-compatible Wayland compositor, built from the pinned `v2.1.0` source at `/usr/local/bin/somewm`; `configs/somewm/rc.lua` provides French AZERTY, lab shortcuts, stretched `/etc/vmwm/background` wallpaper, a compact 24 px wibar and a StatusNotifier system tray; `udiskie --tray` is started only if installed (optional); `somewm-client` provides IPC; `scripts/build-somewm.sh <vm>` rebuilds/reinstalls it from https://somewm.org/docs/getting-started/installation).
- Shell / bar / launcher / wallpaper: `noctalia` 5.8.0 (native Wayland shell for Hyprland and Wayfire; SomeWM uses its own wibar, dwl uses dwlb + swaybg)
- Terminal & shell: `foot` 1.29.0, `fish` 4.9.3 (login shell), `starship` 1.28.1
- Apps: `yazi` 26.9.1 (Rust file manager), `helix` 25.07.1 (`hx`, Rust), `rustup` 1.29.4 (Rust toolchain installer, run `rustup default stable` on demand), **bun 1.5.0** (`/usr/local/bin/bun`), `fastfetch`, `htop` 3.5.3, and **Ladybird** 2026.51.2 (`ladybird-2026.51.2-Linux-x86_64.AppImage` at `/usr/local/bin/ladybird`).
- GUI file manager: `thunar` 4.20.11 with `gvfs` 1.62 (trash, USB mounting, network), `tumbler` 4.20.2 (thumbnails), `thunar-volman` 4.20, `xdg-utils` 1.2.1. GTK3 (and Thunar) use Adwaita-dark + a per-theme accent selection in `~/.config/gtk-3.0/{settings.ini,gtk.css}`.
- Dev / containers: `opencode` 2.6.7 (+ `ripgrep` 16.0), `git` 2.56.1, `podman` 6.2.1 (rootless, `passt` + `crun` + `netavark`, user unit `podman.socket` enabled), `podman-compose` 1.6.0, `lazydocker` 0.25.2. `DOCKER_HOST=unix:///run/user/1000/podman/podman.sock` is exported in fish when the socket exists, so `lazydocker` (and docker clients) see podman.
  Package count in this lab VM: **474** (`pacman -Q`, 55 explicit), with no orphaned packages; it includes optional `udiskie` + `libappindicator-gtk3` for the SomeWM tray icon, **not required by `install.sh`** (the installer package lists stay standard). Ladybird (AppImage), SomeWM (source install in `/usr/local`) and bun 1.5.0 (`/usr/local/bin`) add no pacman packages.
- Helpers only: `grim`, `slurp`, `wl-clipboard`, `xorg-xwayland`, `wmenu`, `swaybg`, `tllist`, `make`, `pkgconf`, `JetBrainsMono Nerd Font`, `DejaVu Sans`

## Look & feel

- **Noctalia** (Hyprland and Wayfire) follows the lab colour theme: custom palette
  `configs/noctalia/palettes/vmwm.json` (format v2: slate surfaces
  `#0f172a`/`#16233b`, cyan primary `#45aed1`, purple `#a78bfa`, teal `#22d3ee`,
  Tokyo-Night-style terminal ramp) selected with `source = "custom"`,
  `custom_palette = "vmwm"`.
- **Top bar**: full length (`margin_ends = 0`), 2 px corners, 32 px tall,
  padding 16 / widget spacing 10; widgets: launcher + workspaces | clock |
  color picker, screenshot, annotate, shortcuts, network, session.
  - Color picker (`color_picker` widget / `Super+C`): Noctalia loupe with
    hex + RGB preview, click copies `#RRGGBB`.
  - Screenshot (`screenshot` widget / `Print`): region capture → Noctalia
    annotation editor → saved to `~/Pictures/Screenshots` + clipboard;
    right-click the icon or `Shift+Print` for fullscreen.
  - Annotate (`custom_button`, pencil glyph / `Super+Shift+D`):
    `noctalia msg annotate` live screen-annotation overlay.
  - Shortcuts (`custom_button`, keyboard glyph): **hover it** to show the full
    shortcut cheat-sheet tooltip (`[widget.shortcuts] tooltip`).
- **Windows**: 3 px borders, active `#45aed1`, rounding 8 px default
  (Hyprland; adjustable 0/4/8/12 px), gaps 8 inner / 12 outer, slim dark
  titlebars on Wayfire; foot dark translucent theme (JetBrainsMono Nerd Font
  14 pt).
- **Animations** (snappy): Hyprland speed **2** (200 ms) for all leaves,
  popin/slide/fade/border curves + vertical workspace slide; Wayfire `animate`
  plugin defaults (zoom 400 ms). Noctalia adds its own panel/launcher
  transitions. SomeWM keeps its lightweight AwesomeWM-style client titlebars
  and its default theme switcher (`gruvbox`, `catppuccin`, `nord`).
- **No demo auto-start**: `vmwm-autostart` starts only Noctalia; open foot,
  yazi (`Super+E`), Thunar (`Super+F`) and htop (`foot -e htop`)
  yourself.
- **dwl (minimal / lowest RAM)**: the `dwl` session deliberately skips
  Noctalia and other autostarted services. `swaybg` paints
  `/etc/vmwm/background` (default `nature`, `-m stretch` so it fills the screen); `dwl` uses 2 px
  slate/cyan borders; `dwlb` is a separate ~80 KB bar with 4 workspaces,
  window title and a tiny shell clock loop (`date` every 20 s); `Super+P`
  opens `wmenu-run` for application search. Same `Super` shortcuts as the
  other sessions where dwl supports them (tiling, tags 1–4 and AZERTY
  `& é " '`, `Super+j/k` or arrows to cycle windows, `Super+h/l` to resize
  master, `Super+i/d` master count, `Super+Shift+Q` quits dwl). Touchpad
  defaults: tap-to-click, tap-and-drag, 2-finger scroll.
- **SomeWM**: starts its bundled Lua desktop from `~/.config/somewm/rc.lua`
  with French AZERTY input, lab shortcuts (`Super+Return` foot, `Super+E`
  yazi, `Super+F` Thunar, `Super+B` Ladybird, `Super+P` wmenu-run
  launcher, `Super+Q` close, `Super+Space` float, `Super+M` fullscreen,
  `Super+Arrows` focus windows, `Super+S` keybinding help, `Super+Shift+Q`
  quit), its compact 24 px wibar with numbered tags (`1`–`5`), a
  StatusNotifier **system tray** (Adwaita icons; `udiskie --tray` is started
  by `rc.lua` only if installed, for a live removable-drive tray icon), native
  stretched wallpaper using
  `/etc/vmwm/background`, and `Print` / `Shift+Print` screenshots via
  `grim`/`slurp`. `somewm-client` controls tags, clients, keybinds and
  execution from the shell.
- **Thunar (GUI file manager)**: `Super+F` opens Thunar (yazi stays on
  `Super+E`). Uses dark Adwaita with the current theme's accent for selection
  (`~/.config/gtk-3.0/`, generated per theme); trash, USB auto-mount and
  network browsing work through `gvfs`.
- **Corner radius**: chosen from the **wmenu theme picker** (0 / 4 / 8 / 12 px
  entries at the bottom) or `vmwm-radius` CLI — no separate bar icon; it
  applies everywhere: Hyprland windows, Noctalia panels/bar/launcher
  (`corner_radius_scale`) and GTK3 apps like Thunar
  (`~/.config/gtk-3.0/vmwm-radius.css`). The chosen radius persists across
  theme switches and sessions.
- **yazi** uses a custom square, flat theme (`configs/yazi/theme.toml`).
- **Wallpapers**: `nature` (4K 3840×2400 Moraine Lake sunrise photo, current
  default), `lab` (VMWM LAB), `bw-tree` (black & white lone tree); switch with
  `sudo vmwm-bg <lab|nature|bw-tree>` (live in Noctalia; SomeWM and
  dwl/swaybg read it on their next session start). Noctalia uses
  `fill_mode = "stretch"`, SomeWM stretches its image surface and dwl's
  `swaybg` runs with `-m stretch`, so wallpapers fill the screen without
  letterboxing even when the aspect ratio differs slightly.

## Shortcuts (same as host `~/.config/hypr/hyprland.lua`)

Apps: `Super+Return` terminal (foot), `Super+E` file manager (yazi),
`Super+F` GUI file manager (Thunar),
`Super+B` browser (Ladybird), `Super+P` / **tap `Super` alone** Noctalia
launcher (`noctalia msg panel-toggle launcher`; on dwl and SomeWM `Super+P`
opens `wmenu-run` search), `Super+C` Noctalia color picker,
`Print` region screenshot → annotate editor, `Shift+Print` fullscreen
screenshot, `Super+Shift+D` live screen annotation (`noctalia msg annotate`),
`Super+Q` close, `Super+Space` toggle floating, `Super+M` fullscreen,
`Super+Arrows` focus windows, `Super+Shift+Arrows` move window, `Super+1..4` /
`Super+Shift+1..4` workspaces, `Super+T` toggle split, `Super+LMB` move /
`Super+RMB` resize. On Wayfire `Super+C` is the 3D **cube** (color picker is
`Super+Shift+C`) and `Super+Tab` is the **expo** workspace overview. Hover the
keyboard icon on the top bar to see this list.

The VM uses **French AZERTY** (`fr`/`azerty`) like the host, including Ly and
the console. Workspace shortcuts work on both the digit and the AZERTY symbol
keys (`& é " '`). Only shortcuts with a real equivalent are bound:

| Shortcut | Hyprland | Wayfire | dwl | SomeWM |
| --- | --- | --- | --- | --- |
| `Super+Return` foot | yes | yes | yes | yes |
| `Super+E` yazi | yes | yes | yes | yes |
| `Super+F` Thunar | yes | yes | yes | yes |
| `Super+B` Ladybird | yes | yes | yes | yes |
| `Super+P` launcher/search | yes | yes | `wmenu-run` | `wmenu-run` |
| Tap `Super` alone → launcher | yes | – | – | – |
| `Super+C` color picker | yes | `Super+Shift+C` (`Super+C` = cube) | – | – |
| `Print` screenshot | region → annotate | region → annotate | – | fullscreen (`Shift+Print` region) |
| `Super+Shift+D` live annotation / DND | annotate | annotate | – | do-not-disturb |
| `Super+Q` close | yes | yes | yes (quit: `Super+Shift+Q`) | yes |
| `Super+Space` float / maximize | float | maximize | float | float |
| `Super+M` fullscreen | yes | yes | yes | yes |
| `Super+Arrows` focus window | yes | yes (simple-tile) | yes | yes (directional) |
| `Super+Shift+Arrows` move | yes | grid slots | – | – |
| `Super+1..4` workspaces | yes | yes | yes (+ `& é " '`) | tags 1–5 (`Super+1..5`) |
| `Super+Shift+1..4` move to ws | yes | yes | yes | yes (`Super+Shift+1..5`) |
| `Super+T` layout | toggle split | – | tile (`T`) / float (`Shift+F`) / monocle (`Shift+M`) | `Super+Shift+Space` cycle |
| `Super+Tab` workspace overview | – | expo | previous tag | previous client |
| `Super+C` cube / `Super+I` invert | – | cube + invert | – | – |
| `Super+LMB/RMB` drag/resize | yes | yes | yes | yes |

### Touchpad gestures

| Compositor | Gestures |
| --- | --- |
| Hyprland | 3-finger swipe horizontal / vertical → workspace (`hl.gesture`) |
| Wayfire | `vswipe` plugin, 3-finger horizontal/vertical swipe between workspaces |
| dwl | no gesture engine; libinput tap-to-click, tap-and-drag and 2-finger scroll |
| SomeWM | libinput tap-to-click, tap-and-drag and 2-finger scroll |

## Screenshots

```text
screenshots/
  hyprland/  lab.png  nature.png  bw-tree.png  launcher.png  shortcuts-tooltip.png
  wayfire/   lab.png  nature.png  bw-tree.png
  somewm/    lab.png
  creativity/    hacker.png  bw.png  simple.png  old-era.png
                 lockscreen-<theme>.png  theme-cycle.gif
```

`hyprland/launcher.png` shows the Noctalia launcher opened with `Super+P`.
`hyprland/shortcuts-tooltip.png` shows the keyboard bar icon hovered with the
full shortcut cheat-sheet open.

## Driver / notes

- VMs default to `-device virtio-vga-gl -display egl-headless` (QEMU virgl):
  Hyprland/Noctalia and Wayfire render smoother. `VMWM_GL=0` switches to plain
  `virtio-vga` + VNC on `127.0.0.1:5901`.
- `scripts/stop-vm.sh` powers off from inside the guest first (flushes qcow2),
  then falls back to QEMU monitor quit / signals.
- River was removed from the lab: Ly exposes only the theme-aware Hyprland
  sessions, Wayfire, SomeWM and dwl.
- dwl is the ultra-light session (`scripts/build-dwl.sh <vm>` builds/installs
  it from the vendored sources; the session skips Noctalia entirely).
- SomeWM is installed system-wide in `/usr/local` from the pinned 2.1.0
  release (`scripts/build-somewm.sh <vm>` rebuilds it; see
  https://somewm.org/docs/getting-started/installation).

## Teardown

```bash
./teardown.sh          # asks for confirmation
./teardown.sh --yes    # no prompt
```

Stops every lab VM + the seed HTTP server, then removes `/Xtra/VMWM_TEST`
itself. Nothing outside that directory was created: lab SSH key in `ssh/`,
cloud-init data in `cloud-init/`, QEMU temp/cache files in `run/tmp`,
logs/images all inside the lab; `~/.ssh`, shell config and system packages on
the host are untouched.

## Manual base rebuild (only if needed)

```bash
./scripts/fetch-image.sh           # download + verify Arch cloud image
./scripts/init.sh                  # lab SSH key + cloud-init files
./scripts/new-vm.sh base_completed # overlay backed by the cloud image
./scripts/run-vm.sh base_completed # boots into Hyprland; SSH on 127.0.0.1:2222
./scripts/lab-ssh.sh base_completed 'sudo pacman -Syu --noconfirm && sudo reboot'
# install: hyprland xdg-desktop-portal-hyprland wayfire wmenu noctalia foot
#          fish starship yazi helix rustup fastfetch htop grim slurp
#          wl-clipboard xorg-xwayland swaybg fonts (see logs/base-pacman-*.log)
#          (dwl/dwlb binaries are installed from prebuilt/x86_64 by provision.sh)
# SomeWM 2.1.0: build/install deps + https://somewm.org/docs/getting-started/installation
#          (or ./scripts/build-somewm.sh base_completed)
# Ladybird AppImage: download ladybird-2026.51.2-Linux-x86_64.AppImage to
#          /usr/local/bin/ladybird + desktop entry (see install.sh)
# bun 1.5.0: bun-linux-x64.zip from GitHub bun-v1.5.0 -> /usr/local/bin/bun
./scripts/provision.sh base_completed
./scripts/lab-ssh.sh base_completed 'sudo reboot'
./scripts/stop-vm.sh base_completed && chmod 444 images/base_completed.qcow2
```

(When booting an old image for the first time, cloud-init takes ~30 s on
boot; that is normal.)


## Install on a real machine (Arch Linux / Fedora)

`./install.sh` turns a real Arch or Fedora desktop into the same Hyprland +
Noctalia setup as the VM lab. It installs packages (with per-package fallback
and upstream GitHub binaries for `starship`, `opencode`, `lazydocker`, `yazi`,
`ladybird` and `bun 1.5.0` when they are not packaged), copies the configs
user-level into `~/.config` (existing files are backed up as
`.bak.<timestamp>`), installs the helper scripts into `~/.local/bin`,
themes/wallpapers into `~/.local/share/vmwm`, and Wayland session entries
into `~/.local/share/wayland-sessions`. Everything is user-level except the
package step, optional `--with-ly` and the SomeWM build (which uses sudo to
install into `/usr/local`).

```bash
git clone https://github.com/Mehdi-YC/VMWM_TEST.git ~/VMWM_TEST
cd ~/VMWM_TEST
./install.sh                       # Arch or Fedora, auto-detected
./install.sh --dry-run             # show what would be done
./install.sh --theme hacker        # initial theme configs (Hyprland login still opens bw)
./install.sh --kb-layout fr --kb-variant azerty
./install.sh --monitor eDP-1       # force the Noctalia lock-screen output
./install.sh --minimal             # skip Thunar stack + container tools
./install.sh --extra-wms           # also Wayfire + Noctalia, SomeWM + minimal dwl
./install.sh --no-packages         # configs/scripts/themes only
./install.sh --with-ly             # also configure the Ly TUI login manager
```

Then log out and pick **Hyprland** in your display manager (it opens in the bw
theme; switch themes live with the palette icon or `Super+Alt+T`), or run
`~/.local/bin/vmwm-session hyprland bw` from a TTY.
The installer writes the Wayland session files; for Ly run
`./install.sh --with-ly` (needs the `ly` package; on Fedora it is not in the
default repos, so install it first or use your existing display manager).

What gets installed:

- **Packages** — Hyprland + `xdg-desktop-portal-hyprland`, Noctalia, foot,
  fish, starship, htop, fastfetch, git, curl, grim, slurp, wl-clipboard;
  Ladybird 2026.51.2 AppImage and bun 1.5.0 (user-level); JetBrains Mono Nerd
  Font, DejaVu + Noto fonts; yazi, helix, rustup; Thunar + gvfs/tumbler/
  thunar-volman + xdg-utils; opencode (+ripgrep), podman, podman-compose,
  lazydocker. On Fedora `opencode`, `lazydocker`, `yazi`, `ladybird` and
  `bun` are fetched from GitHub releases; `podman.socket` is enabled as a
  user service and fish sets `DOCKER_HOST` when it exists. If
  Hyprland/Noctalia are missing on Fedora, the script prints the COPR hint:
  `sudo dnf copr enable lionheartp/Hyprland && sudo dnf install hyprland xdg-desktop-portal-hyprland noctalia-git`.
- **Keyboard** — configs default to **French AZERTY** (`kb_layout = "fr"`,
  `kb_variant = "azerty"`, plus AZERTY symbol workspace binds) in the main
  config, every theme and SomeWM; override with `--kb-layout us` /
  `--kb-variant`. `--with-ly` also sets the console keymap via `localectl`.
- **Configs** — `~/.config/{hypr/hyprland.lua, noctalia/settings.toml,
  noctalia/palettes/*.json, foot/foot.ini, starship.toml, yazi/{yazi,theme}.toml,
  gtk-3.0/{settings.ini,gtk.css}, somewm/rc.lua, wayfire.ini}`, plus a fish
  block that adds `~/.local/bin` to PATH and initialises starship (your
  existing `config.fish` is kept).
- **Scripts** — `~/.local/bin/{vmwm-session, vmwm-autostart,
  vmwm-hypr-theme, vmwm-radius, vmwm-noctalia-state, vmwm-dwl-start}`. They resolve the share
  directory from `VMWM_SHARE`, `~/.local/share/vmwm` or
  `/usr/local/share/vmwm`.
- **Themes** — all 4 creativity themes in
  `~/.local/share/vmwm/creativity/themes` with the lock-screen `output`
  retargeted from `Virtual-1` to your detected monitor, plus wallpapers, and
  pristine copies in `~/.local/share/vmwm/default-configs` for restoring the
  main configs outside themed Hyprland sessions.
- **Sessions** — a single **Hyprland** entry in
  `~/.local/share/wayland-sessions/vmwm-hyprland.desktop` that runs
  `vmwm-session hyprland bw` (opens in the bw theme, themes switch live
  inside); all other Hyprland entries are removed. With `--extra-wms`,
  `Wayfire`, `SomeWM` and `dwl` sessions are also written
  (`vmwm-wayfire.desktop`, `vmwm-somewm.desktop`, `vmwm-dwl.desktop`).
- **Wayfire (`--extra-wms`)** — installs Wayfire + `xorg-xwayland`, copies
  `configs/wayfire.ini` (Noctalia autostart, cube/expo, lab shortcuts) and
  registers the Wayfire session.
- **SomeWM (`--extra-wms`)** — installs the Arch/Fedora build dependencies,
  clones the pinned `v2.1.0` release from GitHub, builds with meson/ninja
  and installs to `/usr/local` (https://somewm.org/docs/getting-started/installation),
  copies `configs/somewm/rc.lua` (tray supports any SNI app; `udiskie` is
  auto-started only if present) and registers the SomeWM session.
- **Minimal dwl (`--extra-wms`)** — builds dwl + dwlb from the vendored
  sources in `vendor/` (offline; falls back to `prebuilt/x86_64` on Arch
  x86_64), installs them into `~/.local/bin`, and registers the `dwl` session.
  It uses `wmenu-run` search, the dwlb bar and `swaybg` for the background,
  with no Noctalia. `configs/dwl/config.h` and `configs/dwlb/config.h` are copied to
  `~/.local/share/vmwm/dwl-configs/` for reference/rebuilds.

Notes:

- The Hyprland config autostart only runs `vmwm-autostart` (which launches
  Noctalia — no demo windows/apps; for Hyprland it pre-seeds the bw theme
  wallpaper). The fish config is not copied verbatim
  (the VM's version auto-starts Hyprland on tty1); the installer appends only
  the PATH/starship/podman block.
- Set the wallpaper with `sudo vmwm-bg <lab|nature|bw-tree>` (default
  `nature`); it writes `/etc/vmwm/background`, which Noctalia applies live
  and SomeWM and dwl/swaybg read at session start (stretched to fill the
  screen). For a custom image on
  Noctalia use
  `noctalia msg wallpaper-set ~/Pictures/your-wallpaper.png`; SomeWM falls
  back to its bundled gradient if the background file is missing.
- The single Hyprland entry always starts in the bw theme. `vmwm-noctalia-state`
  pre-seeds Noctalia's saved wallpaper/palette before it (re)starts, so
  entering Hyprland or switching themes shows the target image from the first
  frame instead of showing another image and then changing.
- Switch themes live with the **wmenu picker**: click the bar palette icon or
  press `Super+Alt+T` — one styled menu lists all discovered themes (with
  descriptions, current `●`) and border-radius options (0 / 4 / 8 / 12 px).
  Scripted: `vmwm-hypr-theme pick|next|prev|<theme>` and
  `vmwm-radius pick|cycle|0|4|8|12`. Right-click the palette icon = next theme.
  New themes are drop-in folders under `creativity/themes/<name>/` (no
  hardcoded list; optional `theme.conf` metadata).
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
  (needs `python-pillow`) if you change anything.
