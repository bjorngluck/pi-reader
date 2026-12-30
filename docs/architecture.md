# Pi Reader architecture

[CONVENTIONS.md](CONVENTIONS.md) is the contract for the image that is flashed now. Field update and book sync are current.

## Now

`./flash.sh` copies 13 files: `boot.py`, `guard.py`, `setup_ap.py`, `tlsclient.py`, `update.py`, the two public ISRG roots, `epd.py`, `sdcard.py`, `link.py`, `home.py`, `log.py`, and `main.py`. It does not copy `wifi.json` or `reader.json`. Host checks are `tests/fw/`.

The reader is a Pico 2 W on a 1S LiPo through the LiPo Amigo Pro. The MAX17048 is on I2C0, GP4 SDA, GP5 SCL, address 0x36.

### Display

Waveshare 7.5in V2, 800x480, 1-bit. Partial refresh needs a panel sold after 2023-10-24. The bench confirmed that.

Measured on the Pico 2 W ([bench.md](bench.md)): a full BUSY is about 2.6 s, a partial BUSY is about 0.4 s. The controller stays awake between turns while the cover is open. Closing the cover sends deep sleep, waits until BUSY is idle, drives CLK, DIN, DC, CS, and RST low, then drives GP1 low. GP1 is EPD_PWR, active high. High is on. The next paint turns GP1 high, and does a full init and a full refresh before any partial. A full refresh that follows partials calls `init()` first. Without that `init()` the next full is not a full refresh.

List screens are drawn portrait 480x800 and turned into the panel in one pass (renderer default: `ROTATE_90` then 180, which is `ROTATE_270`) with a viper loop. Stored pages are not rotated.

### Pages

A PC renders EPUB or text to EPBK v0. See [FORMAT.md](FORMAT.md). The Pico does no layout. It reads one compressed page with `readinto` and decodes PackBits with the viper loop from `bench/pico/02_sd_stream.py`. On the bench that was about 60 ms to read and about 20 ms to decode. A partial BUSY then takes about 440 ms.

### Storage

Books live in `/books/`, one file per body size: `<title>.s<px>.epbk`. Books opens a shelf of small boxes, two columns and two rows. One text size opens the book. Several sizes are a row of boxes, and menu on a size opens that file. A file that does not start with `EPBK`, and a name without the size suffix, is skipped. `/sd/config.json` may set `full_every` (default 10). Settings, Refresh is the one writer, and it changes only that key. The buttons offer 1 through 99.

`/profiles/<name>.json` maps `book_id` to `offset`, `size_px`, and `last_read`. `offset` is `start_char` of the page last shown. `last_read` is the unix time when that page was saved, or 0 when the clock is not set. Sync books posts these files to the gateway. A page turned while the clock was unset is posted with the time the clock was set, so it beats an older place, and a later read on another reader still wins. For each book the newer `last_read` wins, and a tie keeps the copy the gateway already stored. The reader writes that merged copy back. An empty profile directory becomes `default.json`. With one profile, the next power cycle opens the last book at the saved page index. `offset` is the fallback and the size-change key. With two or more, boot shows profile boxes like the book shelf, and menu enters that profile. One profile skips the boxes. Sync books saves each picture beside the profile as the 184x276 cover bitmap. The daily post does not. The reader removes a picture only when the gateway has none. A failed conversion leaves the picture already on the card. A removed profile loses that picture too. The gateway page can change a profile's name, replace its picture, or remove that picture. A rename keeps the reading places and the picture under the new name. Progress posted under the old name still lands on that profile. Sync books moves the reader's places and picture to the new name, including a change of letter case, and when that profile is active it switches to the new name and keeps the place. The daily post does not apply a rename. A deleted profile is still removed.

`/sd/state.json` is the active profile name. The reader writes it when that name changes. Opening a size uses `page_for_char` on the saved offset. A book the profile does not mention opens at page 0. An old file that still has `book` and `page` is copied once into `default`. A missing profile is empty. A bad profile prints `profile ignored`. A bad `state.json` prints `state ignored`.

