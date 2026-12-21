# VMWM lab - fish config
# On tty1 (interactive login shell, no display manager / Wayland session yet)
# start the selected compositor. Requiring interactive matters: Ly runs
# 'fish --login -c' during setup, and that must NOT launch a compositor.
if status is-login; and status is-interactive
    if test "$(tty 2>/dev/null)" = /dev/tty1; and not set -q WAYLAND_DISPLAY; and not set -q VMWM_AUTOSTARTED
        exec /usr/local/bin/vmwm-session
    end
end

set -g fish_greeting

# lazydocker / docker-compose clients talk to podman's Docker-compatible socket
set -l _vmwm_uid (id -u)
if test -S /run/user/$_vmwm_uid/podman/podman.sock
    set -gx DOCKER_HOST "unix:///run/user/$_vmwm_uid/podman/podman.sock"
end

if status is-interactive
    starship init fish | source
end
