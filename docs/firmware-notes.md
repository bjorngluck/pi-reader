# Firmware notes

Pico 2 W, MicroPython. The application is `app/`. Pins match `bench/pico/`.
Deploy, the SD layout, and `config.json` are in `app/README.md`.

Milestone 1 reads one book (next, previous, sleep). The menu can open the
library. Wi-Fi is not in this build. `sync.py` is a stub.

## Module map

| Module | Role |
| --- | --- |
| `app/main.py` | Boot, `/next` swap and rollback, wake reason, dispatch, sleep |
| `app/board.py` | Pins and hardware. Fakes live here so host tests do not touch the chip |
| `app/state.py` | `reading`, `menu`, `library`, `sleeping` in `/sd/state.json` |
| `app/book.py` | EPBK v0 header, page table, PackBits, page and character offset |
| `app/panel.py` | Driver, full and partial refresh, full frame every 10 partials by default |
| `app/input.py` | Four buttons, reed, hold back+menu |
| `app/library.py` | `/books`, `/profiles/<name>.json`, last-read list |
| `app/gauge.py` | MAX17048 at 0x36, VSYS on ADC3 if the gauge is missing |
| `app/sync.py` | Stub only |

Host checks are `tests/fw/`. `tools/fake_sd/` builds a card folder and runs
`app/` on CPython. The simulator writes the panel frame as a PNG.

## Pins

| Function | Pins |
| --- | --- |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 |
| microSD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Buttons to GND, internal pull-ups | prev GP14, next GP15, menu GP20, back GP21 |
| Reed (cover) to GND, internal pull-up | GP7 |
| USB present | GP6 input, no pull. 100k/100k divider off USB 5V. High means USB is present |
| MAX17048 I2C0, address 0x36 | SDA GP4, SCL GP5 |
| VSYS fallback | ADC3 is VSYS/3 |

EPBK pages are 1 = black. A full refresh writes the inverse to command 0x10
and the stored bytes to command 0x13. A partial refresh writes command 0x13
only, same bytes.

## Reed

The cover reed is GP7, the other lead to GND, internal pull-up. A change on
that pin wakes the Pico, same as the four buttons. GP6 (USB present) is the
other edge wake: no pull, high when the USB 5V divider is up. Cover closed sleeps.
Opening the cover shows the book again. Hold back and menu together calls
the sync stub.

State is saved before sleep. The next wake is a new step: it reads
`/state.json` and the profile, then handles one press. The character offset
in the profile is the reading position.

## App update from /next

A sync (later) writes the new application into `/sd/next` and leaves the
current files in place. On boot `main.py` checks `/sd/next/main.py`.

- It copies the running app to `/sd/prev`, copies `/next` over the app, and
  renames `/next` to `/next.done`.
- `state.json` field `trial` is the boot flag. `staged` means the new files
  are on the device and this boot is the trial. The trial sets `attempt`
  before it does anything else.
- A finished step clears `attempt`. If a later boot still sees `attempt`,
  the new app did not finish, and `/prev` is copied back.
- `copying` means the copy itself did not finish. That also restores `/prev`.

This build does not look at `/update`. Offline install of a folder by that
name is not implemented. No network is required for the `/next` swap.

## MicroPython core

The MicroPython runtime is not updated from the SD card. Flash a new UF2
over USB with the case open (hold BOOTSEL), or use the SWD header. The
application update path above does not replace the core.
