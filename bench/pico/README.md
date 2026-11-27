# Pico 2 W bench

Panel, SD, buttons, and the fuel gauge on a Pico 2 W with MicroPython.
This is the official bench. Run `01_panel.py` through `04_gauge.py` with `mpremote run` on the reader. `../bench_refresh.py` is legacy.

Partial refresh only works on a Waveshare 7.5in V2 sold after 2023-10-24.
The date sticker on the panel is the record. Script 01 asks you to type it.

## Wiring

| Function | Pins |
| --- | --- |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13. No MISO |
| microSD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Buttons to GND, internal pull-ups | prev GP14, next GP26, menu GP20, back GP21 |
| Reed (cover) to GND, internal pull-up | GP7 |
| MAX17048 I2C0, address 0x36 | SDA GP4, SCL GP5 |
| VSYS fallback | ADC3 is VSYS/3 |

GP15 is dead on the bench Pico. It reads high with the pull-up on while shorted to GND, so it is not a button. GP22 is already taken. Next is GP26, physical pin 31.

SPI(1) on this chip defaults MISO to GP8. GP8 is the panel DC pin. `epd75.py` builds the SPI object with `miso=None`, then creates `Pin(8, Pin.OUT)` for DC. If DC is created first, SPI takes GP8 back and the panel never sees the data/command line.

The Waveshare framebuffer is 1 = white. EPBK pages are 1 = black, so
`epd75.display_epbk()` inverts that buffer and writes the page to command
0x13 unchanged.

`epd75.py` is a cut-down copy of Waveshare's MIT `Pico_ePaper-7.5.py`.
`sdcard.py` is the MIT SPI SD driver from micropython-lib.

## Flash MicroPython

Use the firmware built for `RPI_PICO2_W` from
<https://micropython.org/download/RPI_PICO2_W/>.

1. Hold BOOTSEL and plug in USB.
2. Copy the `.uf2` onto the drive that appears.
3. Unplug it and plug it back. It should show up as a MicroPython board.

```
python3 -m pip install mpremote
cd bench/pico
mpremote connect auto cp epd75.py sdcard.py :
mpremote connect auto run 01_panel.py
mpremote connect auto run 02_sd_stream.py
mpremote connect auto run 03_buttons_sleep.py
mpremote connect auto run 04_gauge.py
mpremote connect auto cp 05_reed.py :reed05.py
```

`mpremote run` executes the local script. `epd75.py` and `sdcard.py` have to
be on the board first, because the scripts import them from the device.

Order is 01, then 02, then 03, then 04. 02 needs a FAT32 card with an
`.epbk` on it (PackBits or raw pages). 03 and 04 do not.

## What each script prints

1. `01_panel.py` draws a full-frame pattern, then 40 partial updates of a
   counter. Every refresh prints BUSY milliseconds (from the refresh command
   until BUSY releases). Every 5 partials it prints the count, so you can
   note when ghosting bothers you. At the end it asks whether partial
   refresh worked and prints `PARTIAL_OK yes` or `PARTIAL_OK no`, then a
   summary block with the date sticker and the ghosting count.
2. `02_sd_stream.py` mounts the card, asks which book and which page, then
   prints `sd baud`. The chosen page is a full refresh. After 10 s, and again
   every 10 s, the next page is a partial refresh, three times, or fewer when
   the book ends. Each turn prints `page`, `read ms`, `decode ms`,
   `display ms`, and `crc`. Ctrl-C sleeps the panel. The card is initialised
   slowly, then SPI0 is raised to 20 MHz, or 10 MHz, or 5 MHz, whichever is
   the fastest that reads sector 0 cleanly.
3. `03_buttons_sleep.py` asks `mode press or sleep [press]`. Enter runs
   the press mode: for 20 s each new low on prev GP14, next GP26, menu GP20,
   or back GP21 prints `press <name>`, then `press window done`. No sleep,
   so the USB REPL stays up. Copy it as `btn03.py`, Ctrl-D, `import btn03`.
   `sleep` is the older path: page 0, panel sleep, then a one-hour
   `machine.lightsleep`. A low button or the reed shows the next page and
   prints `press_to_page_ms`. Unplug USB after `asleep` or the chip does not
   stay asleep. Plug it back after a wake to read the millisecond line.
4. `04_gauge.py` prints `VCELL_V`, `SOC_PCT`, `CRATE_PCT_PER_H`, and
   `VSYS_V` five times. If the gauge is missing it still prints VSYS.
5. `05_reed.py` does not use the panel. Copy it as `reed05.py` (a name
   `import` can load). In `mpremote repl`, press Ctrl-D, then
   `import reed05`. For 20 s it prints `gp7=0 closed` or `gp7=1 open`
   every 200 ms. Closed is level 0, the reed to ground. Open is the
   pull-up. It then asks `Arm GP7 wake and lightsleep? [y/n]`. `n` prints
   `skipped`. `y` arms the edge opposite the current level and calls
   `machine.lightsleep(30000)`. With USB attached that returns in about
   1 ms and the script says so, then polls every 50 ms. Moving the magnet
   prints `wake reason pin`. Leaving it still for 30 s prints
   `wake reason timeout`.
6. `06_refresh.py` asks for a book, a page, and `full every K partials [5]`.
   The chosen page is a full refresh. Next (GP26) and prev (GP14) turn
   pages with `display_partial`. Every K partials the next draw is full.
   Each draw prints `page`, `full` or `partial`, `partials`, and `ms`.
   `ms` is the value `display_epbk`, `display`, or `display_partial` returns,
   which is the refresh time. That is the same number `02` prints as
   `display ms`. A full after partials calls `init()` first, so it is a full
   refresh again.
   Ctrl-C prints `stopped` and sleeps the panel. Copy `epd75.py`,
   `sdcard.py`, `02_sd_stream.py`, and this file as `refresh06.py`.
   Ctrl-D, `import refresh06`.
7. `07_sleep.py` is the no-USB current check. Do not copy it to `main.py`.
   Copy `../../app/dormant.py`, `epd75.py`, and this file as `sleep07.py`.
   Ctrl-D, `import sleep07`. The LED blinks 3 times, the panel sleeps, then
   there is a 5 s pause. Unplug USB and put the meter on uA, in series on
   the cell lead. `lightsleep()` with no arguments is dormant.
   `dormant.py` enables the RP2350 dormant-wake registers for reed GP7 and
   next GP26 (and the other buttons) before that call. The pad pull-up stays.
   A wake blinks the LED 5 times, adds one to `wake_count.txt`, and sleeps
   again. Plugging USB back in does not wake it. Power-cycle, replug, and
   read `wake_count.txt`. Point B is the CPU-on current after the panel
   sleeps. Point C is the dormant reading for `docs/bench.md`.

## Sleep current

Software cannot measure sleep current. Read it on a USB meter or an inline
meter.

Measure on the cell side. Put the meter in series between the cell and the
gauge. That reading includes charger and gauge draw.

Start on the mA range. Switch to uA only once the Pico is asleep, or wake
current can reset the meter.

The cell has to be powering the Pico before you unplug USB. With USB plugged
in, `lightsleep` can wake on USB interrupts, so the chip is not really asleep
and the meter is wrong. Unplug USB after `03_buttons_sleep.py` prints
`asleep`. Plug it back after a wake to read `press_to_page_ms`. The panel
still updates with USB unplugged. The script prints a `sleep_current_mA:`
line to fill in.

## Results

| Item | Result |
| --- | --- |
| partial yes/no | |
| date sticker | |
| press-to-page ms | |
| sleep current mA | |
| partials before ghosting | |