### Input

Prev GP14, next GP15, menu GP20, home GP21. Internal pull-ups, the other lead to ground. Level 0 is pressed.

Reed GP7 is the cover. Level 0 is closed. While it is closed, the panel is put to sleep and the Pico calls `machine.lightsleep` with a timeout of up to one hour, from `bench/pico/03_buttons_sleep.py` and `05_reed.py`. A button or an open cover wakes it. The IRQ name alone is not a press. The wake paint is one full refresh of the frame that should be showing. Opening the cover redraws the current screen and does not write `state.json`. A button wake draws that press, also as a full refresh. A timeout draws nothing and waits again.

USB-present GP6 is an input with no pull. High means USB is present, and the reader polls instead of calling lightsleep. A timed sleep returns at once while USB is attached, so that current is not the sleep current. The book loop has no radio. While the cover is open the only wait is `time.sleep_ms(20)`.

### Battery

Every paint stamps the MAX17048 charge at the portrait top right. A joined station adds a small arc mark just left of that number. While the setup access point is up, that spot is a ring instead. The book still does not join or start a radio. The number is the integer percent from the SOC register, on the same scale as [bench/pico/04_gauge.py](../bench/pico/04_gauge.py). If the gauge is missing, that corner shows VSYS volts. An open page also stamps the title, without the size suffix, at the top left. The labels are part of the same refresh. Nothing stores or uploads the reading.

### Onboard

When `/sd/wifi.json` or `/sd/config.json` has an `ssid` and a `password`, boot leaves the radio off and opens the book. The gateway is not contacted. Sync books and Check for updates turn the station on for that step and turn it off again when the step finishes. The corner stays blank while the radio is off. Sync books and Check for updates still use their own screens. A failed join does not open the setup access point.

A card with neither waits before the radio starts, so USB stays up. Home opens the `pi-reader` setup network and shows the session password and `http://192.168.4.1`. Menu on that screen opens the book and leaves the radio off. The phone submits the home network, the gateway URL, and a pairing code. A successful join writes `wifi.json` with `joined` set. It does not set the clock and it does not post `/pair`. `wifi.json` and `reader.json` stay on the card. USB flash does not copy them.

The reading place and the card go up once a day after the cover has stayed closed, before the reader sleeps. A failed post tries again the next time the cover closes. Opening the cover redraws the page and does not post. If the cover opens during that post, the reader redraws and the buttons work. The radio is off before sleep. Book downloads stay on Sync books. There is no automatic update check.

### Home menu

House opens the top list. With one profile the rows are Continue reading, Settings, and Books. The highlight starts on Continue reading. Continue opens the last book at the saved page. When there is no book to open, that row is greyed out and three bars does nothing. Settings opens the settings list. Books opens the shelf of small boxes. With more than one profile, house opens the profile boxes, and menu on a box opens Continue reading, Settings, and Books for that profile. A picture fills the box. A profile with none shows the first letter of its name, and the name under the box. One profile skips the boxes and opens this menu.

Next and prev move the highlight and stop at the ends. The three bars confirm. House does not step up one folder. From a page, a size list, a title list, or Settings it returns to this top list. With one profile, boot still opens the last page. With no saved page, boot shows the titles. This list appears when house is pressed.

Settings rows, in order:

