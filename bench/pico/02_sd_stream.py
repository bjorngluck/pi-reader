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
PARTIAL_TURNS = 3
TURN_MS = 10000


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


def _packbits_into(src, dst):
    """PackBits into a preallocated buffer. Slice copies for literals, a fill for runs.

    Host tests use the same routine in app/book.py. On device the viper loop
    below writes the framebuffer directly.
    """
    i = 0
    o = 0
    n = len(src)
    out_len = len(dst)
    while i < n and o < out_len:
        c = src[i]
        i += 1
        if c < 128:
            take = c + 1
            if i + take > n:
                raise ValueError("packbits literal")
            end = o + take
            if end > out_len:
                raise ValueError("packbits length")
            dst[o:end] = src[i:i + take]
            i += take
            o = end
        elif c > 128:
            if i >= n:
                raise ValueError("packbits run")
            run = 257 - c
            end = o + run
            if end > out_len:
                raise ValueError("packbits length")
            dst[o:end] = bytes((src[i],)) * run
            i += 1
            o = end
    if o != out_len:
        raise ValueError("decoded %d, expected %d" % (o, out_len))


try:
    import micropython
except ImportError:
    micropython = None

if micropython is not None:
    @micropython.viper
    def _packbits_viper(src, dst) -> int:
        sp = ptr8(src)
        dp = ptr8(dst)
        n = int(len(src))
        out_len = int(len(dst))
        i = 0
        o = 0
        while o < out_len:
            if i >= n:
                break
            c = int(sp[i]) & 0xff
            i = i + 1
            if c < 128:
                take = c + 1
                end_i = i + take
                end_o = o + take
                if end_i > n:
                    return -1
                if end_o > out_len:
                    return -1
                while i < end_i:
                    dp[o] = int(sp[i]) & 0xff
                    i = i + 1
                    o = o + 1
            else:
                if c > 128:
                    if i >= n:
                        return -1
                    run = 257 - c
                    end_o = o + run
                    if end_o > out_len:
                        return -1
                    b = int(sp[i]) & 0xff
                    i = i + 1
                    while o < end_o:
                        dp[o] = b
                        o = o + 1
        if o != out_len:
            return -1
        return o
else:
    _packbits_viper = None


def packbits_decode(data, out_len=PAGE_BYTES):
    out = bytearray(out_len)
    if _packbits_viper is not None:
        if _packbits_viper(data, out) != out_len:
            raise ValueError("decoded %d, expected %d" % (0, out_len))
    else:
        _packbits_into(data, out)
    return out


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


# Same order as app/book.py: 20 MHz, then 10, then 5.
SD_BAUDS = (20000000, 10000000, 5000000)


def _sd_sector_clean(card):
    first = bytearray(512)
    second = bytearray(512)
    card.readblocks(0, first)
    card.readblocks(0, second)
    if first != second:
        return False
    return first[510] == 0x55 and first[511] == 0xAA


def raise_sd_baud(spi, card):
    """After SDCard init, keep the fastest SPI0 rate that reads sector 0 cleanly."""
    for baud in SD_BAUDS:
        spi.init(baudrate=baud, polarity=0, phase=0)
        try:
            ok = _sd_sector_clean(card)
        except OSError:
            ok = False
        if ok:
            print("sd baud %d" % baud)
            return baud
    raise OSError("sd baud")


def mount():
    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(CLK), mosi=Pin(MOSI), miso=Pin(MISO))
    card = sdcard.SDCard(spi, Pin(CS, Pin.OUT))
    try:
        raise_sd_baud(spi, card)
    except OSError as exc:
        print("sd baud: %s" % exc)
        return False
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


def read_decoded(path, page_n):
    """Read and PackBits-decode one page. Used for the partial turns only."""
    f = open(path, "rb")
    try:
        raw_hdr = read_exact(f, 72)
        fields = struct.unpack_from(HEADER, raw_hdr, 0)
        table_off = fields[11]
        f.seek(table_off + page_n * ENTRY_SIZE)
        entry = struct.unpack(ENTRY, read_exact(f, ENTRY_SIZE))
        offset, comp_len, crc, _anchor, _start, codec, _flags, _res = entry
        if codec not in (0, 1):
            raise ValueError("this bench script decodes raw and PackBits only")
        t0 = time.ticks_ms()
        f.seek(offset)
        payload = bytearray(comp_len)
        got = f.readinto(payload)
        read_ms = time.ticks_diff(time.ticks_ms(), t0)
        if got != comp_len:
            raise OSError("short read")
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
    return page, read_ms, decode_ms, crc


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
        payload = bytearray(comp_len)
        got = f.readinto(payload)
        read_ms = time.ticks_diff(time.ticks_ms(), t0)
        if got != comp_len:
            raise OSError("short read")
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
    try:
        if polarity == 1:
            display_ms = epd.display_epbk(page)
        else:
            display_ms = epd.display(page)
        print("read ms %d" % read_ms)
        print("decode ms %d" % decode_ms)
        print("display ms %d" % display_ms)
        print("crc %08x" % (crc & 0xFFFFFFFF))
        for step in range(1, PARTIAL_TURNS + 1):
            nxt = page_n + step
            if nxt >= page_count:
                print("end of book")
                break
            time.sleep_ms(TURN_MS)
            page, read_ms, decode_ms, crc = read_decoded(path, nxt)
            # display_partial writes this buffer to 0x13 unchanged.
            # Polarity 1 matches Waveshare getbuffer (1 = black). Their
            # display_Partial inverts that, so 0x13 must get the 1 = white bytes.
            # Polarity 0 is already 1 = white, which is what 0x13 should get.
            if polarity == 1:
                image = bytes(b ^ 0xFF for b in page)
            else:
                image = page
            display_ms = epd.display_partial(image, 0, 0, epd.width, epd.height)
            print("page %d" % nxt)
            print("read ms %d" % read_ms)
            print("decode ms %d" % decode_ms)
            print("display ms %d" % display_ms)
            print("crc %08x" % (crc & 0xFFFFFFFF))
    except KeyboardInterrupt:
        print("stopped")
    finally:
        epd.sleep()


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
