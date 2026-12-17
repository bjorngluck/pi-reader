[docs/FIRMWARE_SPEC.md](FIRMWARE_SPEC.md) is binding for firmware and for OTA. Where this file and the spec disagree, the spec wins.

Coding agents read this file before any change.

The stage order lives in `docs/architecture.md`. This file is the contract for the image that is flashed now.

## Never touch without Bjorn's explicit go

- epd.py panel sequences (gate-locked)
- safe boot layer hashes (boot.py, update.py, guard.py, gate-locked)
- setup page form and save logic
- OTA path (update.py, publish)
- EDGE_MS 80
- COVER_HOLD_MS and _cover_held
- 180 degree orientation
- full_every and idle_min from /sd/config.json
- no boot or permanent page buffers
- MicroPython-safe imports
- never import main

## Reverted

Anything this file records as reverted must never be reintroduced.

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
| EPD power | GP1, EPD_PWR, active high. High is on. Measured 12 Dec 2026 |
| SD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Gauge I2C0 | address 0x36, SDA GP4, SCL GP5 |

Next is GP15, physical pin 20. The other lead goes to ground.

SPI(1) defaults MISO to GP8, which is panel DC. The panel driver builds SPI with `miso=None`, then creates the DC pin.

The reader uses previous, next, menu, home, the reed, USB-present, the gauge, the panel, and the SD card.

## Flash

`./flash.sh` copies 13 files and then resets. It removes nothing. It does not write `version.py`. Publish this same tree to the gateway before flashing, so the card and the gateway carry the same files.

| Repo file | On the device |
| --- | --- |
| `firmware/boot.py` | `:boot.py` |
| `firmware/guard.py` | `:guard.py` |
| `firmware/setup_ap.py` | `:setup_ap.py` |
| `firmware/tlsclient.py` | `:tlsclient.py` |
| `firmware/update.py` | `:update.py` |
| `firmware/certs/isrgrootx1.pem` | `:isrgrootx1.pem` |
| `firmware/certs/isrgrootx2.pem` | `:isrgrootx2.pem` |
| `firmware/epd.py` | `:epd.py` |
| `firmware/sdcard.py` | `:sdcard.py` |
| `firmware/link.py` | `:link.py` |
| `firmware/home.py` | `:home.py` |
| `firmware/log.py` | `:log.py` |
| `firmware/main.py` | `:main.py` |

`firmware/epd.py` is this tree, not a copy of `bench/pico/epd75.py` at `8755baa`. `firmware/sdcard.py` is `bench/pico/sdcard.py` at `7452ff6`, unchanged. `mpremote reset` runs last. Every `mpremote` call uses stdin from `/dev/null`. Bench scripts are not copied. `wifi.json` and `reader.json` are not copied.

firmware restored to 4321a92 on 13 Dec 2026. 84a658a to 24df28d parked on park/2026-12-13, not known-good.

A new firmware tree is also served from the gateway. Publish it with `tools/publish.py --src firmware --dest gateway/deploy/local/releases --key gateway/deploy/local/code`. That writes `files/` and `manifest.json`. Publish counts up from the last published manifest by itself, `--version` is an optional override, and the reader only installs a higher number. Every publish is a full release with the core files. The root certs land at the flash root. check reads /manifest.json; confirm writes /update.json on flash and resets; boot.py runs update.boot before the reader loads, downloads each file to name.new with tls_save, checks sha256, and renames that complete file onto the live name, version.py last. The live name is not removed first, so a power cut leaves the old or the new complete file, never a missing or partial one. boot.py, update.py, and guard.py are never missing. A cut install finishes on the next boot with no .new or .tmp left, and version.py is still written last. A failure before those renames deletes the .new files and the flag, shows one line and resets into the old firmware. No stash, no reserved buffers, no SD staging. update.py is core, so this change ships by ./flash.sh or a publish. `wifi.json` and `reader.json` are never published. The publisher's protected list must match firmware/update.py CORE and NEVER by base name. `--core` is accepted and changes nothing. `/files/` serves `.py` and `.pem` without a signature because the signed manifest hashes each file. A git push does not update the gateway. On the gateway host, run `tools/setup_gate.sh` once, then `tools/gate.py` before `tools/publish.py`.

## Memory and allowlists

HEAP_BYTES: 457076

That is the rp2 heap. The gate passes it to the MicroPython v1.29.0 unix port as `-X heapsize` for the upgrade sim. A device report still has to confirm the number.

BOOT_HEAP: 380000

