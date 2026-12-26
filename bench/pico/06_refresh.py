# Full page, then next and prev with a partial refresh.
# A full refresh every K partials. K is asked, default 5.
# Does not change 02_sd_stream.py. Loads that file for mount and decode.
#
# Copy epd75.py, sdcard.py, and 02_sd_stream.py to the board, then this
# file as refresh06.py. In the REPL: Ctrl-D, import refresh06.
# Ctrl-C prints stopped and sleeps the panel.

import time
from machine import Pin

import epd75

PREV = 14
NEXT = 26
POLL_MS = 20


def ask(prompt):
    print(prompt)
    return input().strip()


def stream_namespace():
    """Helpers from 02_sd_stream.py, without running its page turns."""
    text = None
    for path in ("02_sd_stream.py", "/02_sd_stream.py"):
        try:
            handle = open(path)
        except OSError:
            continue
        try:
            text = handle.read()
        finally:
            handle.close()
        break
    if text is None:
        raise OSError("copy 02_sd_stream.py onto the board")
    cut = text.rfind("\nmain()\n")
    if cut >= 0:
        text = text[:cut] + "\n"
    ns = {"__name__": "sd_stream_02"}
    exec(compile(text, "02_sd_stream.py", "exec"), ns)
    return ns


def plan(partials, every):
    """After a full, partials is 0. The next `every` draws are partials."""
    if partials >= every:
        return "full", 0
    return "partial", partials + 1


def partial_image(page, polarity):
    """Same bytes 02 sends to display_partial. Polarity 1 is inverted once."""
    if polarity == 1:
        return bytes(b ^ 0xFF for b in page)
    return page


def draw(epd, page, polarity, kind):
    """Same calls as 02_sd_stream.show_page. The returned ms is refresh() only.

    display_epbk and display do not call init(). display_partial leaves the
    controller in partial mode (partial LUT, CDI 0xA9, partial_on set). A
    later full has to call init() first, or 0x12 is a partial refresh and
    0x13 is read as 1 = white.
    """
    if kind == "full":
        epd.init()
        if polarity == 1:
            return epd.display_epbk(page)
        return epd.display(page)
    return epd.display_partial(partial_image(page, polarity), 0, 0, epd.width, epd.height)


def wait_turn(prev, nxt, sleep_ms):
    """1 for next, -1 for prev. Active low, so a new 0 is the press."""
    last_prev = prev.value()
    last_next = nxt.value()
    while True:
        level = prev.value()
        if last_prev != 0 and level == 0:
            return -1
        last_prev = level
        level = nxt.value()
        if last_next != 0 and level == 0:
            return 1
        last_next = level
        sleep_ms(POLL_MS)


def run_turns(epd, read_page, wait_delta, page, page_count, polarity, every):
    partials = 0
    try:
        ms = draw(epd, read_page(page), polarity, "full")
        print("page %d full partials %d ms %d" % (page, partials, ms))
        while True:
            page = page + wait_delta()
            if page < 0:
                page = 0
            if page >= page_count:
                page = page_count - 1
            kind, partials = plan(partials, every)
            ms = draw(epd, read_page(page), polarity, kind)
            print("page %d %s partials %d ms %d" % (page, kind, partials, ms))
    except KeyboardInterrupt:
        print("stopped")
    finally:
        epd.sleep()


def header_fields(stream, path):
    handle = open(path, "rb")
    try:
        raw = stream["read_exact"](handle, 72)
        fields = stream["struct"].unpack_from(stream["HEADER"], raw, 0)
    finally:
        handle.close()
    return fields


def main():
    stream = stream_namespace()
    if stream["mount"]() is False:
        return
    path = stream["choose_book"]()
    if not path:
        return
    fields = header_fields(stream, path)
    page_count = fields[10]
    polarity = fields[6]
    print("pages %d polarity %d" % (page_count, polarity))
    raw = ask("page N, 0-based [0]:")
    page = 0 if raw == "" else int(raw)
    raw = ask("full every K partials [5]")
    every = 5 if raw == "" else int(raw)
    if every < 1:
        every = 1
    prev = Pin(PREV, Pin.IN, Pin.PULL_UP)
    nxt = Pin(NEXT, Pin.IN, Pin.PULL_UP)

    def read_page(number):
        page_bytes, _read_ms, _decode_ms, _crc = stream["read_decoded"](path, number)
        return page_bytes

    def wait_delta():
        return wait_turn(prev, nxt, time.sleep_ms)

    epd = epd75.EPD()
    print("next GP26, prev GP14. Ctrl-C stops.")
    run_turns(epd, read_page, wait_delta, page, page_count, polarity, every)


main()
