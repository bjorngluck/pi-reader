# pi-reader

DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them.

## Hardware

- Waveshare 7.5in e-Paper HAT (V2), 800x480, black and white, SPI
- Raspberry Pi Zero 2 W for the bench tests, Pico 2 W as the target brain
- SD card on its own SPI bus for book files
- 1S LiPo, TP4056 charger, MAX17048 fuel gauge

## Layout

- `renderer/` PC renderer and book file tools (EPUB or text to EPBK pages)
- `bench/` Pi Zero 2 W refresh and current test scripts
- `bench/pico/` Pico 2 W panel, SD, sleep, and gauge scripts (`bench/pico/README.md`)
- `app/` Pico 2 W reader (milestone 1: one book, next and previous, sleep)
- `tools/fake_sd/` desktop SD image and simulator for `app/`
- `firmware/pico/` points at `app/` (bench scripts stay in `bench/pico/`)
- `hardware/`, `case/`, `docs/` (current case: print STLs in [`case/stl/print/`](case/stl/print/), assembly STLs in [`case/stl/`](case/stl/), renders in [`case/png/`](case/png/). Writeup: [`docs/hardware-design.md`](docs/hardware-design.md), [`docs/decisions.md`](docs/decisions.md), [`docs/print-guide.md`](docs/print-guide.md), [`docs/bom.md`](docs/bom.md))

## Build order

Each step is proven before the next.

1. Zero 2 W bench: partial refresh check on the panel (`bench/`)
2. Pico 2 W with the panel on spi1, one hardcoded page
3. SD on spi0, stream a page from a book file, time decode plus SPI
4. Buttons, deep sleep and wake
5. TP4056 and MAX17048 battery gauge
6. Wifi sync last
