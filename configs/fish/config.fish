# VMWM lab - fish config
# On tty1 (login shell, no Wayland session yet) start the selected compositor.
if status is-login
    if test "$(tty 2>/dev/null)" = /dev/tty1; and not set -q WAYLAND_DISPLAY; and not set -q VMWM_AUTOSTARTED
        exec /usr/local/bin/vmwm-session
    end
end

set -g fish_greeting

if status is-interactive
    starship init fish | source
end
