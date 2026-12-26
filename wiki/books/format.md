# EPBK format

EPBK is the pre-rendered book file. The PC does layout. The Pico looks up a page, decompresses it, and streams it to the panel.

- 800x480, 1 bit per pixel, 48000 bytes per decoded page
- Default polarity: 1 = black
- One file per body size: `<title>.s<px>.epbk`
- Optional cover block for the shelf picture

Full byte layout: [docs/FORMAT.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/FORMAT.md).
