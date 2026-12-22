# Prebuilt dwl / dwlb (Linux x86_64)

Tested, stripped binaries built from the vendored sources in `../vendor` with
the lab configs in `../configs/{dwl,dwlb}/config.h` inside the Arch lab VM
(`wlroots0.20`, glibc, gcc). The dwl session was verified live: dwlb bar with
tags/title/clock and wmenu-run search.

| File | Size | SHA-256 |
| --- | --- | --- |
| `x86_64/dwl` | 96,064 B | `659790a27407147503a020cd3fbfdd9447f4f83e786226b54a7b634c06d5115d` |
| `x86_64/dwlb` | 81,256 B | `9a97ebeb07d9dbf1048ebe0640313801d927bb457e6882888477a4063fe6c4c4` |

Provenance:
- `dwl` from Codeberg `https://codeberg.org/dwl/dwl.git` commit
  `666a0c4e029ca69d92b9239a9c6a722c517ac196` (`0.10-dev`, wlroots 0.20)
- `dwlb` from GitHub `https://github.com/kolunmi/dwlb.git` commit
  `48dbe00bdb98a1ae6a0e60558ce14503616aa759`

`scripts/provision.sh <vm>` installs these binaries to `/usr/local/bin` when
present, so a freshly provisioned VM gets the tested minimal dwl session right
away. To rebuild from the vendored sources after changing the configs run
`scripts/build-dwl.sh <vm>` (offline, no clone needed); `install.sh
--extra-wms` builds them into `~/.local/bin` on the target machine and falls
back to `prebuilt/x86_64` on Arch x86_64 if the build fails.
