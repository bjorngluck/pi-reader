# Architecture

The Pico does no layout. Pages are pre-rendered 1-bit bitmaps. State lives on the SD card.

```mermaid
flowchart LR
  Renderer[renderer or gateway] --> EPBK[EPBK on SD]
  EPBK --> Main[firmware/main.py]
  Main --> EPD[firmware/epd.py]
  Home[firmware/home.py] --> Update[firmware/update.py]
  Update --> Gateway[gateway]
```

| Tree | Role |
|------|------|
| `firmware/` | Device image |
| `renderer/` | PC book build |
| `gateway/` | HTTPS books and updates |
| `bench/pico/` | Panel, SD, button, reed, gauge scripts |
| `docs/` | Engineering notes |
| `wiki/` | This site |

Current behavior is [docs/architecture.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/architecture.md) and [docs/CONVENTIONS.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/CONVENTIONS.md). If those disagree with [docs/FIRMWARE_SPEC.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/FIRMWARE_SPEC.md), the spec wins.
