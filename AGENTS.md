# Agent guidelines (VMWM lab)

- **Do NOT regenerate screenshots unless the user explicitly asks.** `screenshots/`
  (including `screenshots/creativity/`) is the frozen, committed baseline. Never run
  `scripts/capture-all.sh`, `scripts/experiment-shells.sh`,
  `creativity/capture-themes.sh`, or re-capture `launcher.png` /
  `shortcuts-tooltip.png` on your own initiative after finishing a task.
- The `creativity/` folder is separate from the main-branch Hyprland/Noctalia configs in
  `configs/`: keep `configs/hypr` and `configs/noctalia` as the main lab setup, and put
  theme-switcher work in `creativity/`. It runs in its own `images/creativity.qcow2`
  overlay; never modify `base_completed.qcow2` or the existing `wm-*.qcow2` overlays for it.
- `images/base_completed.qcow2` is the completed, **frozen (read-only) base template**.
  Do not boot it directly, do not modify or replace it. Create new overlays from it:
  `scripts/new-vm.sh <name> --backing base_completed`.
- Existing `images/wm-*.qcow2` and `images/shell-waybar.qcow2` are copy-on-write
  overlays backed by `base_completed.qcow2` (which is backed by the pristine
  `Arch-Linux-x86_64-cloudimg.qcow2`).
- `images/`, `logs/`, `run/`, `ssh/`, `cloud-init/` are local-only and gitignored.
  Never commit them or the lab SSH keys.
- Everything lives inside `/Xtra/VMWM_TEST`; `./teardown.sh` must leave no host residue.
