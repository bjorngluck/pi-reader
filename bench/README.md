# bench

Pi Zero 2 W test of the Waveshare 7.5in V2 panel. Step 1 of the build order.

## Panel note

Partial refresh only works on panels sold after 2023-10-24. Older panels
ignore or garble `display_Partial`. If partial looks wrong on a first run,
check the panel revision before debugging code.

## Wiring

The HAT plugs straight onto the 40 pin header of the Zero 2 W, no wires.
For reference, the HAT uses SPI0 and these BCM pins:

| Signal | BCM pin | Physical |
| --- | --- | --- |
| VCC | 3V3 | 1 |
| GND | GND | 6 |
| DIN (MOSI) | 10 | 19 |
| CLK (SCLK) | 11 | 23 |
| CS | 8 | 24 |
| DC | 25 | 22 |
| RST | 17 | 11 |
| BUSY | 24 | 18 |

## Setup

```
sudo raspi-config nonint do_spi 0
sudo apt install python3-pil python3-numpy python3-spidev python3-gpiozero git
git clone --depth 1 https://github.com/waveshareteam/e-Paper.git
export PYTHONPATH=$PWD/e-Paper/RaspberryPi_JetsonNano/python/lib
```

## Run

Render a book on a PC first (see `renderer/README.md`), copy the `.epbk` file
over, then:

```
python3 bench/bench_refresh.py --book book.epbk --pages 30 --full-every 10 --out refresh_log.csv
```

Args: `--book` book file, `--pages` how many pages (default 30), `--full-every`
K (default 10, 0 means never), `--out` csv path. Page 1 is a full refresh,
the rest are partial with a full refresh every K pages. The csv has
`page,mode,seconds`. The panel is put to sleep at the end.

See `TEST_PLAN.md` for the full procedure.
