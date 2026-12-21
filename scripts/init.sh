#!/usr/bin/env bash
# One-time local initialization: lab SSH key and cloud-init NoCloud files.
# Does not touch ~/.ssh or any file outside the lab directory.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

mkdir -p "$LAB_DIR/ssh" "$SEED_DIR" "$RUN_DIR" "$LOG_DIR"
chmod 700 "$LAB_DIR/ssh"

if [[ ! -f "$SSH_KEY" ]]; then
  info "generating lab-only SSH key: $SSH_KEY"
  ssh-keygen -q -t ed25519 -N "" -C "vmwm-lab" -f "$SSH_KEY"
fi

PUBKEY="$(cat "$SSH_KEY.pub")"
cat > "$SEED_DIR/meta-data" <<EOF
instance-id: vmwm-lab-001
local-hostname: vmwm-lab
EOF

cat > "$SEED_DIR/user-data" <<EOF
#cloud-config
hostname: vmwm-lab
preserve_hostname: false
users:
  - name: $LAB_USER
    gecos: VM Lab
    groups: [wheel]
    sudo: "ALL=(ALL) NOPASSWD: ALL"
    shell: /bin/bash
    lock_passwd: true
    ssh_authorized_keys:
      - $PUBKEY
ssh_pwauth: false
disable_root: true
package_update: false
package_upgrade: false
runcmd:
  - [ sh, -c, "for g in video render input seat audio; do getent group \$g >/dev/null && usermod -aG \$g $LAB_USER; done; true" ]
  - [ systemctl, enable, --now, sshd ]
EOF

chmod 600 "$SSH_KEY" "$SEED_DIR/user-data"
info "cloud-init seed files written in $SEED_DIR"