| Row | Confirm |
| --- | --- |
| Check for updates | One manual check. The station turns on for this step and turns off when it finishes. The corner shows Wi-Fi once the station is up, including while the files copy. NTP runs first. If NTP fails, that check is skipped. A stored pairing code is redeemed when the reader has no key. A newer version is installed as a trial when each file hash matches. Close the cover once. Three boots without that sleep restore the previous files. |
| Sync books | One manual sync. The station turns on for this step and turns off when it finishes. The reader posts its profiles and the card first. The gateway keeps the newer `last_read` for each book, stores the card, and the reply sets the clock. The panel names the file and fills a bar while the bytes arrive. A failed join stays on the panel and does not open the setup network. The gateway being down fails the sync only. Missing books are written under `/books/`. |
| Storage | Free space, then one row per book. Menu on a book asks to delete it. Home deletes that file and drops its book id from every profile. Menu keeps it. |
| Refresh | Next and prev change how many partial page turns run before a full refresh. The range is 1 through 99. Three bars save that number as `full_every`. A value under 1 is rejected. Other keys in `config.json` stay as they are. |
| Sleep | Idle minutes before the panel rail cuts. |
| Upload log | Sends `/sd/log.txt` and `/sd/log.old` to the gateway. |
| Wi-Fi | Shows saved or not set. The radio is off on this screen. Confirm starts the existing setup screen. The setup network still starts only after house is pressed there. |

## Field update and book sync

These are current. The Settings rows above are the reader path.

### 8. Field update

Wi-Fi is the field update path once the case is closed. USB flash stays the open-case path and still copies no credentials. The gateway in this repo is that update service. It also serves books.

The check runs only when Settings, Check for updates is confirmed. It does not run on boot and it does not run on a timer. A newer version is installed as a trial when each file hash matches. The corner shows Wi-Fi once the station is up, including while the files copy. `boot.py` commits that trial when `/sd/slept` exists, and restores the previous files when three boots do not write it. These rules stay:

