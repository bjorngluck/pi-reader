# pi-reader

DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them.

Coding agents: read [docs/CONVENTIONS.md](docs/CONVENTIONS.md) before any change. The stage order is in [docs/architecture.md](docs/architecture.md).

## Hardware

- Waveshare 7.5in e-Paper HAT (V2), 800x480, black and white, SPI
- Raspberry Pi Pico 2 W. The official bench is this board
- SD card on its own SPI bus for book files
- 1S LiPo through the LiPo Amigo Pro, MAX17048 fuel gauge

## Layout

- `renderer/` PC renderer and book file tools (EPUB or text to EPBK pages)
- `bench/pico/` official Pico 2 W panel, SD, button, reed, and gauge scripts
- `firmware/` the device image: `epd.py`, `sdcard.py`, and `main.py`
- `gateway/` HTTPS update service. Books are a later stage
- `case/`, `hardware/`, `docs/`

## What the reader does now

`./flash.sh` copies the three firmware files. The reader lists titles in `/books/`, picks a body size with menu, turns pages, and returns with back. A power cycle opens the last book. A size change stays on the same sentence. Partial turns follow `full_every` in `/sd/config.json`. Each profile in `/profiles/` remembers a book's place. `/sd/state.json` names the active profile. Closing the cover sleeps the Pico until a button or an open cover. Each screen shows the charge. An open page also shows the title. There is no Wi-Fi. The rules are in [docs/CONVENTIONS.md](docs/CONVENTIONS.md).

## Stages

Each stage is proven on the reader before the next one starts.

0. Bench. Done. Panel, SD, buttons, reed, and gauge.
1. Offline reader. Done. List, open, turn, back.
2. Docs match that reader. This checkout.
3. Remember the page. Done.
4. Cover reed and timed sleep. Done.
5. Battery on the page. Done.
6. Library and body size. Done.
7. Profiles. Done.
8. Field update over Wi-Fi.
9. Book sync.

## Flash the Pico

`./flash.sh` copies three files, removes `boot.py` if it is present, and resets. It does not copy bench scripts. This image has no credentials to copy.

```
./flash.sh
./flash.sh --port /dev/ttyACM0
./flash.sh --dry-run
```

`--dry-run` lists each file and the name it would get on the device. `--port` is optional. Hold BOOTSEL, copy the MicroPython UF2, then run the script once the board is on the serial device.
