# Agent guidelines (VMWM lab)

- **Do NOT regenerate screenshots unless the user explicitly asks.** `screenshots/` is the
  frozen, committed baseline. Never run `scripts/capture-all.sh`,
  `scripts/experiment-shells.sh`, or re-capture `launcher.png` /
  `shortcuts-tooltip.png` on your own initiative after finishing a task.
- `images/base_completed.qcow2` is the completed, **frozen (read-only) base template**.
  Do not boot it directly, do not modify or replace it. Create new overlays from it:
  `scripts/new-vm.sh <name> --backing base_completed`.
- Existing `images/wm-*.qcow2` and `images/shell-waybar.qcow2` are copy-on-write
  overlays backed by `base_completed.qcow2` (which is backed by the pristine
  `Arch-Linux-x86_64-cloudimg.qcow2`).
- `images/`, `logs/`, `run/`, `ssh/`, `cloud-init/` are local-only and gitignored.
  Never commit them or the lab SSH keys.
- Everything lives inside `/Xtra/VMWM_TEST`; `./teardown.sh` must leave no host residue.
