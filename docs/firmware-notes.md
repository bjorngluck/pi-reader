# Firmware notes

Pico 2 W, MicroPython. Pins match `bench/pico/`. Behavior rules are in [CONVENTIONS.md](CONVENTIONS.md). The stage order is in [architecture.md](architecture.md).

| Repo file | On the device | Role |
| --- | --- | --- |
| `firmware/epd.py` | `:epd.py` | Panel driver. Full and partial refresh |
| `firmware/sdcard.py` | `:sdcard.py` | SD SPI driver |
| `firmware/link.py` | `:link.py` | Read-only radio state for the corner mark |
| `firmware/main.py` | `:main.py` | Book list and page loop |

`./flash.sh` copies those, plus `boot.py`, `setup_ap.py`, `tlsclient.py`, and the two public ISRG roots, then resets. It does not copy `wifi.json` or `reader.json`. Host checks are `tests/fw/`. There is no on-PC simulator.

## Pins

| Function | Pins | `main.py` now |
| --- | --- | --- |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 | yes |
| EPD power | GP1, active high. High is on, low is off | yes |
| microSD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 | yes |
| Buttons, to GND, internal pull-ups | prev GP14, next GP15, menu GP20, home GP21 | yes |
| Reed (cover), to GND, internal pull-up | GP7 | yes. Level 0 sleeps |
| USB present | GP6 input, no pull. High means USB is present | yes. High skips lightsleep |
| MAX17048 I2C0, address 0x36 | SDA GP4, SCL GP5 | yes. Charge on each paint |
| VSYS fallback | ADC3 is VSYS/3, shared with the radio clock | no. A missing gauge leaves the percent blank |

EPBK pages are 1 = black. A full refresh writes the inverse to command 0x10 and the stored bytes to command 0x13. A partial refresh writes command 0x13 only, each byte inverted.

## Loop

With one profile, power cycle opens the last book. With more than one, boot shows profile boxes, the same grid as the book shelf. A file is `<title>.s<px>.epbk`. Menu picks the profile when there is a choice, then the title, then the size. `/profiles/<name>.json` stores the character offset and size. `/sd/state.json` stores the active profile name. `last_read` is the unix time of the saved page, or 0 when the clock is not set. A page turned while the clock was unset is posted with the time the clock was set. Sync books keeps the newer time, and a later read on another reader still wins. Next and prev turn pages. The house button is home and opens Continue reading, Settings, and Books, or the profile boxes when more than one profile exists. It does not step up one folder. Menu on a profile opens that menu. A profile with no picture shows the first letter of its name. Sync books downloads the pictures. The daily post does not. The reader removes a picture only when the gateway has none. A failed conversion leaves the picture already on the card. The gateway page can change a profile's name, replace its picture, or remove that picture. A rename keeps the reading places and the picture under the new name. Progress posted under the old name still lands on that profile. Sync books moves the reader's places and picture to the new name, including a change of letter case, and when that profile is active it switches to the new name and keeps the place. The daily post does not. A deleted profile is still removed. The highlight starts on Continue reading. Continue opens the last book. When there is no book to open, that row is grey and three bars does nothing. Books opens the titles. Settings, Refresh saves `full_every` from 1 to 99. Storage lists free space and the books, and Home deletes the selected book. Sync books downloads missing books, keeps the newer reading place, and posts the card. Once a day, after the cover has stayed closed, the reader posts the reading place and the card before it sleeps. A failed post tries again the next time the cover closes. Opening the cover redraws the page and does not post. If the cover opens during that post, the reader redraws and the buttons work. The radio is off before sleep. Book downloads stay on Sync books. Check for updates installs a newer version as a trial when each file hash matches. The corner shows Wi-Fi once the station is up. A real cover sleep commits it, and three boots without that sleep restore the previous files. `full_every` in `/sd/config.json` sets how many partials run before a full refresh. Closing the cover puts the panel to sleep, turns GP1 low, and calls timed `machine.lightsleep`. Opening the cover or a button wakes the Pico. That first paint is a full refresh, and later paints follow `full_every`. Each paint shows the charge at the top right. A joined station adds an arc just left of that number. While the setup access point is up, that spot is a ring. An open page also shows the title at the top left. The book loop has no radio. When a network is saved, `boot.py` leaves the radio off. Sync books and Check for updates turn the station on for that step and turn it off again when the step finishes. A card with no saved network waits until home is pressed.

## Stage 8 and 9, not in this image

Check for updates fetches the manifest. A newer version is installed as a trial when each file hash matches, and the chip resets. The corner shows Wi-Fi once the station is up. `boot.py` commits the trial after `/sd/slept` appears, and restores the previous files after three boots without it. Sync books downloads missing books, keeps the newer reading place, and posts the card. Once a day, after the cover has stayed closed, the reader posts the reading place and the card before it sleeps. A failed post tries again the next time the cover closes. Opening the cover redraws the page and does not post. If the cover opens during that post, the reader redraws and the buttons work. The radio is off before sleep. Book downloads stay on Sync books. Check for updates stays manual. It does not run on boot and it does not run on a timer. The rules are in [architecture.md](architecture.md).

Field update and book sync are stages 8 and 9. The gateway service is in the repo. The reader side is not flashed.

When stage 8 is built: two roots, HMAC, verification stays on, and a normal manifest cannot replace `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, `wifi.json`, `reader.json`, or the two root PEMs. A trial that does not reach a good sleep within 3 boots restores the previous image. The gateway serves books, and Sync books keeps the newer reading place. Service details are in `gateway/README.md`.
