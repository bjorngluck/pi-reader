# Pi Reader

**DIY e-ink book reader. A PC or the gateway renders each page, and the Pico 2 W only decodes and shows it.**

![Pi Reader exploded case](wiki/assets/exploded-iso.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![MicroPython](https://img.shields.io/badge/MicroPython-1.29-blue.svg)](https://micropython.org/download/RPI_PICO2_W/)
[![Release](https://img.shields.io/badge/release-v0.1.0-green.svg)](https://pi-reader-docs.hacknow.info/)
[![Docs](https://img.shields.io/badge/docs-wiki-red.svg)](https://pi-reader-docs.hacknow.info/)
[![GitHub stars](https://img.shields.io/github/stars/bjorngluck/pi-reader?style=flat&label=Stars)](https://github.com/bjorngluck/pi-reader)
[![Discussions](https://img.shields.io/badge/Discussions-github-blue.svg)](https://github.com/bjorngluck/pi-reader/discussions)
[![Issues](https://img.shields.io/badge/Issues-support-orange.svg)](https://github.com/bjorngluck/pi-reader/issues)
[![Sponsor](https://img.shields.io/badge/Sponsor-%231EAEDB?logo=githubsponsors&logoColor=fff&style=flat)](https://github.com/sponsors/bjorngluck)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-ffdd00?logo=buymeacoffee&logoColor=black&style=flat)](https://www.buymeacoffee.com/bjorngluck)

### Why Pi Reader?

A closed e-ink reader should open the last book, turn a page, and sleep when the cover closes. Layout, fonts, and EPUB parsing belong on a computer. The reader stays a small MicroPython image on a Raspberry Pi Pico 2 W, with books on an SD card.

### Key features

- Pre-rendered EPBK pages: the Pico does no layout
- 7.5 inch Waveshare panel, partial page turns, full refresh on the `full_every` count
- Home menu: Continue reading, Settings, and Books
- Profiles, reading place, and shelf covers
- Cover reed sleep, charge percent, and a radio mark
- Phone setup on the `pi-reader` network when no Wi-Fi file is saved
- Gateway for books, profiles, signed firmware updates, and uploaded logs
- USB flash for an open board. The flash copies no Wi-Fi password and no reader key

### Quick start

See the full **[Getting started guide](https://pi-reader-docs.hacknow.info/getting-started/)**.

1. Flash the official MicroPython UF2 for the Pico 2 W
2. Copy the reader with `./flash.sh`
3. Run the host tests
4. Start the gateway if you want sync and updates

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

Run the gateway from a checkout. Details are in [gateway/README.md](gateway/README.md) and the [wiki](https://pi-reader-docs.hacknow.info/gateway/):

```
mkdir -p gateway/deploy/local/certs gateway/deploy/local/releases gateway/deploy/local/logs
cp gateway/deploy/.env.example gateway/deploy/.env
cd gateway/deploy
docker compose up -d --build
```

### Hardware

- Waveshare 7.5in e-Paper HAT (V2), 800x480, black and white, SPI
- Raspberry Pi Pico 2 W
- SD card on its own SPI bus for book files
- 1S LiPo through the LiPo Amigo Pro, MAX17048 fuel gauge

![Pi Reader closed view](wiki/assets/reader-closed.png)

Parts, wiring, and print notes:

- [docs/bom.md](docs/bom.md)
- [docs/hardware-design.md](docs/hardware-design.md)
- [docs/print-guide.md](docs/print-guide.md)
- [Wiki hardware](https://pi-reader-docs.hacknow.info/hardware/)

The cell is a protected 1S LiPo. Charge only between 0 C and 45 C, and never charge unattended. Keep the cell unplugged while wiring. Check polarity of every battery plug with a meter before the first connection, and never short the leads.

### Layout

- `renderer/` PC renderer and book file tools (EPUB, text, or PDF to EPBK pages)
- `bench/pico/` Pico 2 W panel, SD, button, reed, and gauge scripts (`bench/pico/README.md`)
- `firmware/` the device image
- `gateway/` HTTPS update and book service
- `wiki/` public docs, published at [pi-reader-docs.hacknow.info](https://pi-reader-docs.hacknow.info/)
- `case/`, `hardware/`, `docs/`
- `tools/` publish, gate, and secret checks
- Print STLs in [`case/stl/`](case/stl/), renders in [`case/png/`](case/png/)

### Prerequisites

- MicroPython on a Raspberry Pi Pico 2 W
- `mpremote`
- Python 3.12
- OpenSCAD, to export the case STLs
- Docker, to run the gateway

### Open source and contributing

Pi Reader is open source under the MIT license. Contributions, issues, feature ideas, and PRs are welcome.

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

Support is through [GitHub Issues](https://github.com/bjorngluck/pi-reader/issues). Questions and setups can also go to [GitHub Discussions](https://github.com/bjorngluck/pi-reader/discussions).

If you find Pi Reader useful, consider [sponsoring the project](https://github.com/sponsors/bjorngluck) or [buying me a coffee](https://www.buymeacoffee.com/bjorngluck).

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor-%231EAEDB?logo=githubsponsors&logoColor=fff&style=for-the-badge)](https://github.com/sponsors/bjorngluck)
&nbsp;
[![Buy me a coffee](https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20coffee&emoji=%E2%98%95&slug=bjorngluck&button_colour=FFDD00&font_colour=000000&font_family=Cookie&outline_colour=000000&coffee_colour=ffffff)](https://www.buymeacoffee.com/bjorngluck)

### Documentation

- Full docs and wiki: [pi-reader-docs.hacknow.info](https://pi-reader-docs.hacknow.info/)
- Firmware contract: [docs/CONVENTIONS.md](docs/CONVENTIONS.md)
- Architecture: [docs/architecture.md](docs/architecture.md)
- Book format: [docs/FORMAT.md](docs/FORMAT.md)
- Gateway: [gateway/README.md](gateway/README.md)
- Coding agents: [AGENTS.md](AGENTS.md) and [docs/CONVENTIONS.md](docs/CONVENTIONS.md)

### License

MIT. See [LICENSE](LICENSE).

---

**Repository:** [github.com/bjorngluck/pi-reader](https://github.com/bjorngluck/pi-reader)