The boot step uses this heap, below HEAP_BYTES. It runs `boot.py`, then the guard and setup, then loads `main.py` from source as `__main__`. A single compile of the whole file on the 64-bit port keeps that parse tree live, and the free memory beside it is split into pieces too small for the two page buffers. The step compiles each top-level statement, releases that statement's tree, and then compiles the next, so the free memory stays one run. No block is reserved and no other gap is plugged. The open book starts on its raw page. The following presses open the shelf, so the raw page and the shelf covers are both read. Profile pictures are real bitmaps, and the profile boxes read them. A saved network must not import the reader a second time. That second copy is what left the panel blank. 368000 already fails the raw page on the 64-bit port for a build that draws on the device. 392000 already lets the second copy draw the profile boxes on the 32-bit port. 380000 sits between those two results, on both ports, from a long directory or a short one.

Buffer names: _stash

`_stash` is the tlsclient save stash (0.032 MB). The panel buffer (`main.PAGE`, 0.048 MB) and the portrait scratch (0.048 MB) are the other two allowed permanent buffers when a module global holds them. No other permanent buffer of 0.004 MB or more is allowed.

Import allowlist: json, os, sys, io, gc, time, machine, network, socket, ssl, select, hashlib, binascii, struct, framebuf, micropython, errno, random, math, _thread, rp2, ntptime, __main__

Other firmware modules may import each other. `hashlib` is sha256 only: `digest()` then `binascii.hexlify`. `hexdigest` is forbidden. `hmac` is forbidden. `traceback` is allowed only as a host fallback: inside `try/except ImportError`, or in a block that checks `sys.print_exception` before the import.

## boot.py

`firmware/boot.py` runs first. It calls `guard.boot()` before setup. That hook counts a boot only when the card is already mounted, reads Menu and Home without acting, and does not draw. `guard.py` does not import the reader. When `/sd/wifi.json` or `/sd/config.json` already has an `ssid` and a `password`, boot leaves the radio off and opens the book. The card is mounted and those files are read without importing the reader, so the reader is loaded once when the port starts it. The gateway is not contacted. Sync books and Check for updates turn the station on for that step and turn it off again when the step finishes. The corner stays blank while the radio is off. A failed join does not open the setup access point. A card with neither waits before the radio starts, so USB stays up. Home opens the `pi-reader` setup network and shows the session password and `http://192.168.4.1` on the panel. Menu opens the book and leaves the radio off. `./flash.sh` copies the 13 files listed under Flash. It does not copy `wifi.json` or `reader.json`. The station join sets pm=0xa11140 (no power save), and book downloads use readinto into a 32 KB stash. No permanent buffer over 4 KB is kept outside that save stash. The 32 KB stash is never reserved at boot. update.prepare() frees buffers, collects, then reserves it. Sync books and Check for updates call prepare and tlsclient.drop() in finally. Reading never runs with the stash held. Setup screens never import main.

## Safe boot layer

`firmware/boot.py`, `firmware/update.py`, and `firmware/guard.py` are the safe boot layer. `tools/safe_lock.json` stores their sha256 hashes. The gate compares those hashes and never rewrites the lock. A change fails the gate unless the lock is updated on purpose. The layer does not import `main`, `home`, or the other reader modules, so a broken reader build cannot stop it. `update.boot` renames a checked `name.new` onto the live file and does not remove that file first. A power cut leaves the old or the new complete copy, and `boot.py`, `update.py`, and `guard.py` are never missing. The next boot finishes the install, drops any `.new` or `.tmp` file, and writes `version.py` last. `guard.boot()` is the boot hook. `guard.note` counts boots, `guard.held` reads Menu and Home, `guard.revert` is the later restore hook, and `guard.line` draws one line with its own panel init. That draw keeps no 48000-byte buffer. A normal boot does not draw and does not let the hook raise. The gate also boots the tree under unix MicroPython at BOOT_HEAP, below HEAP_BYTES: `boot.py`, then the guard and setup, then `main.py` from source as `__main__`. It fails unless the open book reads its raw page and the shelf covers, and unless two profiles read their pictures and the shelf covers. A skipped boot step, or a missing MicroPython binary, fails the gate.

## Config

Config never in code, defaults only; config lives in `/sd/config.json`, later editable from the reader menu.

| Key | Default | Meaning |
| --- | --- | --- |
| `full_every` | 10 | Full refresh after this many partial page turns |
| `sleep_poll_s` | 5 | Seconds of each cover-closed lightsleep on battery. Clamp 1 to 60 |

