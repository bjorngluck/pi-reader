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
echo "After that, this script copies only the app files whose size changed."
echo "skips the tests directory and the bench scripts"
echo "Credentials are not copied."

list_files() {
    "$PY" -c 'import sys
sys.path.insert(0, sys.argv[1])
import flash
for name in flash.local_flash_files(sys.argv[2]):
    print("%s %s" % (name, flash.device_name(name)))' "$ROOT/tools" "$ROOT"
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
        mpremote connect "$PORT" "$@"
    else
        mpremote "$@"
    fi
}

LIST=$(mp ls :)
CHANGED=$("$PY" -c 'import os, sys
sys.path.insert(0, sys.argv[1])
import flash
root = sys.argv[2]
local = {}
for rel in flash.local_flash_files(root):
    dev = flash.device_name(rel)
    local[dev] = os.path.getsize(os.path.join(root, rel))
remote = flash.parse_mpremote_ls(sys.stdin.read())
for name in flash.files_to_copy(local, remote):
    print(name)' "$ROOT/tools" "$ROOT" <<EOF
$LIST
EOF
)

if [ -z "$CHANGED" ]; then
    echo "board matches"
    exit 0
fi

printf '%s\n' "$CHANGED" | while IFS= read -r name; do
    [ -n "$name" ] || continue
    src=$("$PY" -c 'import sys
sys.path.insert(0, sys.argv[1])
import flash
print(flash.source_path(sys.argv[2], sys.argv[3]))' "$ROOT/tools" "$ROOT" "$name")
case "$name" in
        */*)
            mp mkdir ":$(dirname "$name")" || true
            ;;
    esac
    mp cp "$src" ":$name"
done
mp reset
echo "reset"
