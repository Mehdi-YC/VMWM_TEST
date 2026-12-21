#!/usr/bin/env bash
# Download the official Arch Linux cloud image into images/ and verify SHA256.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

URL_BASE="${VMWM_IMAGE_BASE:-https://geo.mirror.pkgbuild.com/images/latest}"
NAME="Arch-Linux-x86_64-cloudimg.qcow2"
DEST="$LAB_DIR/images/$NAME"

mkdir -p "$LAB_DIR/images" "$LOG_DIR"
if [[ -f "$DEST" ]]; then
  info "image already present: $DEST"
else
  info "downloading $URL_BASE/$NAME"
  curl -fL --retry 3 -o "$DEST.part" "$URL_BASE/$NAME"
  mv "$DEST.part" "$DEST"
fi

info "fetching checksum"
curl -fsSL "$URL_BASE/$NAME.SHA256" -o "$DEST.SHA256"
info "verifying SHA256"
( cd "$LAB_DIR/images" && sha256sum -c "$NAME.SHA256" )
touch "$RUN_DIR/download.done"
info "image ready: $DEST"
