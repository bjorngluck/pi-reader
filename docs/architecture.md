# Pi Reader architecture

## Platform
- Reader: Raspberry Pi Pico 2 W, runs directly off a 1S LiPo (TP4056 charger, no boost).
- Bench: `mpremote run` of `bench/pico/01_panel.py` through `04_gauge.py` on that Pico. `bench/bench_refresh.py` is legacy.
- Why: the CPU sleeps between pages with timed `lightsleep`, not deep sleep. While the cover is closed it wakes every `sleep_poll_s` (default 5 s) and checks the reed and the buttons. A larger Pi-class board gets about 12 to 16 h on 10.4 Wh. The Pico lasts weeks to months (about 3 weeks at 5 mA average, about 4 months at 1 mA).
- Cost: pages are pre-rendered on a PC or gateway. The Pico does no layout.

## Display
- Waveshare 7.5in V2, 800x480, 1-bit. Full refresh about 5 s, partial about 0.3 s.
- Partial refresh needs a panel sold after 2023-10-24. Bench gate 1 confirms it.
- Panel deep sleeps between turns (RAM is lost), so on wake: re-send old frame, send new frame, partial refresh.
- Periodic full refresh clears ghosting. Interval set from bench results.

## Book pipeline
- DRM-free EPUB (txt for tests) to pages on the PC. Deterministic re-render.
- Format: see FORMAT.md. Header (magic, version, book-id hash, page count, render params, renderer version), page table, independently RLE-compressed pages, rows streamed to SPI (about 1 KB RAM).
- Page table stores each page's start character offset.
- Each book is rendered at 3 sizes, one file per size: `title.s17.epbk`. About 12 MB per size, about 36 MB per book. A 16 GB card holds about 400 books.

## Storage (FAT32 microSD)
- `/books/` each book once, all sizes, shared by all profiles.
- `/profiles/<name>.json` per person: for each book-id, character offset, size, last-read time.
- Position is a character offset, so a size change lands on the same sentence.

## Input
- 4 buttons, all wake the Pico: prev (GP14), next (GP26), menu (GP20), back (GP21). Internal pull-ups, to GND.
- Cover reed on GP7, to GND, internal pull-up. A change wakes the Pico.
- In menus: prev/next move, menu selects, back goes back. Hold back + menu: sync now.
- Wake opens the last profile and book.
- Menu: continue, library (sort by recent, title, author), switch profile, font size, sync now (v2).

## Sync (v2, after bench Wi-Fi timing)
- Wi-Fi is off by default.
- Triggers: "sync now" in the menu, plus an optional daily timer wake (for example 03:00) that syncs and sleeps again.
- Gateway: the PC renderer as a small service on a Pi on the home LAN. Holds the master copy of books and profiles.
- Down: list of books, download queued books at the profile's size only (about 12 MB).
- Two-way profiles: merge per book per profile, newest last-read time wins. The Pico sets its clock from the gateway on every sync.
- Multiple readers: each reader has a device id. Profiles roam, so anyone can continue on any reader.
- Battery: MAX17048 gauge on I2C (GP4 SDA, GP5 SCL, addr 0x36). Each sync uploads device id, charge %, voltage; gateway alerts below about 20%. Footer shows battery %.
- Power estimate (unmeasured): state-only sync under 1 mAh per day; a new book about 1 to 2 mAh.

## Updates

The closed case has no SD slot on the left wall and no USB. There is no `/update` folder on the card. Wi-Fi is the only field update path. USB flash is the bench, with the case open, and it copies no credentials.

Protected core (a normal manifest cannot replace these): `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, and the two root PEMs `ca/isrg-root-x1.pem` and `ca/isrg-root-x2.pem` (ISRG Root X1 and ISRG Root X2). A core release is staged and hash-checked like the rest, and it requires `publish --core`.

The first boot reads the book offline when `reader.json` is missing or has no network or gateway. Hold menu and back to open setup and recovery. Setup is an access point (`pireader-` plus the last four MAC digits, a new WPA2 password each time, address `192.168.4.1`) or a menu item. One session owns the AP and the screen. The panel shows the SSID, the password, `http://192.168.4.1/`, and a WIFI QR. One client. It closes on save. After 5 minutes idle, or at 10 minutes, a reader that is already configured closes. A reader that is still unconfigured redraws the QR and stays up, so the panel does not sleep blank. The form keeps a blank field's previous value, shows saved secrets as `set`, and accepts a pairing code or a raw key. The gateway URL must be `https://`. A successful save leaves setup and runs one sync with no chord. The screen then shows `READY`, or the cert, NTP, or gateway error. An empty library shows `ready, no books` instead of a blank sleep.

The gateway listens on TLS, default port 8443, name `gateway.example`. Set `GATEWAY_PORT` in `gateway/deploy/.env` (Compose substitution only). The certificate is supplied from outside (a wildcard dropped into `/certs`). The reader checks the hostname without the port, tries each of the two roots, and does not disable verification. NTP runs before the handshake. If it fails, that sync is skipped. HMAC signs manifest fetches and reports. Unsigned gateway calls are rejected. A new app is a trial: if it does not reach a good sleep within N boots (default 3), boot restores `/prev`.

The gate, from an empty reader: set up through the portal, then install one update. See `docs/firmware-notes.md` and `tests/fw/test_gate.py`.

## Build order
1. Pico bench: `mpremote run bench/pico/01_panel.py` through `04_gauge.py` on the reader (partial refresh, SD, sleep, gauge).
2. Pico 2 W + panel on spi1, one page from flash.
3. SD on spi0, stream a page from a real book file, time decode plus SPI.
4. Buttons, timed lightsleep and wake, old-frame re-send then partial.
5. Battery: TP4056, battery sense on VSYS/3.
6. Library, profiles, font sizes (v1).
7. Wi-Fi timing, then gateway and sync (v2).
