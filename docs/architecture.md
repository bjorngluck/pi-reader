# Pi Reader architecture (v1, base build)

The stage order is below. [CONVENTIONS.md](CONVENTIONS.md) is the contract for the image that is flashed now. Do not treat a later stage as current behavior.

## Now

`./flash.sh` copies `firmware/epd.py`, `firmware/sdcard.py`, `firmware/link.py`, `firmware/main.py`, `boot.py`, `setup_ap.py`, `tlsclient.py`, and the two public ISRG roots. It does not copy `wifi.json` or `reader.json`. Host checks are `tests/fw/`.

The reader is a Pico 2 W on a 1S LiPo through the LiPo Amigo Pro. The MAX17048 is on I2C0, GP4 SDA, GP5 SCL, address 0x36.

### Display

Waveshare 7.5in V2, 800x480, 1-bit. Partial refresh needs a panel sold after 2023-10-24. The bench confirmed that.

Measured on the Pico 2 W ([bench.md](bench.md)): a full BUSY is about 2.6 s, a partial BUSY is about 0.4 s. The controller stays awake between turns while the cover is open. Closing the cover sends deep sleep, waits until BUSY is idle, drives CLK, DIN, DC, CS, and RST low, then drives GP1 high. GP1 is EPD_PWR, active low. The next paint turns it low, waits 50 ms, and does a full init and a full refresh before any partial. A full refresh that follows partials calls `init()` first. Without that `init()` the next full is not a full refresh.

List screens are drawn portrait 480x800 and turned into the panel in one pass (renderer default: `ROTATE_90` then 180, which is `ROTATE_270`) with a viper loop. Stored pages are not rotated.

### Pages

A PC renders EPUB or text to EPBK v0. See [FORMAT.md](FORMAT.md). The Pico does no layout. It reads one compressed page with `readinto` and decodes PackBits with the viper loop from `bench/pico/02_sd_stream.py`. On the bench that was about 60 ms to read and about 20 ms to decode. A partial BUSY then takes about 440 ms.

### Storage

Books live in `/books/`, one file per body size: `<title>.s<px>.epbk`. The title list is one row per title. Menu opens the sizes, and menu on a size opens that file. A file that does not start with `EPBK`, and a name without the size suffix, is skipped. `/sd/config.json` may set `full_every` (default 10). Settings, Refresh is the one writer, and it changes only that key. The buttons offer 1 through 99.

`/profiles/<name>.json` maps `book_id` to `offset`, `size_px`, and `last_read`. `offset` is `start_char` of the page last shown. `last_read` is the unix time when that page was saved, or 0 when the clock is not set. Sync books posts these files to the gateway. A page turned while the clock was unset is posted with the time the clock was set, so it beats an older place, and a later read on another reader still wins. For each book the newer `last_read` wins, and a tie keeps the copy the gateway already stored. The reader writes that merged copy back. An empty profile directory becomes `default.json`. With one profile, the next power cycle opens the last book at the saved page index. `offset` is the fallback and the size-change key. With two or more, boot shows profile boxes like the book shelf, and menu enters that profile. One profile skips the boxes. Sync books saves each picture beside the profile as the 184x276 cover bitmap. The daily post does not. The reader removes a picture only when the gateway has none. A failed conversion leaves the picture already on the card. A removed profile loses that picture too. The gateway page can change a profile's name, replace its picture, or remove that picture. A rename keeps the reading places and the picture under the new name. Progress posted under the old name still lands on that profile. Sync books moves the reader's places and picture to the new name, including a change of letter case, and when that profile is active it switches to the new name and keeps the place. The daily post does not apply a rename. A deleted profile is still removed.

`/sd/state.json` is the active profile name. The reader writes it when that name changes. Opening a size uses `page_for_char` on the saved offset. A book the profile does not mention opens at page 0. An old file that still has `book` and `page` is copied once into `default`. A missing profile is empty. A bad profile prints `profile ignored`. A bad `state.json` prints `state ignored`.

### Input

Prev GP14, next GP15, menu GP20, back GP21. Internal pull-ups, the other lead to ground. Level 0 is pressed.

Reed GP7 is the cover. Level 0 is closed. While it is closed, the panel is put to sleep and the Pico calls `machine.lightsleep` with a timeout of up to one hour, from `bench/pico/03_buttons_sleep.py` and `05_reed.py`. A button or an open cover wakes it. The IRQ name alone is not a press. The wake paint is one full refresh of the frame that should be showing. Opening the cover redraws the current screen and does not write `state.json`. A button wake draws that press, also as a full refresh. A timeout draws nothing and waits again.

