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
| `app/sync.py` | Join a saved network and fetch one signed update |
| `app/update.py` | Manifest HMAC, stage `/next`, install, report |
| `app/boot.py` | Trial rollback, auto setup, setup chord, good sleep |
| `app/setup_ap.py` | Setup AP, portal, WIFI QR |
| `app/tlsclient.py` | HTTPS, two roots, NTP, hostname check |
| `app/qr.py` | WIFI QR for the setup screen |

Host checks are `tests/fw/`. `tools/fake_sd/` builds a card folder and runs
`app/` on CPython. The simulator writes the panel frame as a PNG.

## Pins

| Function | Pins |
| --- | --- |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 |
| microSD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Buttons to GND, internal pull-ups | prev GP14, next GP26, menu GP20, back GP21 |
| Reed (cover) to GND, internal pull-up | GP7 |
| USB present | GP6 input, no pull. 100k/100k divider off USB 5V. High means USB is present |
| MAX17048 I2C0, address 0x36 | SDA GP4, SCL GP5 |
| VSYS fallback | ADC3 is VSYS/3 |

EPBK pages are 1 = black. A full refresh writes the inverse to command 0x10
and the stored bytes to command 0x13. A partial refresh writes command 0x13
only, each byte inverted (Waveshare Python `display_Partial` sends `~getbuffer`).

## Reed

The cover reed is GP7, the other lead to GND, internal pull-up. A change on
that pin wakes the Pico, same as the four buttons. GP6 (USB present) is the
other edge wake: no pull, high when the USB 5V divider is up. Cover closed sleeps.
On MicroPython 1.29 for rp2, `machine.lightsleep(ms)` is `__wfi()` plus a timer
(`ports/rp2/modmachine.c`). With USB mounted that wait returns immediately, and
the firmware polls every 50 ms. With USB unplugged, `lightsleep()` with no
arguments is `xosc_dormant()`. `app/dormant.py` enables `DORMANT_WAKE_INTE` for
the reed and the buttons before that call, which is the register write the
port leaves to the caller. `deepsleep()` resets afterwards, so the reader uses
`lightsleep()`. The dormant path has no timer: `sleep_ms` applies to the USB
and poll paths. Pad pull-ups stay on. The CYW43 is not powered down.
Opening the cover shows the book again. Hold back and menu together calls
the sync stub.

State is saved before sleep. The next wake is a new step: it reads
`/state.json` and the profile, then handles one press. The character offset
in the profile is the reading position.

## Field update (Wi-Fi only)

The closed case has no SD slot and no USB. There is no left-wall card slot and no SD `/update` drop. Wi-Fi is the only field update path. `tools/flash.sh` is the bench path, with the case open: it prints the BOOTSEL and UF2 steps, then copies changed app files with `mpremote`. It also copies `bench/pico/sdcard.py` to `:sdcard.py` and the CA PEMs to `:ca/` (the same paths `tlsclient.ca_paths` reads). It does not copy `reader.json`, `wifi.json`, or key files. No credentials are baked in at flash time.

The reader keeps its networks, gateway URL, and HMAC key in `reader.json` on flash. That file is protected. So are `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, and the two CA PEMs. A normal manifest that names one of those paths is refused. `publish --core` may include the code and the CA PEMs. It still will not include `reader.json` or `wifi.json`.

### Setup

The first boot opens the portal with no button chord when `reader.json` is missing or has no network or gateway. Hold menu and back to re-open setup and recovery, or choose Setup in the menu. One session starts the access point and draws the panel. The AP is named `pireader-` plus the last four hex digits of the MAC, with a new WPA2 password each time, at `192.168.4.1`. The e-ink shows the SSID, the password, `http://192.168.4.1/`, and a WIFI QR (`WIFI:T:WPA;S:...;P:...;;`). The HTML form links to that same URL. One client. The portal closes on save. After 5 minutes idle, or at 10 minutes, a configured reader closes. If it times out while still unconfigured, it redraws the QR and does not sleep blank.

A successful save leaves setup and runs one sync with no chord. The screen shows `READY`, or the cert, NTP, or gateway error. An empty library shows `ready, no books` instead of a blank sleep.

The form takes up to three networks, an `https://` gateway URL, a pairing code, or a raw key. A blank field keeps the stored value. Saved secrets render as `set` and are not echoed. Save tries the networks in order, then the gateway. A failure leaves the previous config file untouched. The gateway URL must be `https://`. The reader splits host and port (default listen port on the gateway is 8443; set `GATEWAY_PORT` in `gateway/deploy/.env`) and checks the certificate hostname against the host only.

The same form can paste or upload one root PEM. It must be a single certificate (`BEGIN CERTIFICATE` through `END CERTIFICATE`, base64, at most 4 KB). A second certificate or a private key is rejected. A blank root field keeps the current roots. "Reset to Let's Encrypt" clears the override and verifies with the bundled ISRG Root X1 and X2 files again. The new roots are used for the save-time gateway check. If that check fails, the previous `reader.json` is left as it was, including the previous roots. There is no way to turn verification off.

Custom roots are stored in `reader.json` on flash (at most two), in the same atomic write as the rest of that file. They are not written to the SD card. A normal update does not replace `reader.json` or `ca/override-1.pem` and `ca/override-2.pem`. When the override is set, `tlsclient.ca_paths` uses it instead of the ISRG files. The e-ink screen and the setup page show `sha256:` plus the first 16 hex digits of the active custom root, or `let's encrypt default` when the override is clear. Compare that fingerprint with the root you meant to trust before you save.

The gateway must serve `fullchain.pem`: the leaf certificate and the intermediates, not the leaf alone. The reader only has the root, so a leaf with no chain will fail verification.

`python3 tools/publish.py pair` (or `docker compose run --rm gateway pair`) prints a one-time code that expires in 10 minutes. The reader posts it to `/pair` and stores the returned key. An expired or reused code is rejected.

### Sync and trial

Hold back and menu while reading to sync. The LED blinks during that network work, not while turning a page. The reader sets the clock from NTP before TLS. If NTP fails, it skips the update and tries again on the next sync. It tries each of the two roots (ISRG Root X1, then ISRG Root X2, unless the files were swapped) and never turns verification off. It logs `gc.mem_free()` before and after the handshake. A bad certificate or a hostname mismatch shows `cert verify failed` and does not install. Manifest fetch and the version report are HMAC-signed. The gateway rejects unsigned calls. If the gateway is down, reading continues and the next sync tries again.

A good manifest is staged under `/sd/next` and `READY` is written last. Menu installs, back skips. Install copies the live files to `/sd/prev`, copies `/next` into place, and sets a trial. If that app does not reach a good sleep within `trial_limit` boots (default 3), `boot.py` restores `/prev`. From the portal, "Install last good build" fetches the published build without running the broken app.

A `/sd/next/main.py` with no `READY` file is still the older bench swap: copy to `/prev`, swap, and roll back if the `attempt` flag is still set on the next boot.

## Gate

From an empty reader the portal opens by itself. Save a network and an `https://gateway.example:8443` URL with a pairing code. The next step syncs once and stages the published update. An empty library still paints `ready, no books`. The simulator covers that in `tests/fw/test_gate.py`.

## MicroPython core

The MicroPython runtime is not updated from the card or from a normal release. Flash a new UF2 over USB with the case open (hold BOOTSEL), or use the SWD header. A core release is staged and hash-checked like any other release, and it still needs the separate `--core` flag.
