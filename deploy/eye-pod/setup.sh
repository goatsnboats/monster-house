#!/usr/bin/env bash
# Turn a fresh Raspberry Pi OS Lite (64-bit) on a Pi 5 into a Monster House eye pod
# (Stage 0 Step 8; ICD-013, EYE-012, EYE-013). Runs ON THE PI, as root, from the copy
# of the repository that install.sh puts in the pod user's home:
#
#   sudo bash ~/monster-house/deploy/eye-pod/setup.sh --side left --broker 192.168.1.20
#   sudo bash ... --dry-run          # print what it would do, change nothing
#
# Safe to run again: every step checks first. What it does:
#   1. apt: Python, a compiler and the OpenGL/EGL headers (moderngl is built here)
#   2. a Python environment in ~/monster-house/.venv with the pinned packages
#   3. the boot line: no console cursor or blanking, quiet boot (the screen shows only the eye)
#   4. a system service, monster-eye, that draws the eye full screen at boot (KMS/DRM,
#      no desktop) and restarts it if it stops
# It never touches Wi-Fi, users or SSH: Raspberry Pi Imager set those up.

set -euo pipefail

side="" broker="" dry=0 user="${SUDO_USER:-}"
while [ $# -gt 0 ]; do
    case "$1" in
        --side)    side="$2"; shift 2 ;;
        --broker)  broker="$2"; shift 2 ;;
        --user)    user="$2"; shift 2 ;;
        --dry-run) dry=1; shift ;;
        -h|--help) sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "unknown option: $1"; exit 2 ;;
    esac
done
[ "$side" = left ] || [ "$side" = right ] || { echo "--side must be left or right"; exit 2; }
[ -n "$broker" ] || { echo "--broker: the MQTT broker's address (the desktop in Stages 1-2)"; exit 2; }
[ -n "$user" ] || { echo "--user: the Pi user the eye runs as (default: whoever ran sudo)"; exit 2; }

repo="$(cd "$(dirname "$0")/../.." && pwd)"
venv="$repo/.venv"
unit=/etc/systemd/system/monster-eye.service
cmdline=/boot/firmware/cmdline.txt

run() {                     # run a command, or only show it with --dry-run
    if [ "$dry" = 1 ]; then echo "would run: $*"; else echo "+ $*"; "$@"; fi
}
write() {                   # write FILE from stdin, or only show it with --dry-run
    local file=$1 text; text=$(cat)
    if [ "$dry" = 1 ]; then echo "would write $file:"; echo "$text" | sed 's/^/    /'
    else echo "+ write $file"; printf '%s\n' "$text" > "$file"; fi
}

if [ "$dry" = 0 ] && [ "$(id -u)" != 0 ]; then echo "run it with sudo"; exit 1; fi
echo "Monster House eye pod: the $side eye, broker $broker, user $user, code in $repo"

# 1. Packages. libgbm/libdrm let SDL draw without a desktop; the -dev ones build moderngl.
run apt-get update
run apt-get install -y --no-install-recommends \
    python3 python3-venv python3-dev build-essential pkg-config \
    libegl-dev libgles-dev libgl-dev libgbm1 libdrm2

# 2. The Python environment, as the pod user (pip builds moderngl and glcontext here).
if [ ! -x "$venv/bin/python" ]; then run sudo -u "$user" python3 -m venv "$venv"; fi
run sudo -u "$user" "$venv/bin/pip" install --upgrade pip
run sudo -u "$user" "$venv/bin/pip" install -r "$repo/deploy/eye-pod/requirements-pod.txt"

# 3. The boot line (one line in cmdline.txt): no blinking console cursor, no screen
#    blanking, quiet boot. Kept as a backup first.
for opt in vt.global_cursor_default=0 consoleblank=0 quiet logo.nologo; do
    if [ -f "$cmdline" ] && ! grep -qw -- "$opt" "$cmdline"; then
        [ -f "$cmdline.before-monster" ] || run cp "$cmdline" "$cmdline.before-monster"
        run sed -i "1s/\$/ $opt/" "$cmdline"
    fi
done

# 4. The service. kmsdrm: full screen on the HDMI output with no desktop. The groups give
#    the user the GPU (render, video) and the input devices SDL opens.
write "$unit" <<EOF
[Unit]
Description=Monster House eye ($side)
After=network-online.target
Wants=network-online.target

[Service]
User=$user
SupplementaryGroups=video render input
WorkingDirectory=$repo
Environment=SDL_VIDEODRIVER=kmsdrm
ExecStart=$venv/bin/python -m eyes --side $side --projector --fullscreen --host $broker
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
EOF
run systemctl daemon-reload
run systemctl enable monster-eye.service
run systemctl restart monster-eye.service

echo
echo "Done. The eye starts at every boot. Check it with:"
echo "  systemctl status monster-eye        journalctl -u monster-eye -f"
echo "The boot line changes (no cursor) take effect at the next reboot: sudo reboot"
