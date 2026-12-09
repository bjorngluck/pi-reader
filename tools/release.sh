#!/bin/sh
# Publish firmware/ at the VERSION in firmware/version.py.
# Usage: PI_READER_RELEASES=DIR PI_READER_KEY=FILE ./tools/release.sh
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"

if [ -z "${PI_READER_RELEASES:-}" ] || [ -z "${PI_READER_KEY:-}" ]; then
    echo "set PI_READER_RELEASES and PI_READER_KEY" >&2
    exit 1
fi

VERSION=$(sed -n 's/^VERSION = "\([^"]*\)"/\1/p' firmware/version.py)
if [ -z "$VERSION" ]; then
    echo "VERSION missing" >&2
    exit 1
fi

if [ -f "$PI_READER_RELEASES/manifest.json" ]; then
    python3 - "$PI_READER_RELEASES/manifest.json" "$VERSION" <<'PY'
import json
import sys
path, version = sys.argv[1], sys.argv[2]
with open(path, encoding="utf-8") as handle:
    have = json.load(handle).get("version")
if str(have) == version:
    sys.stderr.write("version %s is already published\n" % version)
    sys.exit(1)
PY
fi

exec python3 tools/publish.py \
    --src firmware \
    --dest "$PI_READER_RELEASES" \
    --version "$VERSION" \
    --key "$PI_READER_KEY" \
    --core
