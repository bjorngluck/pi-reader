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
firmware/guard.py guard.py
firmware/setup_ap.py setup_ap.py
firmware/tlsclient.py tlsclient.py
firmware/update.py update.py
firmware/certs/isrgrootx1.pem isrgrootx1.pem
firmware/certs/isrgrootx2.pem isrgrootx2.pem
firmware/epd.py epd.py
firmware/sdcard.py sdcard.py
firmware/link.py link.py
firmware/home.py home.py
firmware/log.py log.py
firmware/main.py main.py
EOF
    exit 0
fi

if ! command -v mpremote >/dev/null 2>&1; then
    echo "mpremote is not installed" >&2
    exit 1
fi

# One session, and no soft reset first. boot.py may be inside a socket
# wait, and a fresh soft reset starts that wait before the copy.
BREAK_PORT="$PORT"
if [ -z "$BREAK_PORT" ] && [ -e /dev/ttyACM0 ]; then
    BREAK_PORT=/dev/ttyACM0
fi
if [ "${FLASH_NO_BREAK:-0}" != 1 ] && [ -n "$BREAK_PORT" ] && [ -e "$BREAK_PORT" ]; then
    FLASH_PORT="$BREAK_PORT" python3 - <<'PY'
import os, time
import serial
port = os.environ["FLASH_PORT"]
ser = serial.Serial(port, 115200, timeout=0.2)
ser.write(b"\x03\x03")
time.sleep(0.4)
ser.close()
PY
fi

if [ -n "$PORT" ]; then
    set -- mpremote connect "$PORT" resume
else
    set -- mpremote resume
fi
while read -r src dest; do
    set -- "$@" cp "$ROOT/$src" ":$dest"
    set -- "$@" +
    echo "copied $src -> :$dest"
done <<'EOF'
firmware/boot.py boot.py
firmware/guard.py guard.py
firmware/setup_ap.py setup_ap.py
firmware/tlsclient.py tlsclient.py
firmware/update.py update.py
firmware/certs/isrgrootx1.pem isrgrootx1.pem
firmware/certs/isrgrootx2.pem isrgrootx2.pem
firmware/epd.py epd.py
firmware/sdcard.py sdcard.py
firmware/link.py link.py
firmware/home.py home.py
firmware/log.py log.py
firmware/main.py main.py
EOF
set -- "$@" reset
"$@" </dev/null
echo "reset"
