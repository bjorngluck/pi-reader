Coding agents read this file before any change.

The stage order lives in `docs/architecture.md`. This file is the contract for the image that is flashed now.

## Pin map

Buttons are inputs with pull-ups, the other lead to ground. Level 0 is pressed. Reed level 0 is closed. Level 1 is open.

| Function | Pin |
| --- | --- |
| Reed | GP7 |
| Previous | GP14 |
| Next | GP15 |
| Menu | GP20 |
| Back | GP21 |
| USB present | GP6, no pull. High means USB is present |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13. No MISO |
| EPD power | GP1, EPD_PWR, active low. Low is on |
| SD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Gauge I2C0 | address 0x36, SDA GP4, SCL GP5 |

Next is GP15, physical pin 20. The other lead goes to ground.

SPI(1) defaults MISO to GP8, which is panel DC. The panel driver builds SPI with `miso=None`, then creates the DC pin.

The reader uses previous, next, menu, home, the reed, USB-present, the gauge, the panel, and the SD card.

## Flash

The device image is three files, copied by `./flash.sh`:

| Repo file | On the device | Source |
| --- | --- | --- |
| `firmware/epd.py` | `:epd.py` | this tree. Not a copy of `bench/pico/epd75.py` at `8755baa` |
| `firmware/sdcard.py` | `:sdcard.py` | `bench/pico/sdcard.py` at `7452ff6`, unchanged |
| `firmware/main.py` | `:main.py` | the book list and page loop |

`mpremote cp` still skips a file when the hash matches. The script then runs `mpremote rm :boot.py` and ignores a missing file. `mpremote reset` runs last. Every `mpremote` call uses stdin from `/dev/null`. Bench scripts are not copied.

## boot.py

`firmware/boot.py` runs first. When `/sd/wifi.json` or `/sd/config.json` already has an `ssid` and a `password`, boot leaves the radio off and opens the book. The gateway is not contacted. Sync books and Check for updates turn the station on for that step and turn it off again when the step finishes. The corner stays blank while the radio is off. A failed join does not open the setup access point. A card with neither waits before the radio starts, so USB stays up. Home opens the `pi-reader` setup network and shows the session password and `http://192.168.4.1` on the panel. Menu opens the book and leaves the radio off. `./flash.sh` copies `boot.py`, `setup_ap.py`, `tlsclient.py`, and the two public ISRG roots. It does not copy `wifi.json` or `reader.json`.

## Config

Config never in code, defaults only; config lives in `/sd/config.json`, later editable from the reader menu.

| Key | Default | Meaning |
| --- | --- | --- |
| `full_every` | 10 | Full refresh after this many partial page turns |
| `idle_min` | 5 | Minutes with no button press before panel power cuts |

A missing file, a missing key, bad JSON, or a value outside range uses the default and prints one line to USB. Unknown keys are ignored. `full_every` is 1 to 99. `idle_min` is 1 to 60. The reader writes this file from Settings, Refresh and from Settings, Idle. Each save changes only its own key. Other keys stay.

## Panel session

This is the power and page-turn contract. `firmware/epd.py`, `firmware/main.py`, and `firmware/home.py` follow it.

