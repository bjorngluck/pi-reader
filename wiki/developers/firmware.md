# Firmware contract

Read [docs/CONVENTIONS.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/CONVENTIONS.md) before any firmware change.

Do not change without the maintainer's explicit go:

- `epd.py` panel sequences
- Safe boot layer hashes (`boot.py`, `update.py`, `guard.py`)
- Setup page form and save logic
- OTA path
- `EDGE_MS` 80, cover hold, 180 degree orientation
- Permanent page buffers
- MicroPython-safe imports

`./flash.sh` copies 13 files. `wifi.json` and `reader.json` are not copied.

Anything CONVENTIONS records as reverted must never be reintroduced.
