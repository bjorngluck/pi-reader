# Book list, then pages. Full refresh only. No sleep except a 20 ms poll.

import os
import struct

PAGE = 48000
WIDTH = 800
HEIGHT = 480
HEADER = "<4sHHHHBBBBB3xIIIIIIII16s"
ENTRY = "<IIIIIBBH"
BUTTONS = (("next", 26), ("prev", 14), ("menu", 20), ("back", 21))


def packbits_into(src, dst):
    i = 0
    o = 0
    n = len(src)
    out_len = len(dst)
    while i < n and o < out_len:
        c = src[i]
        i += 1
        if c < 128:
            take = c + 1
            end = o + take
            if i + take > n or end > out_len:
                raise ValueError("packbits")
            dst[o:end] = src[i:i + take]
            i += take
            o = end
        elif c > 128:
            if i >= n:
                raise ValueError("packbits")
            run = 257 - c
            end = o + run
            if end > out_len:
                raise ValueError("packbits")
            dst[o:end] = bytes((src[i],)) * run
            i += 1
            o = end
    if o != out_len:
        raise ValueError("decoded %d, expected %d" % (o, out_len))


def _sector_ok(card):
    first = bytearray(512)
    second = bytearray(512)
    card.readblocks(0, first)
    card.readblocks(0, second)
    return first == second and first[510] == 0x55 and first[511] == 0xAA


def mount_sd():
    """Mount /sd. Return True, or the error to print."""
    from machine import Pin, SPI
    import sdcard
    try:
        spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
                  sck=Pin(18), mosi=Pin(19), miso=Pin(16))
        card = sdcard.SDCard(spi, Pin(17, Pin.OUT))
        baud = None
        for rate in (20000000, 10000000, 5000000):
            spi.init(baudrate=rate, polarity=0, phase=0)
            try:
                if _sector_ok(card):
                    baud = rate
                    break
            except OSError:
                pass
        if baud is None:
            raise OSError("sd baud")
        os.mount(card, "/sd")
    except KeyboardInterrupt:
        raise
    except Exception as exc:
        return exc
    return True


def list_books(root):
    names = []
    try:
        found = os.listdir(root)
    except OSError:
        return names
    prefix = root if root.endswith("/") else root + "/"
    for name in found:
        if not name.lower().endswith(".epbk"):
            continue
        path = prefix + name
        try:
            if os.stat(path)[0] & 0x4000:
                continue
        except OSError:
            continue
        names.append(name)
    names.sort()
    return names


def read_page(path, n):
    handle = open(path, "rb")
    try:
        fields = struct.unpack_from(HEADER, handle.read(72), 0)
        if fields[0] != b"EPBK":
            raise ValueError("not an EPBK file")
        polarity = fields[6]
        count = fields[10]
        if n < 0 or n >= count:
            raise ValueError("page")
        handle.seek(fields[11] + n * 24)
        offset, comp_len, _crc, _anchor, _start, codec, _flags, _res = struct.unpack(ENTRY, handle.read(24))
        handle.seek(offset)
        payload = handle.read(comp_len)
    finally:
        handle.close()
    if len(payload) != comp_len:
        raise OSError("short read")
    if codec == 1:
        page = bytearray(PAGE)
        packbits_into(payload, page)
    elif codec == 0:
        if len(payload) != PAGE:
            raise ValueError("raw page length")
        page = payload
    else:
        raise ValueError("codec")
    return page, polarity, count


def _canvas(lines):
    buf = bytearray(PAGE)
    try:
        import framebuf
    except ImportError:
        return buf
    fb = framebuf.FrameBuffer(buf, WIDTH, HEIGHT, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    y = 16
    for line in lines:
        fb.text(line, 16, y, 0)
        y += 16
    return buf


def show_text(panel, text):
    panel.display(_canvas([text]))


def show_list(panel, names, cursor):
    lines = []
    for i, name in enumerate(names):
        mark = ">" if i == cursor else " "
        lines.append("%s %s" % (mark, name))
    panel.display(_canvas(lines))


def show_page(panel, image, polarity):
    if polarity == 1:
        panel.display_epbk(image)
    else:
        panel.display(image)


def make_pins():
    from machine import Pin
    pins = []
    for name, gp in BUTTONS:
        pins.append((name, Pin(gp, Pin.IN, Pin.PULL_UP)))
    return pins


def poll(pins, last):
    import time
    time.sleep_ms(20)
    found = None
    for name, pin in pins:
        level = pin.value()
        if last[name] != 0 and level == 0 and found is None:
            found = name
        last[name] = level
    return found


def _draw(panel, root, names, cursor, view, book, page, screens):
    if view == "list":
        if names:
            show_list(panel, names, cursor)
            shown = (names[cursor], None)
        else:
            show_text(panel, "no books")
            shown = ("", None)
    else:
        image, polarity, _count = read_page(root + "/" + book, page)
        show_page(panel, image, polarity)
        shown = (book, page)
    if screens is not None:
        screens.append(shown)


def _press(names, cursor, view, book, page, count, key):
    if view == "list":
        if key == "next" and names and cursor < len(names) - 1:
            return cursor + 1, view, book, page, count, True
        if key == "prev" and cursor > 0:
            return cursor - 1, view, book, page, count, True
        if key == "menu" and names:
            return cursor, "page", names[cursor], 0, 0, True
        return cursor, view, book, page, count, False
    if key == "back":
        return cursor, "list", book, page, count, True
    if key == "next" and page + 1 < count:
        return cursor, view, book, page + 1, count, True
    if key == "prev" and page > 0:
        return cursor, view, book, page - 1, count, True
    return cursor, view, book, page, count, False


def run(root="/sd", presses=None, screens=None, panel=None):
    if panel is None:
        import epd
        panel = epd.EPD(10, 11, 9, 8, 12, 13)
    if presses is None:
        mounted = mount_sd()
        if mounted is not True:
            print(mounted)
            show_text(panel, "no sd card")
            return
        pins = make_pins()
        last = {}
        for name, pin in pins:
            last[name] = pin.value()
    names = list_books(root)
    cursor = 0
    view = "list"
    book = ""
    page = 0
    count = 0
    _draw(panel, root, names, cursor, view, book, page, screens)
    while True:
        if presses is not None:
            if not presses:
                return
            key = presses.pop(0)
        else:
            key = poll(pins, last)
            if key is None:
                continue
        cursor, view, book, page, count, changed = _press(
            names, cursor, view, book, page, count, key)
        if view == "page" and changed and page == 0 and count == 0:
            _image, _polarity, count = read_page(root + "/" + book, 0)
        if changed:
            _draw(panel, root, names, cursor, view, book, page, screens)


def main():
    run()


if __name__ == "__main__":
    main()
