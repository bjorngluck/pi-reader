# Flash the reader

USB flash is the open-case path. It copies the reader and the public roots. It does not copy `wifi.json` or `reader.json`.

## MicroPython

1. Hold BOOTSEL and plug USB.
2. Copy the official MicroPython UF2 for the Pico 2 W onto the board.
3. Wait until the serial device appears.

## Copy the reader

From the repo root:

```
./flash.sh
./flash.sh --port /dev/ttyACM0
./flash.sh --dry-run
```

`--dry-run` lists each file and the name it would get on the device. `--port` is optional.

`./flash.sh` copies 13 files and then resets:

| Repo file | On the device |
|-----------|---------------|
| `firmware/boot.py` | `boot.py` |
| `firmware/guard.py` | `guard.py` |
| `firmware/setup_ap.py` | `setup_ap.py` |
| `firmware/tlsclient.py` | `tlsclient.py` |
| `firmware/update.py` | `update.py` |
| `firmware/certs/isrgrootx1.pem` | `isrgrootx1.pem` |
| `firmware/certs/isrgrootx2.pem` | `isrgrootx2.pem` |
| `firmware/epd.py` | `epd.py` |
| `firmware/sdcard.py` | `sdcard.py` |
| `firmware/link.py` | `link.py` |
| `firmware/home.py` | `home.py` |
| `firmware/log.py` | `log.py` |
| `firmware/main.py` | `main.py` |

A git push does not update the reader. Copy the tree, or publish it and use Check for updates.

Next: [First boot and Wi-Fi](setup.md).
