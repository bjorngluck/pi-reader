# pi-reader

DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them.

Coding agents: read [docs/CONVENTIONS.md](docs/CONVENTIONS.md) before any change.

## Hardware

- Waveshare 7.5in e-Paper HAT (V2), 800x480, black and white, SPI
- Raspberry Pi Pico 2 W. The official bench is this board
- SD card on its own SPI bus for book files
- 1S LiPo, TP4056 charger, MAX17048 fuel gauge

## Layout

- `renderer/` PC renderer and book file tools (EPUB or text to EPBK pages)
- `bench/` legacy refresh script (`bench_refresh.py`) and the Pico bench
- `bench/pico/` official Pico 2 W panel, SD, sleep, and gauge scripts (`bench/pico/README.md`)
- `app/` Pico 2 W reader (milestone 1: one book, next and previous, sleep)
- `tools/fake_sd/` desktop SD image and simulator for `app/`
- `firmware/pico/` points at `app/` (bench scripts stay in `bench/pico/`)
- `hardware/`, `case/`, `docs/` (v0.3 case and hardware writeup: [`docs/hardware-design.md`](docs/hardware-design.md), [`docs/decisions.md`](docs/decisions.md), [`docs/print-guide.md`](docs/print-guide.md), [`docs/bom.md`](docs/bom.md))

## Build order

Each step is proven before the next.

1. Pico 2 W bench: `mpremote run bench/pico/01_panel.py` through `04_gauge.py` on the reader
2. Pico 2 W with the panel on spi1, one hardcoded page
3. SD on spi0, stream a page from a book file, time decode plus SPI
4. Buttons, timed lightsleep and wake
5. TP4056 and MAX17048 battery gauge
6. Wifi sync last

`bench/bench_refresh.py` is the legacy panel script. The first boot reads the book offline when `reader.json` is missing or incomplete. Hold menu and back to open setup. The gateway listen port stays 8443. Set `GATEWAY_PORT` in `gateway/deploy/.env`.

## Flash the Pico

`./flash.sh` copies `app/` and the SD library (`bench/pico/sdcard.py` as `sdcard.py`) onto the board with `mpremote`. It skips the tests directory and the bench scripts. It does not copy `reader.json`, `wifi.json`, or key files.

```
./flash.sh
./flash.sh --port /dev/ttyACM0
./flash.sh --dry-run
```

`--dry-run` lists each file and the name it would get on the device. `--port` is optional. Hold BOOTSEL, copy the MicroPython UF2, then run the script once the board is on the serial device.
