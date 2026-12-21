# VMWM creativity — Hyprland theme switcher

A **bash-only** colour-theme switcher for the lab's Hyprland session, with five
themes built **without adding any package** (host or guest). Everything new
lives in this `creativity/` folder; the main-branch Hyprland and Noctalia
configs in `configs/` stay untouched. `images/base_completed.qcow2` is not
modified — screenshots are taken in a separate `images/creativity.qcow2`
overlay.

## Themes

| Theme | Mode | Inspiration / look | Wallpaper | Accent |
| --- | --- | --- | --- | --- |
| `hacker` | dark | green-on-black terminal, square, digital rain | generated ASCII rain + `root@vmwm` prompt | `#00ff66` |
| `bw` | dark | stark black & white, square, op-art | monochrome concentric squares + halftone | `#ffffff` |
| `simple` | light | calm, minimal, soft slate blue, subtle blur | light gradient, thin arcs, "less, but better." | `#4f7ca8` |
| `old-era` | dark | pixel-art dusk castle, amber + magenta (Image 1 vibe) | 320×200 pixel art upscaled ×4 (castle, moon, river, pines) | `#ffb347` |
| `playful` | light | pastel day/night split, rounded corners, soft shadows (Image 2 vibe) | pastel hills, sun, clouds, starry night, crescent moon | `#e0689a` / `#5fb3c4` |

Each theme changes:

- **Hyprland** (`hyprland.lua`): gaps, border thickness/style, rounding,
  blur, shadows, opacity, animation curve/speed (`hl.config`, `hl.animation`).
- **Noctalia**: custom JSON palette (`source = "custom"`, `custom_palette`),
  light/dark mode, bar thickness / radius / margins / border / shadow /
  opacity, wallpaper, and a new palette button (`themeswitch`).
- **foot**: font/padding/chroma — dark or light background, 16 ANSI colours.
- **fish + starship**: per-theme prompt colours and symbols.
- **yazi**: square/flat theme (no icons/rounded pills) in the theme palette.
- **Wallpaper** in `themes/<name>/wallpaper.png`.

The three demo windows (fastfetch in fish, yazi, htop) are restarted by the
switcher so they immediately show the new terminal/theme colours.

## Files

```text
creativity/
├── README.md
├── build-assets.py        host-side generator (Pillow) → themes/<name>/*
├── theme-switcher.sh      guest-side bash script (installed as /usr/local/bin/vmwm-hypr-theme)
├── install-creativity.sh  host-side installer into a running lab VM
├── capture-themes.sh      host-side: overlay + 5 screenshots (explicit request only)
└── themes/<name>/
    ├── hyprland.lua       Hyprland config for the theme (same shortcuts + Super+Alt+T next theme)
    ├── noctalia-settings.toml
    ├── palette.json       Noctalia palette v2 (dark + light)
    ├── foot.ini
    ├── starship.toml
    ├── yazi-theme.toml
    ├── wallpaper.png
    └── mode               "dark" or "light"
```

Regenerate all theme assets/wallpapers (host, no new package — Pillow is
already used by the lab):

```bash
python3 creativity/build-assets.py
```

## Use in a VM

```bash
cd /Xtra/VMWM_TEST
# e.g. on a new overlay from the frozen template (keeps main wm-hyprland intact)
./scripts/new-vm.sh wm-creativity --backing base_completed
./scripts/run-vm.sh wm-creativity
./scripts/lab-ssh.sh wm-creativity 'echo SSH_OK'      # wait until SSH answers
./creativity/install-creativity.sh wm-creativity

# switch themes (works from SSH or any terminal inside the VM)
./scripts/lab-ssh.sh wm-creativity 'vmwm-hypr-theme playful'
./scripts/lab-ssh.sh wm-creativity 'vmwm-hypr-theme next'
./scripts/lab-ssh.sh wm-creativity 'vmwm-hypr-theme current'
./scripts/lab-ssh.sh wm-creativity 'vmwm-hypr-theme list'
```

Inside the guest:

- `vmwm-hypr-theme [next|prev|current|list|<theme>]`
- **Noctalia bar**: palette icon (`themeswitch`) — left click = next theme,
  right click = previous theme; hovering shows the shortcut sheet.
- **Shortcut**: `Super+Alt+T` = next theme.

The switcher writes the chosen theme to `~/.config/vmwm-creativity/theme`,
reloads Hyprland, restarts Noctalia (new palette/mode/bar), sets the theme
wallpaper via `noctalia msg wallpaper-set`, and relaunches the demo windows.

## Screenshots

`screenshots/creativity/` — one screenshot per theme, captured only on
explicit request:

- `hacker.png`
- `bw.png`
- `simple.png`
- `old-era.png`
- `playful.png`

Existing screenshots outside `screenshots/creativity/` are a frozen baseline
and were not touched. `capture-themes.sh` only writes to
`screenshots/creativity/`.
