Coding agents read this file before any change.

## Pin map

From `app/board.py` `PINS` and `GAUGE_ADDR`. Buttons and the reed are inputs with pull-ups, the other lead to ground. Reed level 0 is closed. Level 1 is open.

| Function | Pin |
| --- | --- |
| Reed | GP7 |
| Previous | GP14 |
| Next | GP26 |
| Menu | GP20 |
| Back | GP21 |
| USB present | GP6, no pull. High means USB is present |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13. No MISO |
| SD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Gauge I2C0 | address 0x36, SDA GP4, SCL GP5 |

GP15 is not the next button. Use GP26. `27b09cc` moved next off GP15 because that pin stayed high with the pull-up on while shorted to ground. `89cf938` then moved next from GP22 to GP26 because GP22 is already taken, and GP15 on the bench Pico still stays high when shorted to ground. Next is GP26, physical pin 31.

SPI(1) defaults MISO to GP8, which is panel DC. Build the SPI object with `miso=None`, then create the DC pin.

## flash.sh

`./flash.sh` copies every file from `tools/flash.py` `local_flash_files`. There is no size-only skip. `main.py` is always copied. `mpremote cp` still skips a file on the board when the hash matches.

Every `mpremote` call (`mkdir`, `cp`, and `reset`) runs with stdin from `/dev/null`. The file list is a temp file, not the loop's stdin. `tests/fw/test_flash.py` (`test_mpremote_does_not_eat_the_file_list`) runs the script with a fake `mpremote` that does `cat >/dev/null` and checks that every listed file was copied and that `reset` ran last.

## Known-good bench

`docs/bench.md` records the 2026-11-27 Pico 2 W pass. That writeup landed in `85f869e`. `b9e05c3` removed the sleep-current notes and did not change these results. No `bench/pico` script has changed since `85f869e`. Do not regress the file at the commit in the last column. That is the text that was on the device for the pass.

`b99f451` is not the known-good copy of `02_sd_stream.py`. It only raised the SD clock. Later commits changed the page turn. The white page in `docs/bench.md` is the polarity fix, `8755baa`.

| Script | 2026-11-27 result | Known-good commit |
| --- | --- | --- |
| `bench/pico/01_panel.py` | Full BUSY 2589 ms. 40 partials, 380 to 382 ms. `PARTIAL_OK yes` | `f52f449` (panel driver it imports: `epd75.py` at `8755baa`) |
| `bench/pico/02_sd_stream.py` | Page 5, SD 20 MHz, full 2588 ms, partial 441 ms, white page | `8755baa` |
| `bench/pico/03_buttons_sleep.py` | Press mode. One line each for prev, next, menu, and back | `7452ff6` |
| `bench/pico/04_gauge.py` | I2C 0x36, version 0x0012. VCELL 4.050 V. SOC 83.03% | `b58e27f` |
| `bench/pico/05_reed.py` | GP7 closed 0, open 1. USB sleep returns at once, then the 50 ms poll | `5679422` |
| `bench/pico/06_refresh.py` | K=5. Full about 2588 ms. Partial 440 to 442 ms | `493b1ae` |
| `bench/pico/epd75.py` | Same partial and full path as the panel and SD passes | `8755baa` |
| `bench/pico/sdcard.py` | Init after a soft reset. Pass, no power cycle | `7452ff6` |

## Waveshare panel

Partial refresh stores the inverse of a full refresh's 0x13 image. `epd75.display_partial` writes its buffer straight to command 0x13 and does not invert. Invert once, in `app/panel.py` (`_partial` uses `_rows(image, True)`). CDI for that partial is 0xA9, sent with command 0x50. A full refresh after partials must call `init()` first (`epd75.init` in `06_refresh.py`, and `Panel._full` when the panel is not already in full mode). The full path is unchanged: `display_epbk` writes an EPBK page (1 = black) to 0x13 as stored.

## Interactive scripts

`mpremote run` does not forward stdin. Scripts that read input are copied to an importable name, then started from the REPL with Ctrl-D and `import`. Do not use `mpremote run` for those. `bench/pico/README.md` does this for `03_buttons_sleep.py` (`btn03`), `05_reed.py` (`reed05`), and `06_refresh.py` (`refresh06`). The same rule applies to `02_sd_stream.py`.

## Imports

app imports must pass test_device_imports; no CPython-only modules (hmac, typing, dataclasses, pathlib, os.path).

## Boot

boot.py is safe-mode only (USB is off while it runs). Hold Back at boot for a safe mode REPL. Never lightsleep while USB is present. Setup still waits for the menu and back chord, and that chord is handled in main.py after USB is up.

## Scope

A charge every few weeks is success. Do not add deep sleep, battery metering, or other extras unless the task asks for them.
