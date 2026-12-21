#!/usr/bin/env bash
# Create a qcow2 overlay disk backed by the pristine cloud image (or another
# lab image) so the base is never modified.
# Usage: new-vm.sh <new-name> [--backing <existing-image-name>] [--size 20G]
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

NAME="${1:-}"
[[ -n "$NAME" ]] || die "usage: new-vm.sh <new-name> [--backing <existing-image-name>] [--size 20G]"
shift
BACKING="Arch-Linux-x86_64-cloudimg"
SIZE="20G"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --backing) BACKING="${2:?}"; shift 2 ;;
    --size) SIZE="${2:?}"; shift 2 ;;
    *) die "unknown option: $1" ;;
  esac
done
BASE="$LAB_DIR/images/${BACKING}.qcow2"
[[ -f "$BASE" ]] || die "backing image not found: $BASE"
DEST="$(vm_disk "$NAME")"
[[ -e "$DEST" ]] && die "image already exists: $DEST"
# Store the backing file relative to the overlay (both live in images/).
qemu-img create -f qcow2 -F qcow2 -b "$(basename "$BASE")" "$DEST" "$SIZE" >/dev/null
info "created overlay $DEST (backing: $BACKING, virtual size: $SIZE)"
