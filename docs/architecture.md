# Pi Reader architecture

The stage order is below. [CONVENTIONS.md](CONVENTIONS.md) is the contract for the image that is flashed now. Do not treat a later stage as current behavior.

## Now

The device image is three MicroPython files, copied by `./flash.sh`: `firmware/epd.py`, `firmware/sdcard.py`, `firmware/main.py`. Nothing writes `boot.py`. Host checks are `tests/fw/`.

The reader is a Pico 2 W on a 1S LiPo through the LiPo Amigo Pro. The MAX17048 is on I2C0, GP4 SDA, GP5 SCL, address 0x36.

### Display

Waveshare 7.5in V2, 800x480, 1-bit. Partial refresh needs a panel sold after 2023-10-24. The bench confirmed that.

Measured on the Pico 2 W ([bench.md](bench.md)): a full BUSY is about 2.6 s, a partial BUSY is about 0.4 s. The controller stays awake between turns while the cover is open. Closing the cover calls `epd.sleep()`. A full refresh that follows partials calls `init()` first, and so does the wake paint. Without that `init()` the next full is not a full refresh.

List screens are drawn portrait 480x800 and turned into the panel in one pass (renderer default: `ROTATE_90` then 180, which is `ROTATE_270`) with a viper loop. Stored pages are not rotated.

### Pages

A PC renders EPUB or text to EPBK v0. See [FORMAT.md](FORMAT.md). The Pico does no layout. It reads one compressed page with `readinto` and decodes PackBits with the viper loop from `bench/pico/02_sd_stream.py`. On the bench that was about 60 ms to read and about 20 ms to decode. A partial BUSY then takes about 440 ms.

### Storage

Books live in `/books/`, one file per body size: `<title>.s<px>.epbk`. The title list is one row per title. Menu opens the sizes, and menu on a size opens that file. A file that does not start with `EPBK`, and a name without the size suffix, is skipped. `/sd/config.json` may set `full_every` (default 10). The reader never writes that file.

`/profiles/<name>.json` maps `book_id` to `offset`, `size_px`, and `last_read`. `offset` is `start_char` of the page last shown. `last_read` stays 0 until stage 9 has a clock. The reader is the only writer. An empty profile directory becomes `default.json`. With one profile, the next power cycle opens the last book at the saved page index. `offset` is the fallback and the size-change key. With two or more, boot shows the profile list and menu enters that profile.

`/sd/state.json` is the active profile name. The reader writes it when that name changes. Opening a size uses `page_for_char` on the saved offset. A book the profile does not mention opens at page 0. An old file that still has `book` and `page` is copied once into `default`. A missing profile is empty. A bad profile prints `profile ignored`. A bad `state.json` prints `state ignored`.

### Input

Prev GP14, next GP26, menu GP20, back GP21. Internal pull-ups, the other lead to ground. Level 0 is pressed.

Reed GP7 is the cover. Level 0 is closed. While it is closed, the panel is put to sleep and the Pico calls `machine.lightsleep` with a timeout of up to one hour, from `bench/pico/03_buttons_sleep.py` and `05_reed.py`. A button or an open cover wakes it. The IRQ name alone is not a press. The wake paint is one full refresh of the frame that should be showing. Opening the cover redraws the current screen and does not write `state.json`. A button wake draws that press, also as a full refresh. A timeout draws nothing and waits again.

USB-present GP6 is an input with no pull. High means USB is present, and the reader polls instead of calling lightsleep. A timed sleep returns at once while USB is attached, so that current is not the sleep current. The book loop has no radio. While the cover is open the only wait is `time.sleep_ms(20)`.

### Battery

Every paint stamps the MAX17048 charge at the portrait top right. A joined station adds a small arc mark just left of that number. While the setup access point is up, that spot is a ring instead. The book still does not join or start a radio. The number is the integer percent from the SOC register, on the same scale as [bench/pico/04_gauge.py](../bench/pico/04_gauge.py). If the gauge is missing, that corner shows VSYS from ADC3, in volts. GP25 is driven high only for that read, then restored. An open page also stamps the title, without the size suffix, at the top left. The labels are part of the same refresh. Nothing stores or uploads the reading.

### Onboard

A reader with no `/sd/wifi.json` or no `/sd/reader.json` opens an access point named `pi-reader`. The panel shows that name, a password made for this session, and `http://192.168.4.1`. The phone submits the home network, the gateway URL, and a pairing code. The reader joins that network, sets the clock, and posts the code to `/pair` with TLS verification left on. The key is written only after a 200. `wifi.json` and `reader.json` stay on the card. USB flash does not copy them.

## Later

### 8. Field update

Wi-Fi is the field update path once the case is closed. USB flash stays the open-case path and still copies no credentials. The gateway in this repo is that update service. It does not serve books.

The phone setup above is in the image. The signed download is not, yet. When it is built, these rules stay:

- TLS, two roots (ISRG Root X1, then ISRG Root X2). Verification is never turned off. NTP runs before the handshake. If NTP fails, that update is skipped.
- HMAC on manifest fetches and reports. The gateway rejects unsigned calls.
- A normal manifest cannot replace the protected files: `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, and the two root PEMs. Replacing those takes `publish --core`. `reader.json` and `wifi.json` are never published.
- A new image is a trial. If it does not reach a good sleep within 3 boots, the previous image is restored.

The gateway listen port stays 8443. Set `GATEWAY_PORT` in `gateway/deploy/.env`. The placeholder name is `gateway.example`.

### 9. Book sync

After field update works. The gateway grows a book store. A sync downloads the file for that profile's size only. Profiles merge by newest last-read time. The reader sets its clock from the gateway on that sync.
