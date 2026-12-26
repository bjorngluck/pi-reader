# Requirements

## Reader

- Raspberry Pi Pico 2 W
- Official MicroPython UF2 for the Pico 2 W
- Waveshare 7.5in e-Paper HAT (V2), 800x480, black and white
- microSD card, 16 GB or more
- Protected 1S LiPo, LiPo Amigo Pro, MAX17048 gauge

Parts list: [Bill of materials](../hardware/bom.md). Safety: [Safety](../hardware/safety.md).

## Host tools

| Tool | Why |
|------|-----|
| `mpremote` | `./flash.sh` copies the reader |
| Python 3.12 | Host tests, renderer, publish |
| OpenSCAD | Export case STLs |
| Docker | Run the gateway |

## Repo checkout

```
git clone https://github.com/bjorngluck/pi-reader.git
cd pi-reader
```

Host tests:

```
python3 -m unittest tests.fw.test_reader
python3 -m unittest discover -s tests/gateway
python3 tools/check_secrets.py
```
