# Firmware notes

Pico 2 W, MicroPython. The flashed image is three files. Pins match `bench/pico/`. Behavior rules are in [CONVENTIONS.md](CONVENTIONS.md). The stage order is in [architecture.md](architecture.md).

| Repo file | On the device | Role |
| --- | --- | --- |
| `firmware/epd.py` | `:epd.py` | Panel driver. Full and partial refresh |
| `firmware/sdcard.py` | `:sdcard.py` | SD SPI driver |
| `firmware/main.py` | `:main.py` | Book list and page loop |

`./flash.sh` copies those three, plus `boot.py`, `setup_ap.py`, `tlsclient.py`, and the two public ISRG roots, then resets. It does not copy `wifi.json` or `reader.json`. Host checks are `tests/fw/`. There is no on-PC simulator.

## Pins

| Function | Pins | `main.py` now |
| --- | --- | --- |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 | yes |
| microSD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 | yes |
| Buttons, to GND, internal pull-ups | prev GP14, next GP26, menu GP20, back GP21 | yes |
| Reed (cover), to GND, internal pull-up | GP7 | yes. Level 0 sleeps |
| USB present | GP6 input, no pull. High means USB is present | yes. High skips lightsleep |
| MAX17048 I2C0, address 0x36 | SDA GP4, SCL GP5 | yes. Charge on each paint |
| VSYS fallback | ADC3 is VSYS/3 | yes. Volts when the gauge is missing |

EPBK pages are 1 = black. A full refresh writes the inverse to command 0x10 and the stored bytes to command 0x13. A partial refresh writes command 0x13 only, each byte inverted.

## Loop

With one profile, power cycle opens the last book. With more than one, boot lists the profile names. A file is `<title>.s<px>.epbk`. Menu picks the profile when there is a choice, then the title, then the size. `/profiles/<name>.json` stores the character offset and size. `/sd/state.json` stores the active profile name. `last_read` stays 0. Next and prev turn pages. Back returns to the size list. `full_every` in `/sd/config.json` sets how many partials run before a full refresh. Closing the cover puts the panel to sleep and calls timed `machine.lightsleep`. Opening the cover or a button wakes the Pico, and that paint is a full refresh. Each paint shows the charge at the top right. An open page also shows the title at the top left. The book loop has no radio. A missing Wi-Fi file opens the setup network from `boot.py`.

## Stage 8 and 9, not in this image

Field update and book sync are stages 8 and 9. The gateway service is in the repo. The reader side is not flashed.

When stage 8 is built: two roots, HMAC, verification stays on, and a normal manifest cannot replace `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, or the two root PEMs. A trial that does not reach a good sleep within 3 boots restores the previous image. The gateway does not serve books until stage 9. Service details are in `gateway/README.md`.