USB-present GP6 is an input with no pull. High means USB is present, and the reader polls instead of calling lightsleep. A timed sleep returns at once while USB is attached, so that current is not the sleep current. The book loop has no radio. While the cover is open the only wait is `time.sleep_ms(20)`.

### Battery

Every paint stamps the MAX17048 charge at the portrait top right. A joined station adds a small arc mark just left of that number. While the setup access point is up, that spot is a ring instead. The book still does not join or start a radio. The number is the integer percent from the SOC register, on the same scale as [bench/pico/04_gauge.py](../bench/pico/04_gauge.py). If the gauge is missing, the percent is left blank. GP25 and GP29 belong to the radio, so the page does not read VSYS. An open page also stamps the title, without the size suffix, at the top left. The labels are part of the same refresh. Nothing stores or uploads the reading.

### Onboard

When `/sd/wifi.json` or `/sd/config.json` has an `ssid` and a `password`, boot leaves the radio off and opens the book. The gateway is not contacted. Sync books and Check for updates turn the station on for that step and turn it off again when the step finishes. The corner stays blank while the radio is off. Sync books and Check for updates still use their own screens. A failed join does not open the setup access point.

A card with neither waits before the radio starts, so USB stays up. Home opens the `pi-reader` setup network and shows the session password and `http://192.168.4.1`. Menu on that screen opens the book and leaves the radio off. The phone submits the home network, the gateway URL, and a pairing code. A successful join writes `wifi.json` with `joined` set. It does not set the clock and it does not post `/pair`. `wifi.json` and `reader.json` stay on the card. USB flash does not copy them.

The reading place and the card go up once a day after the cover has stayed closed, before the reader sleeps. A failed post tries again the next time the cover closes. Opening the cover redraws the page and does not post. If the cover opens during that post, the reader redraws and the buttons work. The radio is off before sleep. Book downloads stay on Sync books. There is no automatic update check.

### Home menu

House opens the top list. With one profile the rows are Continue reading, Settings, and Books. The highlight starts on Continue reading. Continue opens the last book at the saved page. When there is no book to open, that row is greyed out and three bars does nothing. Settings opens the settings list. Books is the title list, then sizes. With more than one profile, house opens the profile boxes, and menu on a box opens Continue reading, Settings, and Books for that profile. A picture fills the box. A profile with none shows the first letter of its name, and the name under the box. One profile skips the boxes and opens this menu.

Next and prev move the highlight and stop at the ends. The three bars confirm. House does not step up one folder. From a page, a size list, a title list, or Settings it returns to this top list. With one profile, boot still opens the last page. With no saved page, boot shows the titles. This list appears when house is pressed.

Settings rows, in order:

| Row | Confirm |
| --- | --- |
| Refresh | Next and prev change how many partial page turns run before a full refresh. The range is 1 through 99. Three bars save that number as `full_every`. A value under 1 is rejected. Other keys in `config.json` stay as they are. |
| Wi-Fi | Shows saved or not set. The radio is off on this screen. Confirm starts the existing setup screen. The setup network still starts only after house is pressed there. |
| Storage | Free space, then one row per book. Menu on a book asks to delete it. Home deletes that file and drops its book id from every profile. Menu keeps it. |
| Sync books | One manual sync. The station turns on for this step and turns off when it finishes. The reader posts its profiles and the card first. The gateway keeps the newer `last_read` for each book, stores the card, and the reply sets the clock. The panel names the file and fills a bar while the bytes arrive. A failed join stays on the panel and does not open the setup network. The gateway being down fails the sync only. Missing books are written under `/books/`. |
| Check for updates | One manual check. The station turns on for this step and turns off when it finishes. The corner shows Wi-Fi once the station is up, including while the files copy. NTP runs first. If NTP fails, that check is skipped. A stored pairing code is redeemed when the reader has no key. A newer version is installed as a trial when each file hash matches. Close the cover once. Three boots without that sleep restore the previous files. |

## Later

### 8. Field update

Wi-Fi is the field update path once the case is closed. USB flash stays the open-case path and still copies no credentials. The gateway in this repo is that update service. It also serves books.

The check runs only when Settings, Check for updates is confirmed. It does not run on boot and it does not run on a timer. A newer version is installed as a trial when each file hash matches. The corner shows Wi-Fi once the station is up, including while the files copy. `boot.py` commits that trial when `/sd/slept` exists, and restores the previous files when three boots do not write it. These rules stay:

