#!/usr/bin/env bash
# Put the eye on a Pi, from the desktop (Stage 0 Step 8). Run on lighthouse as dev:
#
#   deploy/eye-pod/install.sh --side left --pi monster@eye-pi-left.local --broker 192.168.1.20
#   deploy/eye-pod/install.sh ... --dry-run     # copy nothing; show the setup's plan
#
# It copies the code the eye needs to ~/monster-house on the Pi (rsync over SSH), then runs
# setup.sh there with sudo, which asks for the Pi user's password. Run it again after a
# code change: it copies only what changed and restarts the eye.
# Before: flash the SD card with Raspberry Pi Imager (deploy/eye-pod/README.md).

set -euo pipefail
cd "$(dirname "$0")/../.."

side="" pi="" broker="" dry=()
while [ $# -gt 0 ]; do
    case "$1" in
        --side)   side="$2"; shift 2 ;;
        --pi)     pi="$2"; shift 2 ;;
        --broker) broker="$2"; shift 2 ;;
        --dry-run) dry=(--dry-run); shift ;;
        -h|--help) sed -n '2,11p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "unknown option: $1"; exit 2 ;;
    esac
done
[ -n "$side" ] && [ -n "$pi" ] && [ -n "$broker" ] || { echo "needs --side, --pi and --broker (see --help)"; exit 2; }

# Only what the eye runs on: no docs, tests, trials, logs or the desktop's environment.
parts=(eyes shared config themes deploy/eye-pod)
if [ ${#dry[@]} = 0 ]; then
    rsync -a --delete --relative --exclude __pycache__ "${parts[@]}" "$pi:monster-house/"
else
    echo "would copy ${parts[*]} to $pi:monster-house/"
fi
ssh -t "$pi" "sudo bash monster-house/deploy/eye-pod/setup.sh --side $side --broker $broker ${dry[*]}"
