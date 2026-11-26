# Mount a FAT32 microSD, open an .epbk, PackBits-decode page N, show it.
# Prints read ms, decode ms, and display ms separately.
#
# SD SPI0: CLK GP18, MOSI GP19, MISO GP16, CS GP17.
# EPBK pages are 1 = black. display_epbk() inverts the Waveshare
# 1 = white buffer and writes the page to command 0x13 unchanged.

import os
import struct
import time
from machine import Pin, SPI

import epd75
import sdcard

CLK = 18
MOSI = 19
MISO = 16
CS = 17

HEADER = "<4sHHHHBBBBB3xIIIIIIII16s"
ENTRY = "<IIIIIBBH"
ENTRY_SIZE = struct.calcsize(ENTRY)
PAGE_BYTES = epd75.BUF_BYTES


def ask(prompt):
    print(prompt)
    return input().strip()


def read_exact(f, n):
    buf = b""
    while len(buf) < n:
        chunk = f.read(n - len(buf))
        if not chunk:
            raise OSError("short read")
        buf += chunk
    return buf


def packbits_decode(data, out_len=PAGE_BYTES):
    out = bytearray()
    i = 0
    n = len(data)
    while i < n and len(out) < out_len:
        c = data[i]
        i += 1
        if c < 128:
            take = c + 1
            out += data[i:i + take]
            i += take
        elif c > 128:
            out += bytes((data[i],)) * (257 - c)
            i += 1
    if len(out) != out_len:
        raise ValueError("decoded %d, expected %d" % (len(out), out_len))
    return bytes(out)


def is_dir(path):
    try:
        return (os.stat(path)[0] & 0x4000) != 0
    except OSError:
        return False


def find_epbk(root="/sd"):
    found = []
    stack = [root]
    while stack:
        here = stack.pop()
        try:
            names = os.listdir(here)
        except OSError:
            continue
        for name in names:
            path = here + "/" + name
            if is_dir(path):
                stack.append(path)
            elif name.lower().endswith(".epbk"):
                found.append(path)
    found.sort()
    return found


def mount():
    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(CLK), mosi=Pin(MOSI), miso=Pin(MISO))
    card = sdcard.SDCard(spi, Pin(CS, Pin.OUT))
    try:
        os.mount(card, "/sd")
    except OSError as exc:
        print("mount: %s" % exc)
    try:
        print("sd root", os.listdir("/sd"))
    except OSError as exc:
        print("sd not mounted: %s" % exc)
        return False
    return True


def choose_book():
    files = find_epbk("/sd")
    if not files:
        print("no .epbk under /sd")
        return None
    if len(files) == 1:
        print("book", files[0])
        return files[0]
    for i, path in enumerate(files):
        print("%d %s" % (i, path))
    n = int(ask("which file number:"))
    return files[n]


def show_page(path, page_n):
    f = open(path, "rb")
    try:
        raw_hdr = read_exact(f, 72)
        fields = struct.unpack_from(HEADER, raw_hdr, 0)
        magic = fields[0]
        if magic != b"EPBK":
            raise ValueError("not an EPBK file")
        width, height = fields[3], fields[4]
        polarity = fields[6]
        page_count = fields[10]
        table_off = fields[11]
        print("pages %d polarity %d size %dx%d" % (page_count, polarity, width, height))
        if page_n < 0 or page_n >= page_count:
            raise ValueError("page out of range")
        if width * height // 8 != PAGE_BYTES:
            raise ValueError("page is not 48000 bytes")
        f.seek(table_off + page_n * ENTRY_SIZE)
        entry = struct.unpack(ENTRY, read_exact(f, ENTRY_SIZE))
        offset, comp_len, crc, _anchor, start_char, codec, _flags, _res = entry
        print("page %d codec %d comp %d start_char %d" % (page_n, codec, comp_len, start_char))
        if codec not in (0, 1):
            raise ValueError("this bench script decodes raw and PackBits only")
        t0 = time.ticks_ms()
        f.seek(offset)
        payload = read_exact(f, comp_len)
        read_ms = time.ticks_diff(time.ticks_ms(), t0)
    finally:
        f.close()

    t1 = time.ticks_ms()
    if codec == 1:
        page = packbits_decode(payload)
    else:
        page = payload
        if len(page) != PAGE_BYTES:
            raise ValueError("raw page length")
    decode_ms = time.ticks_diff(time.ticks_ms(), t1)

    epd = epd75.EPD()
    if polarity == 1:
        display_ms = epd.display_epbk(page)
    else:
        display_ms = epd.display(page)
    epd.sleep()
    print("read ms %d" % read_ms)
    print("decode ms %d" % decode_ms)
    print("display ms %d" % display_ms)
    print("crc %08x" % (crc & 0xFFFFFFFF))


def main():
    if mount() is False:
        return
    path = choose_book()
    if path is None:
        return
    line = ask("page N, 0-based [0]:")
    page_n = int(line) if line else 0
    show_page(path, page_n)


main()
