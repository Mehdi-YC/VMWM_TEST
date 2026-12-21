# Vendored dwl / dwlb sources

Unmodified upstream source code, kept in the repository so the minimal dwl
session can be built offline with `scripts/build-dwl.sh <vm>` or
`install.sh --extra-wms`.

- `dwl/` — Codeberg `https://codeberg.org/dwl/dwl.git` at
  `666a0c4e029ca69d92b9239a9c6a722c517ac196` (`0.10-dev`, targets
  `wlroots-0.20`). Licences: `dwl/LICENSE*`.
- `dwlb/` — GitHub `https://github.com/kolunmi/dwlb.git` at
  `48dbe00bdb98a1ae6a0e60558ce14503616aa759`. Licence: `dwlb/LICENSE`.

Only the generated protocol headers/objects and compiled binaries are
omitted (the Makefiles regenerate them with `wayland-scanner`). The active
lab configuration is copied from `configs/dwl/config.h` and
`configs/dwlb/config.h` at build time; the copies inside `vendor/` are the
same tested configs for reference/standalone builds.