A missing file, a missing key, bad JSON, or a value under 1 uses the default and prints one line to USB. Unknown keys are ignored. The reader writes this file only from Settings, Refresh, and only changes `full_every`. Other keys stay. The buttons offer 1 through 99. `sleep_poll_s` is not that print: a missing or bad value is 5, and a number is clamped from 1 to 60. Timed lightsleep on rp2 cannot wake on GPIO. Cover-closed sleep is a `sleep_poll_s` loop checking levels.

## Event log

The reader appends one line to `/sd/log.txt` after the draw for that press. Each line has `ticks_ms` and, when the clock is set, the wall time. Events are boot (firmware version and reset cause), an accepted button, a page change (book, from page, to page, the partial or full that was drawn), a failed draw (partial or full, the error, and how long it waited), cover close, cover open, sleep, wake, a card retry, and an uncaught exception (type, message, then traceback when that formatting works). The line is written after the draw, never before it. A card error while logging is ignored. When the file passes 1 MB it is kept as `/sd/log.old` and a new log starts. Only one old copy is kept, and that copy is the file that reached the cap.

House, then Settings, then Upload log sends `/sd/log.txt` and `/sd/log.old` when that file is there. The station is on only for that send, with the same code header as the progress post, in small chunks. The card keeps both files. The screen shows Sent or Failed. Three bars returns to Settings.

POST `/log` uses that same code check, refuses a body over 2 MB, and writes `gateway/deploy/local/logs/reader-YYYYMMDD-HHMMSS.log` from the gateway clock. A second file in the same second is `reader-YYYYMMDD-HHMMSS-2.log`. There is no page for it. The compose file mounts that folder at `/data/logs`. The container runs as uid 10001 with a read-only root, so it cannot create the host folder, and a folder Docker created as root makes every save fail. On the host, before the gateway starts: `mkdir -p gateway/deploy/local/logs` and `chown 10001:10001 gateway/deploy/local/logs`. At startup the gateway creates or checks `/data/logs` and logs an error when that folder is not writable.

## Panel session

The rail stays on while reading. A paint does not deep-sleep.

Full init sends soft-start `0x06` then `0x27 0x27 0x27 0x17`. That is the value that drew the first page on the switched rail. `init_part` sends reset, `0x00` `0x1F`, `0x04`, then `0xE0` `0x02` and `0xE5` `0x6E`. No soft-start in init_part. Tried 1e70447, cc688dd, facbe49; each broke partial refresh. Do not add it again. A short refresh writes command `0x13` only. A partial inverts the decoded page in place and does not allocate a second page. If that unpack fails, the page is read from the card once more. A failure before a command is sent to the controller leaves the rail on. A busy timeout still cuts the rail, and the next paint is a full refresh.

A failed boot init is tried once more. If that also fails, the error is printed, the rail stays off, and the book loop keeps running. The next paint tries `power_on` again.

Sleep and the rail going off happen only after 5 minutes with no button, or when the cover closes. `power_off` deep-sleeps, drops the signal pins, then drives GP1 low. A wake is one full refresh and the partial count starts at 0.

Do not change GP1 polarity without a bench full-refresh timing (about 2600 ms when the panel is powered).

`1e70447` and `cc688dd` are reverted. They invented soft-start and power-setting bytes on the short refresh. The full-init soft-start above is the one that painted.

## Scope