- TLS, two roots (ISRG Root X1, then ISRG Root X2). Verification is never turned off. NTP runs before the handshake. If NTP fails, that update is skipped.
- The check signs its request. The gateway rejects an unsigned call. A newer version is installed when each file hash matches.
- A normal manifest cannot replace the protected files: `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, and the two root PEMs. Replacing those takes `publish --core`. `reader.json` and `wifi.json` are never published.
- A new image is a trial. If it does not reach a good sleep within 3 boots, the previous image is restored.

The gateway listen port stays 10443. Set `GATEWAY_PORT` in `gateway/deploy/.env`. The name is `your-gateway.example`.

### 9. Book sync

This is the Sync books row above. The gateway stores books as `<title>.s<px>.epbk` under the publish directory `books/`. `python -m gateway books add FILE --size 17` converts a text file, an EPUB, or a PDF and writes that name. A PDF must contain a text layer. A scan of pages is not redrawn. `GET /books` and `GET /books/<name>.epbk` require the user code in `X-Code`. `POST /progress` uses that same code. The body is `{"profiles": {name: {book_id: place}}}`. The reply is `{"time": unix, "profiles": merged}`. A renamed profile also sends `renamed`, mapping each old name to the current one. Sync books moves the local profile. The daily post leaves the old name in place until then. A file already on the card is left as it is. The body is written to the card as it arrives.
Status: v1 for the base build. Bench numbers still open are marked TBD.

## 1. Principles
- Every wake is a fresh boot. All state lives on the SD card and is written before sleep. Nothing important lives in RAM.
- The Pico does no layout. Pages are pre-rendered 1-bit bitmaps.
- Subtract first: no on-device EPUB, no keep-awake mode, no touch, no grey levels.

## 2. Platform
- Reader: Raspberry Pi Pico 2 W, MicroPython, runs directly off a protected 1S LiPo (no boost).
- Power: cell > MAX17048 gauge > LiPo Amigo Pro (USB-C charging only).
- Bench only: Pi Zero 2 W for HAT tests.
- Runtime target: about 3 weeks at 5 mA average (TBD from bench sleep current).

## 3. Pins
| Function | Bus | Pins |
|---|---|---|
| Panel | spi1 | CLK GP10, MOSI GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 |
| SD | spi0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Gauge | I2C0 | SDA GP4, SCL GP5, addr 0x36, INT GP22 (reserved) |
| Buttons | GPIO | prev GP14, next GP15, menu GP20, back GP21 (pull-up, to GND) |
| Cover | GPIO | reed switch GP7 (pull-up, closed = sleep) |
| USB present | GPIO | GP6, Amigo 5 V in via 100k/100k divider, wake on rising edge |

## 4. Display and refresh policy
- Waveshare 7.5in V2, 800x480, 1-bit, used in portrait at 480x800, spine on the right.
- Left-hand mode: rotate 180 degrees (read the buffer reversed) and swap prev and next. Menu setting.
- Panel deep sleeps between turns, so its RAM is lost. On wake: send old frame, send new frame, partial refresh.
- Full refresh every N partial refreshes (N TBD from bench ghosting count; default 10), plus always on: book open, menu exit, size change, wake from cover open.
- The partial counter lives in `/state.json`.
- 1-bit only: partial refresh works only in black and white. images are dithered on the PC. possible later: an optional 4-grey page type for covers and image pages only, drawn with a full refresh (header version bump). text pages stay 1-bit.

## 5. Book format (`.epbk`)
- Rendered on the PC (later the gateway) from DRM-free EPUB. Recipes use the same path.
- One file per size: `<slug>.s<size>.epbk`, 3 sizes per book, about 12 MB each.
- Layout: header (magic, version, book-id hash, page count, size, render params, renderer version, title, author), page table (per page: file offset, length, start character offset), then independently RLE-compressed pages (1 = black). Rows decode straight to SPI, about 1 KB RAM.
- Page 0 of each file is a cover page used by the library view.
- Position is a character offset, so changing size lands on the same sentence (binary search in the page table).
- Full byte layout: see `FORMAT.md`.

## 6. SD layout
```
/books/<slug>.s<size>.epbk     shared by all profiles
/profiles/<name>.json          per person: {book_id: {offset, size, last_read}}
/state.json                    device state (see 7)
/settings.json                 left-hand mode, refresh N, wifi creds ref, device id
/update/                       offline update drop (see 9)
/log.txt                       ring log, capped
```
Writes go to `<file>.tmp` then rename, so a brownout never leaves a half-written file.

## 7. App state machine
States: READING, MENU, LIBRARY, SLEEPING.
```
/state.json = {state, profile, book_id, size, offset, menu_cursor, partials_since_full}
```
Boot loop:
1. Read wake reason (button pin, reed, timer, power-on).
2. Load `/state.json`.
3. Map wake reason + state to an action (next page, open menu, sync, redraw).
4. Render the result, write state, sleep.

| State | prev / next | menu | back | hold back + menu |
|---|---|---|---|---|
| READING | page -/+ | open MENU | open LIBRARY | sync |
| MENU | move | select | READING | sync |
| LIBRARY | move | open book | READING | sync |

Cover closed from any state: write state, sleep (SLEEPING). Cover open: redraw current page with a full refresh.

Menu: continue, library (recent, title, author), switch profile, font size, left-hand mode, battery, sync now, about.

## 8. Modules
Pico app (`app/`):
- `main.py`: boot, `/next` swap and rollback, wake reason, dispatch.
- `state.py`: state machine and `/state.json`.
- `book.py`: `.epbk` header, page table, offset <-> page.
- `panel.py`: driver, partial/full policy, rotation.
- `input.py`: buttons, reed, holds and combos.
- `library.py`: `/books` index and profiles.
- `gauge.py`: battery % and voltage.
- `ui.py`: menu and library pages, drawn on device with one small bitmap font (the only on-device text).
- `sync.py`: stub in v1.
- `hal/`: thin pin and bus layer, with a desktop fake so the app runs in a simulator.

PC side (`tools/`):
- `render/`: EPUB to `.epbk` at 3 sizes plus cover page.
- `sim/`: runs `app/` on a desktop against a fake SD folder and a PNG or window as the panel. Every milestone is tested here before the Pico.

## 9. Boot, update and rollback
- App files live in `/app` on Pico flash. A sync can stage a new set in `/next` with a manifest (version, file hashes).
- On boot: if `/next` is complete and its hashes match, move `/app` to `/prev`, `/next` to `/app`, and set `boot_trial=1`.
- If the new app reaches its first successful sleep, clear `boot_trial`. If the Pico boots again with `boot_trial` still set, restore `/prev` and log it.
- Offline fallback: if the SD has `/update/` with a valid manifest, copy it to `/next` and follow the same path.
- Core MicroPython: back off, USB plus BOOTSEL, or the SWD header.

### 9a. Gateway updates (OTA)
- `tools/publish.py` packs `app/` into a release on the gateway: manifest = {version, channel, min_core, files: [{path, sha256, size}]}.
- Channels: `dev` and `stable`, chosen in `/settings.json`.
- Manifest signed with HMAC-SHA256 using a per-reader key kept on the reader SD and the gateway only, never in the repo.
- Triggers: USB plugged in (GP6 wake), menu "check for updates", or any sync.
- Flow: fetch manifest. If newer and the signature is valid, download each file into `/next`, verify its hash, write the manifest last. Any mismatch: discard, install nothing.
- Then show "update <v> ready, install?". Next installs, back skips. Never install without a button press.
- Install: reboot, then the normal swap, trial and rollback (section 9).
- Dev loop: `tools/publish.py --channel dev` bumps the version and publishes; one plug-in or menu tap pulls it.
- Next sync reports {device id, version, result: installed | rolled_back | failed} to the gateway log.
- Bench: USB plus `mpremote` stays the fast path while the back is off.

## 10. Sync (v2, stubbed in v1)
- Wi-Fi off by default. Triggers: hold back + menu, menu "sync now", optional daily timer wake, optionally when charging starts.
- Gateway: small service on a Pi on the home LAN. Holds the master books and profiles and runs the renderer.
- Sequence: connect, get time, upload profiles + battery, download merged profiles, download queued books at each profile's size, download a staged app update if any, disconnect.
- Merge: per book per profile, newest `last_read` wins.
- Gateway alerts when battery is below about 20%.
- Gateway address and credentials live in `/settings.json` on the SD, never in the repo.

## 11. Milestones
1. Read one book end to end in the simulator, then on the Pico: render, open, next and prev, position survives sleep.
2. Menu, library with covers, size switch by offset, left-hand mode, cover sleep and wake.
3. Minimal gateway (clock + updates) and the update path: `/next`, rollback, SD `/update`, OTA with confirm.
4. Profiles.
5. Full sync (profiles and books).
6. Battery UI and low-battery alert.

## 12. Open (TBD from bench)
- Partial refresh support on this panel.
- Full refresh interval N.
- Press-to-page time (target under 1 s).
- Sleep current at the cell (sets runtime).
- Wi-Fi connect and transfer time (sets sync cost).

## 13. Later roadmap
- Central management app on the gateway: authenticated web UI for library, profiles, reader fleet (versions, battery, update results) and releases. Reuse patterns from PiHerder.
