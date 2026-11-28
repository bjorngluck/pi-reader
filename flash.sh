#!/bin/sh
# Copy the reader and the setup code, then reset. No Wi-Fi password and no reader key.
# Usage: ./flash.sh [--dry-run] [--port DEVICE]
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname "$0")" && pwd)
DRY=0
PORT=""
while [ $# -gt 0 ]; do
    case "$1" in
        --dry-run) DRY=1 ;;
        --port)
            shift
            PORT=${1:?--port needs a device}
            ;;
        -h|--help)
            echo "usage: ./flash.sh [--dry-run] [--port DEVICE]"
            exit 0
            ;;
        *)
            echo "usage: ./flash.sh [--dry-run] [--port DEVICE]" >&2
            exit 2
            ;;
    esac
    shift
done

cd "$ROOT"

if [ "$DRY" -eq 1 ]; then
    while read -r src dest; do
        echo "$src -> $dest"
    done <<'EOF'
firmware/boot.py boot.py
firmware/setup_ap.py setup_ap.py
firmware/tlsclient.py tlsclient.py
firmware/certs/isrgrootx1.pem isrgrootx1.pem
firmware/certs/isrgrootx2.pem isrgrootx2.pem
firmware/epd.py epd.py
firmware/sdcard.py sdcard.py
firmware/main.py main.py
EOF
    exit 0
fi

if ! command -v mpremote >/dev/null 2>&1; then
    echo "mpremote is not installed" >&2
    exit 1
fi

mp() {
    if [ -n "$PORT" ]; then
        mpremote connect "$PORT" "$@" </dev/null
    else
        mpremote "$@" </dev/null
    fi
}

while read -r src dest; do
    mp cp "$ROOT/$src" ":$dest"
    echo "copied $src -> :$dest"
done <<'EOF'
firmware/boot.py boot.py
firmware/setup_ap.py setup_ap.py
firmware/tlsclient.py tlsclient.py
firmware/certs/isrgrootx1.pem isrgrootx1.pem
firmware/certs/isrgrootx2.pem isrgrootx2.pem
firmware/epd.py epd.py
firmware/sdcard.py sdcard.py
firmware/main.py main.py
EOF
mp reset
echo "reset"
