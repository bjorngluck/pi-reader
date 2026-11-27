#!/bin/sh
# The flash command lives at the repo root. This path still works.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname "$0")/.." && pwd)
exec "$ROOT/flash.sh" "$@"
