# Build a folder that looks like the reader SD card.
# Usage: python3 tools/fake_sd/build_image.py /tmp/sd

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "renderer"))

import bookfmt

PAGE = bookfmt.PAGE_BYTES
BOOK_ID = bytes.fromhex("00112233445566778899aabbccddeeff")


def pattern(page):
    """48000-byte page. Byte 0 is the page number plus one, so pages differ."""
    buf = bytearray(PAGE)
    buf[0] = (page + 1) & 0xFF
    row = 100
    for y in range(40, 440, 36):
        value = (0xA0 + page * 17 + y) & 0xFF
        start = y * row
        for x in range(8, 92):
            buf[start + x] = value
    return bytes(buf)


def _write(path, starts, size_px):
    pages = []
    for index, start in enumerate(starts):
        pages.append((pattern(index), start, start))
    params = {
        "font_size": str(size_px),
        "renderer": "fake-sd",
        "source_name": "demo",
    }
    bookfmt.write_book(
        path, pages, [], params, bookfmt.CODEC_PACKBITS,
        bookfmt.POLARITY_BLACK_IS_1, BOOK_ID,
    )


def build(dest):
    """Create dest/books, profiles, config.json, and state.json. Returns dest."""
    books = os.path.join(dest, "books")
    profiles = os.path.join(dest, "profiles")
    os.makedirs(books, exist_ok=True)
    os.makedirs(profiles, exist_ok=True)
    _write(os.path.join(books, "demo.s17.epbk"), [0, 40, 90, 150, 220], 17)
    _write(os.path.join(books, "demo.s28.epbk"), [0, 100, 180], 28)
    profile = {
        BOOK_ID.hex(): {"offset": 0, "size_px": 17, "last_read": 1700000000},
    }
    with open(os.path.join(profiles, "default.json"), "w", encoding="utf-8") as handle:
        json.dump(profile, handle)
    config = {
        "full_every": 10,
        "low_voltage": 3.3,
        "profile": "default",
        "sleep_ms": 3600000,
        "sleep_poll_s": 5,
    }
    with open(os.path.join(dest, "config.json"), "w", encoding="utf-8") as handle:
        json.dump(config, handle)
    state = {
        "mode": "reading",
        "profile": "default",
        "book": "demo.s17.epbk",
        "page": 0,
        "partials": 10,
        "index": 0,
        "trial": "",
    }
    with open(os.path.join(dest, "state.json"), "w", encoding="utf-8") as handle:
        json.dump(state, handle)
    return dest


def main(argv):
    if len(argv) != 2:
        print("usage: build_image.py DEST")
        return 2
    print(build(argv[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
