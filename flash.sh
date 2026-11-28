#!/bin/sh
# Copy app modules and the SD library onto a Pico. Skips tests and bench scripts.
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
PY=python3

echo "First-time setup:"
echo "1. Hold BOOTSEL and plug in USB."
echo "2. Copy the Pico 2 W MicroPython UF2 onto the drive that appears."
echo "3. connect ${PORT:-/dev/ttyACM0}"
echo "After that, this script copies every app file."
echo "mpremote skips a file when the hash matches."
echo "skips the tests directory and the bench scripts"
echo "Credentials are not copied."

list_files() {
    "$PY" "$ROOT/tools/flash.py" list "$ROOT"
}

if [ "$DRY" -eq 1 ]; then
    echo "dry-run:"
    list_files | while IFS= read -r row; do
        [ -n "$row" ] || continue
        echo "$row" | awk '{ print $1 " -> " $2 }'
    done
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

list_path=$(mktemp)
list_files > "$list_path"
trap 'rm -f "$list_path"' EXIT
mp mkdir :ca || true
count=0
while IFS= read -r row; do
    [ -n "$row" ] || continue
    rel=${row%% *}
    dev=${row#* }
    mp cp "$ROOT/$rel" ":$dev"
    echo "copied $rel -> :$dev"
    count=$((count + 1))
done < "$list_path"
echo "copied $count"
mp reset
echo "reset"