Boot shows one row per title in `/books/` when there is no saved page. A book file is `<title>.s<px>.epbk`. The three-bar button confirms the highlighted row. A profile opens Continue reading, Settings, and Books. The highlight starts on Continue reading. Continue reading is greyed out when there is no book to open, and three bars on it does nothing. Continue opens the last book at the saved page. Books opens a shelf of small boxes, two columns and two rows. Next and previous move one title, and the other books in that group of four stay on the screen. The first and last book of the library stop. A book file with a cover block (docs/FORMAT.md) shows that 184x276 picture in its box, with the title under the box. The cover block is 184x276, 6356 bytes with the header. `books recover` rebuilds every cover. Entering the shelf, from sleep, from a book, or from home, paints full. A new group of 4 paints full. Moves within a group are partial, then one full refresh after full_every moves, the same count page turns use. The first size of a title with a cover is used. The selected box is filled black around the picture. A book without one shows the title as before. One text size opens the book. Several sizes are a row of boxes, and menu on a size opens that file. Settings is Check for updates, Sync books, Storage, Refresh, Sleep, Upload log, and Wi-Fi. Refresh changes how many partial page turns run before a full refresh, and the three bars save that number. Wi-Fi shows joined or not, and the three bars open the setup screen. The setup network still starts only after house is pressed there. Sync books downloads every missing book from the gateway into `/books/`, including each text size of one title. The panel names the file and fills a bar while the bytes arrive. The bar buffers are made at the first bar redraw of each book and dropped before the next book opens its connection. Sync failed shows the error name. A file already on the card is skipped. Sync books first asks the gateway for /library, a list of name, byte size and cover id. A book the gateway no longer holds is removed from the card. A book whose byte size or cover id differs is set aside as .old and fetched again. The .old goes once the new file has the gateway size, and otherwise it comes back. An empty, missing or unreadable list changes nothing. Reading places live in the profiles by book id and are not touched, so a rename or a new cover keeps the place. Home cancels a book sync at the next bar step, and at those same points while profile pictures download. A cancelled picture leaves the file already on the card. Cancelled is a BaseException so update._progress cannot swallow it. A failed repaint is shown as Screen: <error> on the result. main.py runs as __main__ on the Pico. Never read main.pressed from another module; pass pressed in. Storage lists free space and the books. Menu on a book asks to delete it. Home deletes that file and drops its book id from every profile. Once a day, after the cover has stayed closed, the reader posts the reading place and the card before it sleeps. A failed post tries again the next time the cover closes. Opening the cover redraws the page and does not post. If the cover opens during that post, the reader redraws and the buttons work. The radio is off before sleep. Book downloads stay on Sync books. Check for updates runs one check. It sets the clock first, and it skips the check when that fails. check reads /manifest.json; confirm writes /update.json on flash and resets; boot.py runs update.boot before the reader loads, downloads each file to name.new with tls_save, checks sha256, and renames that complete file onto the live name, version.py last. The live name is not removed first, so a power cut leaves the old or the new complete file, never a missing or partial one. boot.py, update.py, and guard.py are never missing. A cut install finishes on the next boot with no .new or .tmp left, and version.py is still written last. A failure before those renames deletes the .new files and the flag, shows one line and resets into the old firmware. No stash, no reserved buffers, no SD staging. A normal manifest cannot replace `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, the two root certificates, `wifi.json`, or `reader.json`. A full refresh runs on the `full_every` schedule, default 10 partials, and once after the panel rail has been off. It is not forced on every screen. On an open page the three bars do nothing. The house button is home. From a page, a size list, a title list, or Settings it opens the top list: Continue reading, Settings, and Books, or the profile boxes when more than one profile exists. It does not step up one folder. Next and prev move the cursor and stop at the first and last row. They do not wrap. Each list row is a box in the middle of the page. The selected box is filled. The row text is 16 px. A cursor move is a partial refresh. `/profiles/<name>.json` remembers each book by `book_id`: `offset` (`start_char` of the page shown), `size_px`, and `last_read`. `last_read` is the unix time when that page was saved, or 0 when the clock is not set. Sync books posts those profiles. A page turned while the clock was unset is posted with the time the clock was set, so it beats an older place, and a later read on another reader still wins. The gateway keeps the newer `last_read` for each book, a tie keeps the stored copy, and the reader writes the merged profiles back. That reply also sets the clock. `/sd/state.json` stores the active profile name. One profile opens the last book on the saved page index. The character offset is only the fallback, and the way a size change finds the sentence. Home from that page returns to the top list. Two or more boot on profile boxes, two columns and two rows, the same 200x284 boxes as the book shelf. Sync books writes each picture beside that profile as the 184x276 cover bitmap. A profile with no picture shows the first letter of its name, large and centred, and the name under the box. Next and previous move one profile and stop at the ends. A new group of four paints full, and a move inside the group is partial. Menu enters that profile. One profile skips the boxes. The daily post does not fetch pictures. The reader removes its picture only when that profile has none on the gateway. A conversion that fails leaves the picture already on the card. A profile Sync books removes also loses its picture. The gateway page can change a profile's name, replace its picture, or remove that picture. A rename keeps the reading places and the picture under the new name. Progress posted under the old name still lands on that profile. Sync books moves the reader's places and picture to the new name, including a change of letter case, and when that profile is active it switches to the new name and keeps the place. The daily post does not. A deleted profile is still removed. A size opens at `page_for_char` of the saved offset. A book with no entry opens at page 0. `default` is created only when `/profiles` is missing, a card that has never had a profile file. An old `state.json` with `book` and `page` is copied once into that file and then becomes `{"profile": "default"}`. A page save does not write a profile file that is not already on the card. When the active profile is gone, the reader uses the first profile still on the card. Only Sync books deletes a profile the gateway dropped. A name that is not `<title>.s<px>.epbk`, and a file that does not start with `EPBK`, is skipped. Files outside `/books/` are ignored. Next and prev turn pages: the next `full_every` turns are partial, then one full refresh, and `init()` runs before every full. Leaving a page follows that same schedule. After a page is shown, the reader writes that book into the active profile. The character offset is that page's 24-byte index entry, read on its own, so the rest of the page index stays on the card. A lookup by character offset walks that index in small reads and does not hold the table. The decoded page is allocated before its compressed bytes are read, so the compressed copy cannot take the gap the next page, menu, or Settings image needs. It writes `state.json` when the active profile changes. It writes `config.json` only from Settings, Refresh. A missing state file means page 0 and prints nothing. A bad file or an unknown book prints `state ignored` and means page 0. The book loop has no radio. Setup, when the Wi-Fi file is missing, is `boot.py`. While the cover is open the only wait is `time.sleep_ms(20)`. While GP7 is closed the reader puts the panel to sleep and, on battery, repeats `machine.lightsleep` for `sleep_poll_s` seconds, then checks GP7 and the buttons by level. Timed lightsleep on rp2 cannot wake on GPIO, so cover-closed sleep is that loop and does not use a pin edge as the wake. The loop still stops after one hour without drawing, then waits again. A timeout does not draw. It never calls lightsleep with no timeout. Each return from lightsleep puts the peripheral clock back to the 48 MHz USB clock before the card is used, so SPI, I2C and UART keep the rate they were given at the start. GP6 high means USB is present, and the reader polls every 50 ms instead of sleeping. A lightsleep return in under 50 ms with no pin change does the same poll for the rest of that hour. After the rail has been off, the next paint is one full refresh and the partial count starts at 0. Opening the cover redraws the same screen as that full refresh and does not write `state.json`. A button while the rail is off is that same full refresh. Every paint stamps the charge at the portrait top right: an integer percent from the MAX17048, or VSYS volts when that gauge is missing. A joined station adds an arc mark just left of that number. While the setup access point is up, that spot is a ring. An open page also stamps the title, without the size suffix, at the top left. GP25 is driven high only to read that ADC and is then restored. The reading is not written to a file. If the SD card does not mount, the panel shows `no sd card` and the error is printed to USB. A later read or write that fails re-inits the card at the 48 MHz peripheral clock, mounts it again, and tries once more. The reader keeps running if that fails, and one log line is written only when the card accepts it. A profile picture is a letter only when its file is missing or the wrong size. Busy waits time out. GP1 is EPD_PWR, active high. High is on, low is off. The rail stays on while reading. Full init uses soft-start `0x27 0x27 0x27 0x17`. If that init times out, it is tried once more. A second failure prints the error, leaves the rail off, and the next paint tries again. Settings Wi-Fi, Sync books, and Check for updates draw on the panel the book loop already holds. They do not build a second panel, and they leave the rail on. Five minutes with no button, or the cover closing, call `power_off`: deep sleep, signal pins low, then GP1 low. BUSY drops its pull-up while the rail is off. The next paint is a full refresh.

The book list, the `no books` screen, and the `no sd card` screen are drawn portrait 480x800 and turned into the 800x480 panel buffer in one pass. That turn is the renderer default: PIL `ROTATE_90`, then 180, which is `ROTATE_270`. Do not rotate 90 and then run a second 180 loop. On the Pico the turn is a viper loop. A Python loop over every pixel takes a few seconds, and a button press looks ignored until that loop finishes. Stored pages are copied into the panel as they are in the file. A page turn reads the compressed bytes with `readinto` and decodes PackBits with the viper loop from `bench/pico/02_sd_stream.py`. The partial image is inverted in place, without a second page buffer and without a Python walk of all 48000 bytes. On the bench that path was about 60 ms to read, about 20 ms to decode, and about 440 ms of partial BUSY. A Python PackBits walk is about a second and a half on a text page, and the Python invert is about half a second, which is the multi-second wait before the panel starts.

The four buttons are armed with a falling-edge IRQ latch (`on_edge`, `arm`, `Pin.IRQ_FALLING`), the same shape as `bench/pico/03_buttons_sleep.py`. `poll` waits `time.sleep_ms(20)` while the cover is open. If a name is latched, `poll` returns it even when that pin is already high, then clears the latch. A latch for a button that was still held is the bounce on release and is not a second press. If nothing is latched, `poll` keeps the idle 1-to-0 sample, so a long hold is one press and the same press is not applied twice. The closed-cover wait does not use that latch as the press. After lightsleep it waits 20 ms and reads levels. A latched name whose pin is high does not turn a page. The reed is armed on the edge that leaves closed, and a low reed is not a button. Do not change `epd.py` for this.