1. GP1 is active low. Boot drives it low. It stays low while the reader is in use. That is panel power on.
2. Boot drives power on and initializes the controller once. The first paint sends one full refresh and does not initialize the controller again. Power stays on.
3. A full refresh of a book page writes the stored bytes to command 0x13 and the inverted bytes to command 0x10, then command 0x12. It does not use the partial window commands 0x91 and 0x90.
4. Full init, before power-on command 0x04, sends soft-start 0x06 with bytes 0x27, 0x27, 0x27, 0x17, then power setting 0x01 with bytes 0x07, 0x07, 0x28, 0x17. If that init raises busy timeout, GP1 stays low, the book loop keeps running, and the next paint tries init again.
5. While power is on and the controller is awake, a book page turn and a menu or list move are the short refresh from before panel power saving. The first one resets the controller, sends 0x00 0x1F, turns the controller on with 0x04, then sends 0xE0 0x02 and 0xE5 0x6E. It writes one picture to command 0x13 and does not send command 0x10, then command 0x12. A book page is inverted once before that write. A menu picture is already 1 = white and is not inverted again. Later short refreshes in that stretch do not reset. It does not deep-sleep and does not cut power.
6. Book page turns are counted. After a full refresh, the next `full_every` page turns are short refreshes. The turn after that is a full refresh, and the count returns to 0. Home, the shelf, Settings, and a link-mark redraw do not add to this count.
7. The controller stays awake between paints. A paint does not send deep sleep. Power stays on.
8. If no button is pressed for `idle_min` minutes, panel power cuts. The default is 5. Settings is house, next to Settings, menu. Idle is the next row. Next and previous change the number. Menu saves it. A link-mark change does not reset this timer.
9. Closing the cover cuts panel power immediately. It does not wait for the idle timer.
10. Cutting power deep-sleeps the controller first if it is awake, waits until BUSY is idle, then drives CLK, DIN, DC, CS, and RST low, drops the BUSY pull-up, then drives GP1 high.
11. After power has been cut, it stays off until a button press or the cover opens. A link mark does not turn it back on and does not paint. The wake paint is one full refresh of the screen that is current after that press, and the partial count is 0. Later page turns are short refreshes again, counted from 0.
12. A failed paint deep-sleeps the controller, leaves GP1 low, and the next paint is a full refresh.
13. Settings, Wi-Fi, Sync books, and Check for updates use the panel the book loop already holds. They do not build a second panel. They leave the rail on when they return.

## Scope

