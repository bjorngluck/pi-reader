# Getting started

This section takes you from a bare Pico 2 W to a reader that opens a book.

## Path

| Step | Doc | Why |
|------|-----|-----|
| 1 | [Requirements](requirements.md) | Tools and parts |
| 2 | [Flash the reader](flash.md) | MicroPython and `./flash.sh` |
| 3 | [First boot and Wi-Fi](setup.md) | Phone setup when no network is saved |
| 4 | [Run the gateway](gateway.md) | Books, pairing, and updates |
| 5 | [Reader scenarios](scenarios.md) | Common jobs after the first book opens |

Then: [Home menu](../reading/home-menu.md) and [Books and shelf](../reading/books.md).

## What you are setting up

| Piece | Role |
|-------|------|
| Reader | Pico 2 W, e-ink panel, SD card, battery |
| Card | `/books/`, profiles, `config.json`, `wifi.json`, `reader.json` |
| Gateway | Optional HTTPS service for books and firmware |
| You | Flash, setup, and confirm on the panel |

USB flash copies no Wi-Fi password and no reader key.