- TLS, two roots (ISRG Root X1, then ISRG Root X2). Verification is never turned off. NTP runs before the handshake. If NTP fails, that update is skipped.
- The check signs its request. The gateway rejects an unsigned call. A newer version is installed when each file hash matches.
- A normal manifest cannot replace the protected files: `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, and the two root PEMs. Replacing those takes `publish --core`. `reader.json` and `wifi.json` are never published.
- A new image is a trial. If it does not reach a good sleep within 3 boots, the previous image is restored.

The gateway listen port stays 10443. Set `GATEWAY_PORT` in `gateway/deploy/.env`. The example name is `gateway.example.com`.

### 9. Book sync

This is the Sync books row above. The gateway stores books as `<title>.s<px>.epbk` under the publish directory `books/`. `python -m gateway books add FILE --size 17` converts a text file, an EPUB, or a PDF and writes that name. A PDF must contain a text layer. A scan of pages is not redrawn. `GET /books` and `GET /books/<name>.epbk` require the user code in `X-Code`. `POST /progress` uses that same code. The body is `{"profiles": {name: {book_id: place}}}`, and may also carry the card and an optional `"reader": {"id": hex, "version": N}`. The reader field is optional and must never fail the post. The reply is `{"time": unix, "profiles": merged}`. A renamed profile also sends `renamed`, mapping each old name to the current one. Sync books moves the local profile. The daily post leaves the old name in place until then. A file already on the card is left as it is. The body is written to the card as it arrives.

The flashed image is the current reader. [CONVENTIONS.md](CONVENTIONS.md) is the contract.

## 1. Principles
- Reading state lives on the SD card. The book loop keeps running while the cover is open.
- The Pico does no layout. Pages are pre-rendered 1-bit bitmaps.
- Subtract first: no on-device EPUB, no touch, no grey levels.

## 2. Platform
- Reader: Raspberry Pi Pico 2 W, MicroPython, runs directly off a protected 1S LiPo (no boost).
- Power: cell > MAX17048 gauge > LiPo Amigo Pro (USB-C charging only).
- Bench scripts in `bench/pico/` run on the Pico 2 W.
- Runtime target: about 3 weeks at 5 mA average (TBD from bench sleep current).

## 3. Pins
| Function | Bus | Pins |
|---|---|---|
| Panel | spi1 | CLK GP10, MOSI GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 |
| SD | spi0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Gauge | I2C0 | SDA GP4, SCL GP5, addr 0x36, INT GP22 (reserved) |
| Buttons | GPIO | prev GP14, next GP15, menu GP20, home GP21 (pull-up, to GND) |
| Panel power | GPIO | GP1, EPD_PWR, active high |
| Cover | GPIO | reed switch GP7 (pull-up, closed = sleep) |
| USB present | GPIO | GP6, Amigo 5 V in via 100k/100k divider, wake on rising edge |

## 4. Display and refresh policy
- Waveshare 7.5in V2, 800x480, 1-bit, used in portrait at 480x800.
- The panel stays awake between page turns while the cover is open. A short turn is a partial refresh.
- Full refresh after `full_every` partials (default 10), and once after the panel rail has been off.
- Closing the cover, or five minutes with no button, puts the panel to sleep and drives GP1 low.
- 1-bit only. Images are dithered on the PC or the gateway.

## 5. Book format (`.epbk`)
- Rendered on the PC or the gateway from DRM-free EPUB, text, or a PDF with a text layer.
- One file per size: `<title>.s<px>.epbk`.
- Layout: header, page table, then independently compressed pages (1 = black).
- A cover block can sit in the file for the shelf.
- Position is a character offset, so changing size lands on the same sentence.
- Full byte layout: see `FORMAT.md`.

## 6. SD layout
```
/books/<title>.s<px>.epbk      shared by all profiles
/profiles/<name>.json          per person: {book_id: {offset, size_px, last_read}}
/profiles/<name>.pic           optional 184x276 shelf picture
/sd/state.json                 active profile name
/sd/config.json                full_every, idle_min, and other keys
/sd/wifi.json                  saved network and gateway URL
/sd/log.txt                    event log, capped
```
`wifi.json` and `reader.json` stay on the card. USB flash does not copy them.

## 7. Reader loop
The book loop has no radio. Next and prev turn pages. House opens Continue reading, Settings, and Books, or the profile boxes when more than one profile exists. Closing the cover sleeps the panel. Opening the cover redraws the current screen with a full refresh.

## 8. Modules
Pico firmware (`firmware/`):
- `boot.py`, `guard.py`: safe boot, trial commit, setup.
- `main.py`: book loop, shelf, profiles, page turns.
- `home.py`: home menu, sync, updates, log upload.
- `epd.py`: panel driver.
- `sdcard.py`, `link.py`, `log.py`, `setup_ap.py`, `tlsclient.py`, `update.py`.

PC side:
- `renderer/`: EPUB, text, or PDF to `.epbk`.
- `gateway/`: books, profiles, signed updates, and `/ui`.
- `tools/gate.py` and `tests/fw/`: host checks. There is no on-PC panel simulator in the flashed path.

## 9. Boot, update and rollback
- `./flash.sh` copies the 13 files onto Pico flash. It does not copy credentials.
- Check for updates is manual. A newer signed version is installed as a trial when each file hash matches.
- `boot.py` commits that trial when `/sd/slept` exists, and restores the previous files when three boots do not write it.
- A normal manifest cannot replace `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, or the two root PEMs.
- Core MicroPython recovery is USB plus BOOTSEL.

### 9a. Gateway updates (OTA)
- `tools/publish.py --src firmware` packs the firmware tree into a release on the gateway: manifest with version, channel, and file hashes.
- The check signs its request with a per-reader key kept on the card and the gateway, never in the repo.
- The only reader trigger is House, Settings, Check for updates.
- USB plus `mpremote` stays the open-case path.

## 10. Sync
- The book loop has no radio. Sync books and Check for updates turn the station on for that step.
- House, Settings, Sync books posts profiles and the card, then downloads missing books.
- The daily post sends the reading place and the card after the cover has stayed closed.
- Merge: per book per profile, newest `last_read` wins.
- Gateway URL lives in `wifi.json` on the SD, never in the repo.

## 11. Current reader
The flashed image reads books, turns pages, sleeps on the cover, shows charge, keeps profiles, syncs books, and installs a signed update as a trial.

## 12. Gateway pages
A GET or HEAD for `/` opens `/ui`. The pages list books, show who is reading a title, edit profiles, accept uploads, list readers, and set the display timezone.
