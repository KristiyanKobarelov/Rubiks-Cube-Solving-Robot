#!/bin/sh
# Explicitly run on a target Pi; synchronization never runs this script.
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)

if [ "$(id -u)" -eq 0 ]; then
    echo "Run as your desktop user, without sudo; only APT uses sudo." >&2
    exit 1
fi
if [ ! -r /etc/os-release ]; then
    echo "This setup requires Raspberry Pi OS based on Debian 13 (Trixie)." >&2
    exit 1
fi
. /etc/os-release
if [ "${VERSION_CODENAME:-}" != trixie ] || [ "$(uname -m)" != aarch64 ]; then
    echo "This setup targets 64-bit Raspberry Pi OS Trixie; see README.md." >&2
    exit 1
fi

if [ -e "$project_dir/.venv" ]; then
    if [ ! -f "$project_dir/.venv/pyvenv.cfg" ] || \
       ! grep -Eq '^include-system-site-packages = true$' "$project_dir/.venv/pyvenv.cfg"; then
        echo "Existing .venv must use --system-site-packages; see README.md." >&2
        exit 1
    fi
fi

sudo apt-get update
sudo apt-get install -y \
    git python3 python3-venv python3-pip python3-dev build-essential libffi-dev \
    python3-pyqt5 qtwayland5 python3-picamera2 python3-libcamera \
    python3-opencv python3-numpy rpicam-apps desktop-file-utils xdg-user-dirs

if [ ! -e "$project_dir/.venv" ]; then
    /usr/bin/python3 -m venv --system-site-packages "$project_dir/.venv"
fi

"$project_dir/.venv/bin/python" -m pip install -r "$project_dir/requirements.txt"
"$project_dir/.venv/bin/python" "$project_dir/scripts/check-environment.py"
echo "Dependencies ready. Follow README.md for boot configuration and the desktop shortcut."
