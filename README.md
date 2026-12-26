# pi-reader

DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them.

The stage order is in [docs/architecture.md](docs/architecture.md). The flashed image follows [docs/CONVENTIONS.md](docs/CONVENTIONS.md).

## Hardware

- Waveshare 7.5in e-Paper HAT (V2), 800x480, black and white, SPI
- Raspberry Pi Pico 2 W
- SD card on its own SPI bus for book files
- 1S LiPo through the LiPo Amigo Pro, MAX17048 fuel gauge

## Layout

- `renderer/` PC renderer and book file tools (EPUB or text to EPBK pages)
- `bench/pico/` Pico 2 W panel, SD, button, reed, and gauge scripts (`bench/pico/README.md`)
- `firmware/` the device image
- `gateway/` HTTPS update and book service
- `case/`, `hardware/`, `docs/`
- `tools/` publish, gate, and secret checks
- Print STLs in [`case/stl/`](case/stl/), renders in [`case/png/`](case/png/)

## Prerequisites

- MicroPython on a Raspberry Pi Pico 2 W
- `mpremote`
- Python 3.12
- OpenSCAD, to export the case STLs
- Docker, to run the gateway

## Quickstart

Flash the official MicroPython UF2 for the Pico 2 W, then copy the reader:

```
./flash.sh
./flash.sh --port /dev/ttyACM0
./flash.sh --dry-run
```

`--dry-run` lists each file and the name it would get on the device. `--port` is optional. Hold BOOTSEL, copy the MicroPython UF2, then run the script once the board is on the serial device. `./flash.sh` copies the reader, the setup code, and the two public ISRG roots, then resets. It does not copy a Wi-Fi password or a reader key. A reader without those files opens a `pi-reader` network and shows the join details on the panel.

Run the host tests:

```
python3 -m unittest tests.fw.test_reader
python3 -m unittest discover -s tests/gateway
python3 tools/check_secrets.py
```

Run the gateway from a checkout. Details are in [gateway/README.md](gateway/README.md):

```
mkdir -p gateway/deploy/local/certs gateway/deploy/local/releases gateway/deploy/local/logs
cp gateway/deploy/.env.example gateway/deploy/.env
cd gateway/deploy
docker compose up -d --build
```

## What the reader does now

The reader lists titles in `/books/`, opens a book, turns pages, and returns home. A power cycle opens the last book. Partial turns follow `full_every` in `/sd/config.json`. Each profile in `/profiles/` remembers a book's place. `/sd/state.json` names the active profile. Closing the cover sleeps the Pico until a button or an open cover. Each screen shows the charge. An open page also shows the title. With no Wi-Fi file, boot opens a `pi-reader` setup network. Sync books and Check for updates use the gateway. The rules are in [docs/CONVENTIONS.md](docs/CONVENTIONS.md).

## Hardware and safety

Parts, wiring, and print notes:

- [docs/bom.md](docs/bom.md)
- [docs/hardware-design.md](docs/hardware-design.md)
- [docs/print-guide.md](docs/print-guide.md)

The cell is a protected 1S LiPo. Charge only between 0 C and 45 C, and never charge unattended. Keep the cell unplugged while wiring. Check polarity of every battery plug with a meter before the first connection, and never short the leads.

## Contributing

Read [docs/CONVENTIONS.md](docs/CONVENTIONS.md) before changing firmware. Keep diffs small. Run the host tests and `python3 tools/check_secrets.py` before you open a change.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
