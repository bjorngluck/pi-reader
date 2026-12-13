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
- `bench/` Pi Zero 2 W refresh and current test scripts
- `bench/pico/` Pico 2 W panel, SD, sleep, and gauge scripts (`bench/pico/README.md`)
- `app/` Pico 2 W reader (milestone 1: one book, next and previous, sleep)
- `tools/fake_sd/` desktop SD image and simulator for `app/`
- `firmware/pico/` points at `app/` (bench scripts stay in `bench/pico/`)
- `hardware/`, `case/`, `docs/` (current case: print STLs in [`case/stl/print/`](case/stl/print/), assembly STLs in [`case/stl/`](case/stl/), renders in [`case/png/`](case/png/). Writeup: [`docs/hardware-design.md`](docs/hardware-design.md), [`docs/decisions.md`](docs/decisions.md), [`docs/print-guide.md`](docs/print-guide.md), [`docs/bom.md`](docs/bom.md))

## What the reader does now

`./flash.sh` copies the three firmware files. The reader lists titles in `/books/`, picks a body size with menu, turns pages, and returns with back. A power cycle opens the last book. A size change stays on the same sentence. Partial turns follow `full_every` in `/sd/config.json`. Each profile in `/profiles/` remembers a book's place. `/sd/state.json` names the active profile. Closing the cover sleeps the Pico until a button or an open cover. Each screen shows the charge. An open page also shows the title. With no Wi-Fi file, boot opens a `pi-reader` setup network. The rules are in [docs/CONVENTIONS.md](docs/CONVENTIONS.md).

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
8. Field update over Wi-Fi. Phone setup is in this checkout. The signed download is next.
9. Book sync.

## Flash the Pico

`./flash.sh` copies the reader, the setup code, and the two public ISRG roots, then resets. It does not copy a Wi-Fi password or a reader key. A reader without those files opens a `pi-reader` network and shows the join details on the panel.

```
./flash.sh
./flash.sh --port /dev/ttyACM0
./flash.sh --dry-run
```

`--dry-run` lists each file and the name it would get on the device. `--port` is optional. Hold BOOTSEL, copy the MicroPython UF2, then run the script once the board is on the serial device.
