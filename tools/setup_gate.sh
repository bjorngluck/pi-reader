#!/bin/sh
# Build MicroPython v1.29.0 mpy-cross and the unix port (variant standard).
# The tree lives in ~/.cache/pi-reader-gate, outside this repo. Safe to re-run.
set -eu

TAG=v1.29.0
ROOT="${HOME}/.cache/pi-reader-gate"
SRC="${ROOT}/micropython"
MPY_CROSS="${SRC}/mpy-cross/build/mpy-cross"
MICROPY="${SRC}/ports/unix/build-standard/micropython"

if ! command -v gcc >/dev/null 2>&1 || ! command -v make >/dev/null 2>&1 || ! command -v git >/dev/null 2>&1; then
    echo "setup_gate.sh needs gcc, make, and git" >&2
    exit 1
fi

mkdir -p "$ROOT"
if [ ! -d "${SRC}/.git" ]; then
    git clone --branch "$TAG" --depth 1 https://github.com/micropython/micropython.git "$SRC"
fi

describe=$(git -C "$SRC" describe --tags --exact-match HEAD 2>/dev/null || true)
if [ "$describe" != "$TAG" ]; then
    git -C "$SRC" fetch --depth 1 origin "refs/tags/${TAG}:refs/tags/${TAG}"
    git -C "$SRC" checkout "$TAG"
fi

if [ -x "$MPY_CROSS" ] && [ -x "$MICROPY" ] && "$MICROPY" -c "import sys; print(sys.version)" | grep -q "1.29.0"; then
    echo "$MPY_CROSS"
    echo "$MICROPY"
    exit 0
fi

make -C "${SRC}/mpy-cross"
make -C "${SRC}/ports/unix" submodules
make -C "${SRC}/ports/unix" VARIANT=standard

if [ ! -x "$MPY_CROSS" ] || [ ! -x "$MICROPY" ]; then
    echo "setup_gate.sh finished but a binary is missing" >&2
    exit 1
fi

echo "$MPY_CROSS"
echo "$MICROPY"
