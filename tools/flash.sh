#!/bin/sh
# Bench flash. The closed case has no USB, so this is only for an open board.
# First-time setup is printed every run. Then changed app files are copied.
# No wifi config, reader key, or other credentials are copied.
# bench/pico/sdcard.py is copied to :sdcard.py. CA PEMs are copied to :ca/.

set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
DRY=0
PORT=""

while [ $# -gt 0 ]; do
    case "$1" in
        --dry-run) DRY=1 ;;
        --port)
            PORT=$2
            shift
            ;;
        *)
            echo "usage: flash.sh [--dry-run] [--port DEVICE]" >&2
            exit 2
            ;;
    esac
    shift
done

echo "First-time setup:"
echo "1. Hold BOOTSEL and plug in USB."
echo "2. Copy the Pico 2 W MicroPython UF2 onto the drive that appears."
echo "3. Unplug it and plug it back in. It should show up as a MicroPython board."
echo "After that, this script copies only the app files whose size changed."
echo "Credentials are not copied."

cd "$ROOT"

LOCAL=""
for rel in $(python3 -c 'import sys; sys.path.insert(0, "tools"); import flash
[print(name) for name in flash.local_flash_files(".")]'); do
    size=$(wc -c < "$rel" | tr -d ' ')
    dev=$(python3 -c 'import sys; sys.path.insert(0, "tools"); import flash; print(flash.device_name(sys.argv[1]))' "$rel")
    LOCAL="$LOCAL --local ${dev}=${size}"
done

MP_PORT=""
if [ -n "$PORT" ]; then
    MP_PORT="connect $PORT"
fi

if [ "$DRY" -eq 1 ]; then
    echo "dry-run: mpremote $MP_PORT ls :"
    echo "dry-run: python3 tools/flash.py diff $LOCAL --remote <board sizes>"
    echo "dry-run: mpremote $MP_PORT cp <changed files> :"
    echo "dry-run: mpremote $MP_PORT reset"
    exit 0
fi

if ! command -v mpremote >/dev/null 2>&1; then
    echo "mpremote is not installed" >&2
    exit 1
fi

LIST=$(mpremote $MP_PORT ls :)
REMOTE=$(printf '%s\n' "$LIST" | python3 -c '
import sys
sys.path.insert(0, "tools")
import flash
for name, size in flash.parse_mpremote_ls(sys.stdin.read()).items():
    sys.stdout.write("--remote %s=%s\n" % (name, size))
')

CHANGED=$(python3 tools/flash.py diff $LOCAL $REMOTE)
if [ -z "$CHANGED" ]; then
    echo "board matches"
    exit 0
fi

for name in $CHANGED; do
    src=$(python3 -c 'import sys; sys.path.insert(0, "tools"); import flash; print(flash.source_path(".", sys.argv[1]))' "$name")
    case "$name" in
        */*)
            # shellcheck disable=SC2086
            mpremote $MP_PORT mkdir ":$(dirname "$name")" || true
            ;;
    esac
    # shellcheck disable=SC2086
    mpremote $MP_PORT cp "$src" ":$name"
done
mpremote $MP_PORT reset
echo "reset"
