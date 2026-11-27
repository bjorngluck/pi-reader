# Pico app (milestone 1)

MicroPython for the Pico 2 W. This build reads one book from the SD card:
next and previous, a small menu and library list, and the character offset
survives sleep. There is no Wi-Fi. Font size is the `.sN` file you open
from the library. The page is not rotated on the device.

Every wake loads `/state.json` and the profile again. The step saves both,
then sleeps. Python variables are not the memory.

## Modules

| File | Role |
| --- | --- |
| `main.py` | Boot, `/next` swap and rollback, wake reason, one step, sleep |
| `board.py` | Pin map and hardware. Host tests use `FakeHardware` |
| `dormant.py` | RP2350 dormant-wake registers for reed and buttons |
| `state.py` | `reading` / `menu` / `library` / `sleeping` in `/state.json` |
| `book.py` | EPBK v0 header, page table, PackBits, page and character offset |
| `panel.py` | Panel driver. Full refresh every N partials |
| `input.py` | Four buttons, cover reed, hold back+menu |
| `library.py` | `/books`, `/profiles/<name>.json`, last-read list |
| `gauge.py` | MAX17048, or VSYS on ADC3 if the gauge is missing |
| `sync.py` | Stub. Hold back+menu calls it. Wi-Fi is not implemented |

`bench/pico/sdcard.py` is copied to the device next to these files. The app
imports it as `sdcard` when it mounts the card. It is not part of the `/next` set.

## Deploy

Flash a Pico 2 W MicroPython UF2 first (see `bench/pico/README.md`). Then:

```
python3 -m pip install mpremote
cd app
mpremote connect auto cp main.py board.py dormant.py state.py book.py panel.py input.py library.py gauge.py sync.py :
mpremote connect auto cp ../bench/pico/sdcard.py :
mpremote connect auto reset
```

`main.py` on the device root is the program MicroPython runs at boot.

## SD card

FAT32, mounted at `/sd`.

```
/sd/books/*.epbk
/sd/profiles/<name>.json
/sd/state.json
/sd/config.json
/sd/next/          new app files, consumed on the next boot
/sd/prev/          previous app, used if that boot does not clear the flag
/sd/next.done/     the swap that already ran
```

Book files are `<title>.s<px>.epbk`. Profiles are documented in `docs/FORMAT.md`.
`state.json` holds the screen (`mode`), profile name, book file name, page,
partial counter, menu index, and `trial`.

`trial` is the boot flag:

- `copying`: the copy from `/next` did not finish. Restore `/prev`.
- `staged`: the new files are in place. This boot is the trial, and it sets `attempt` immediately.
- `attempt`: the previous trial never cleared the flag. Restore `/prev`.
- empty: the last boot finished. A later `/next` may swap.

A finished step clears `attempt` before sleep. The MicroPython runtime itself
is not on the card. See `docs/firmware-notes.md`.

While a book is on screen the panel stays powered, so partial refresh works.
Back, a closed cover, or a low battery sleeps the panel. The next open is a
full refresh. Below `low_voltage` the device draws a low-battery screen and sleeps.

## config.json

| Key | Default | Meaning |
| --- | --- | --- |
| `full_every` | 10 | Full refresh after this many partials |
| `low_voltage` | 3.3 | Sleep when the cell (or VSYS) is below this |
| `profile` | `default` | Profile name when state has none |
| `sleep_ms` | 3600000 | How long to wait for a pin change. On rp2, lightsleep with USB attached returns at once, so the wait then polls every 50 ms |

Missing file, or a missing key, uses the default.

## Desktop simulator

```
python3 tools/fake_sd/build_image.py /tmp/sd
python3 tools/fake_sd/sim.py /tmp/sd --press next,next,prev --png /tmp/page.png
```

`tools/fake_sd/build_image.py` writes a two-size demo book, a profile, state,
and config. `sim.py` runs `app/` on CPython against that folder. `--build`
creates the folder if you pass a new path. The PNG is the panel frame
(1 = black in the book, drawn as black).
