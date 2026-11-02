# Pi Reader architecture (v1, base build)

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