Boot shows one row per title in `/books/` when there is no saved page. A book file is `<title>.s<px>.epbk`. The three-bar button confirms the highlighted row. A profile opens Continue reading, Books, and Settings. Continue opens the last book at the saved page. Books opens a shelf of small boxes, two columns and two rows. Next and previous move one title, and the other books in that group of four stay on the screen. The first and last book of the library stop. One text size opens the book. Several sizes are a row of boxes, and menu on a size opens that file. Settings is Refresh, Idle, Wi-Fi, Sync books, and Check for updates. Refresh changes how many partial page turns run before a full refresh, and the three bars save that number. Idle changes how many minutes with no button press cut panel power, and the three bars save that number. Wi-Fi shows joined or not, and the three bars open the setup screen. The setup network still starts only after house is pressed there. Sync books downloads every missing book from the gateway into `/books/`, including each text size of one title. The panel names the file and fills a bar while the bytes arrive. A file already on the card is skipped. Check for updates runs one check. It sets the clock first, and it skips the check when that fails. A new signed version replaces the application files as a trial. A real cover sleep writes `/sd/slept`. Three boots without that file restore the previous files. A normal manifest cannot replace `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, the two root certificates, `wifi.json`, or `reader.json`. A full refresh runs on the `full_every` schedule, default 10 partials, and once after the panel rail has been off. It is not forced on every screen. On an open page the three bars do nothing. The house button is home. From a page, a size list, a title list, or Settings it opens the top list: Continue reading, Books, and Settings, or the profile names when more than one profile exists. It does not step up one folder. Next and prev move the cursor and stop at the first and last row. They do not wrap. Each list row is a box in the middle of the page. The selected box is filled. The row text is 16 px. A cursor move is a partial refresh. `/profiles/<name>.json` remembers each book by `book_id`: `offset` (`start_char` of the page shown), `size_px`, and `last_read` 0. There is no clock in this image, so `last_read` stays 0. `/sd/state.json` stores the active profile name. One profile opens the last book on the saved page index. The character offset is only the fallback, and the way a size change finds the sentence. Home from that page returns to the top list. Two or more boot on the profile list, and menu enters that profile. A size opens at `page_for_char` of the saved offset. A book with no entry opens at page 0. An old `state.json` with `book` and `page` is copied once into `default` and then becomes `{"profile": "default"}`. A name that is not `<title>.s<px>.epbk`, and a file that does not start with `EPBK`, is skipped. Files outside `/books/` are ignored. Next and prev turn pages: the next `full_every` turns are partial, then one full refresh, and `init()` runs before every full. Leaving a page follows that same schedule. After a page is shown, the reader writes that book into the active profile. It writes `state.json` when the active profile changes. It writes `config.json` from Settings, Refresh and from Settings, Idle. A missing state file means page 0 and prints nothing. A bad file or an unknown book prints `state ignored` and means page 0. The book loop has no radio. Setup, when the Wi-Fi file is missing, is `boot.py`. While the cover is open the only wait is `time.sleep_ms(20)`. While GP7 is closed the reader puts the panel to sleep and calls `machine.lightsleep` with a positive timeout, for up to one hour, then waits again. A timeout does not draw. It never calls lightsleep with no timeout. GP6 high means USB is present, and the reader polls every 50 ms instead of sleeping. A lightsleep return in under 50 ms with no pin change does the same poll for the rest of that hour. Opening the cover redraws the same screen and does not write `state.json`. Every paint stamps the charge at the portrait top right: an integer percent from the MAX17048, or VSYS volts when that gauge is missing. A joined station adds an arc mark just left of that number. While the setup access point is up, that spot is a ring. An open page also stamps the title, without the size suffix, at the top left. GP25 is driven high only to read that ADC and is then restored. The reading is not written to a file. If the SD card does not mount, the panel shows `no sd card` and the error is printed to USB. Busy waits time out. GP1 is EPD_PWR, active low. Boot drives GP1 low and leaves it low while the reader is in use. The first paint is one full refresh, and the rail stays on between paints. A paint does not deep-sleep the controller. A failed init leaves the rail on and the book loop keeps running. The next paint tries init again. Settings Wi-Fi, Sync books, and Check for updates draw on the panel the book loop already holds. They do not build a second panel, and they leave the rail on. Cover close, and the idle timeout, turn the rail off only after deep sleep and an idle BUSY line, and only once CLK, DIN, DC, CS, and RST are low. BUSY drops its pull-up while the rail is off. While the rail is off, a link mark does not paint and does not turn the rail on. The next paint, from a button or from opening the cover, is one full refresh and the partial count starts at 0.

The book list, the `no books` screen, and the `no sd card` screen are drawn portrait 480x800 and turned into the 800x480 panel buffer in one pass. That turn is the renderer default: PIL `ROTATE_90`, then 180, which is `ROTATE_270`. Do not rotate 90 and then run a second 180 loop. On the Pico the turn is a viper loop. A Python loop over every pixel takes a few seconds, and a button press looks ignored until that loop finishes. Stored pages are copied into the panel as they are in the file. A page turn reads the compressed bytes with `readinto` and decodes PackBits with the viper loop from `bench/pico/02_sd_stream.py`. The partial image is inverted without a Python walk of all 48000 bytes. On the bench that path was about 60 ms to read, about 20 ms to decode, and about 440 ms of partial BUSY. A Python PackBits walk is about a second and a half on a text page, and the Python invert is about half a second, which is the multi-second wait before the panel starts.

The four buttons are armed with a falling-edge IRQ latch (`on_edge`, `arm`, `Pin.IRQ_FALLING`), the same shape as `bench/pico/03_buttons_sleep.py`. `poll` waits `time.sleep_ms(20)` while the cover is open. If a name is latched, `poll` returns it even when that pin is already high, then clears the latch. A latch for a button that was still held is the bounce on release and is not a second press. If nothing is latched, `poll` keeps the idle 1-to-0 sample, so a long hold is one press and the same press is not applied twice. The closed-cover wait does not use that latch as the press. After lightsleep it waits 20 ms and reads levels. A latched name whose pin is high does not turn a page. The reed is armed on the edge that leaves closed, and a low reed is not a button. Do not change `epd.py` for this.
