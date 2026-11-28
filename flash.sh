#!/bin/sh
# Copy the three device files, remove boot.py, then reset.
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
    echo "firmware/epd.py -> epd.py"
    echo "firmware/sdcard.py -> sdcard.py"
    echo "firmware/main.py -> main.py"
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

mp rm :boot.py || true
mp cp "$ROOT/firmware/epd.py" :epd.py
echo "copied firmware/epd.py -> :epd.py"
mp cp "$ROOT/firmware/sdcard.py" :sdcard.py
echo "copied firmware/sdcard.py -> :sdcard.py"
mp cp "$ROOT/firmware/main.py" :main.py
echo "copied firmware/main.py -> :main.py"
mp reset
echo "reset"
