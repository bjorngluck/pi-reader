# Boot guard. Later prompts count boots, revert, and read held buttons here.
# This module does not import the reader. A normal boot does not draw.

holds = []


def boot(root="/sd"):
    """Boot-time hook. A failure is contained so the reader still starts."""
    try:
        note(root)
        holds[:] = held()
    except Exception:
        return


def note(root="/sd"):
    """Count this boot when the card is already mounted. Otherwise leave it."""
    import os
    try:
        os.listdir(root)
    except OSError:
        return 0
    slash = "" if root.endswith("/") else "/"
    path = root + slash + "boots.txt"
    count = 0
    try:
        handle = open(path)
        try:
            raw = handle.read().strip()
        finally:
            handle.close()
        if raw:
            count = int(raw)
    except (OSError, ValueError):
        count = 0
    if count < 0:
        count = 0
    count += 1
    handle = open(path, "w")
    try:
        handle.write("%d\n" % count)
    finally:
        handle.close()
    return count


def held():
    """Menu and Home that are down right now. This does not act on them."""
    from machine import Pin
    names = []
    for name, gp in (("menu", 20), ("home", 21)):
        if Pin(gp, Pin.IN, Pin.PULL_UP).value() == 0:
            names.append(name)
    return names


def revert(root="/sd"):
    """Placeholder. A later change restores the previous firmware."""
    return False


def line(text):
    """One line of text. The buffer is a single 8px row, then it is dropped.

    The panel commands live here so a broken reader driver cannot stop this.
    """
    import framebuf
    from machine import Pin, SPI
    import time
    width = 800
    row_bytes = width // 8
    height = 8
    buf = bytearray(row_bytes * height)
    view = framebuf.FrameBuffer(buf, width, height, framebuf.MONO_HLSB)
    view.fill(1)
    shown = text if isinstance(text, str) else ""
    if len(shown) > 90:
        shown = shown[:90]
    view.text(shown, 0, 0, 0)
    _paint(buf, row_bytes, height)
    return True


def _paint(buf, row_bytes, height):
    from machine import Pin, SPI
    import time
    clk = Pin(10, Pin.OUT, value=0)
    din = Pin(11, Pin.OUT, value=0)
    cs = Pin(9, Pin.OUT, value=0)
    dc = Pin(8, Pin.OUT, value=0)
    rst = Pin(12, Pin.OUT, value=0)
    busy = Pin(13, Pin.IN, Pin.PULL_UP)
    pwr = Pin(1, Pin.OUT, value=0)
    pwr.value(1)
    time.sleep_ms(50)
    spi = SPI(1, baudrate=4000000, polarity=0, phase=0, sck=clk, mosi=din, miso=None)
    dc = Pin(8, Pin.OUT, value=0)
    cs = Pin(9, Pin.OUT, value=1)

    def command(value):
        dc.value(0)
        cs.value(0)
        spi.write(bytearray((value,)))
        cs.value(1)

    def data(value):
        dc.value(1)
        cs.value(0)
        spi.write(bytearray((value,)))
        cs.value(1)

    def wait():
        if busy.value() != 0:
            time.sleep_ms(20)
            return
        start = time.ticks_ms()
        while busy.value() == 0:
            if time.ticks_diff(time.ticks_ms(), start) >= 2000:
                return
            time.sleep_ms(20)

    rst.value(1)
    time.sleep_ms(50)
    rst.value(0)
    time.sleep_ms(2)
    rst.value(1)
    time.sleep_ms(50)
    command(0x06)
    data(0x27)
    data(0x27)
    data(0x27)
    data(0x17)
    command(0x01)
    data(0x07)
    data(0x07)
    data(0x28)
    data(0x17)
    command(0x04)
    time.sleep_ms(100)
    wait()
    command(0x00)
    data(0x1F)
    command(0x61)
    data(0x03)
    data(0x20)
    data(0x01)
    data(0xE0)
    command(0x15)
    data(0x00)
    command(0x50)
    data(0x10)
    data(0x07)
    command(0x60)
    data(0x22)
    white = bytearray(row_bytes)
    scratch = bytearray(row_bytes)
    index = 0
    while index < row_bytes:
        white[index] = 0xFF
        index += 1

    def send_row(row, invert):
        if not invert:
            spi.write(row)
            return
        index = 0
        while index < row_bytes:
            scratch[index] = row[index] ^ 0xFF
            index += 1
        spi.write(scratch)

    def plane(invert):
        y = 0
        while y < 480:
            if y < height:
                send_row(buf[y * row_bytes:(y + 1) * row_bytes], invert)
            else:
                send_row(white, invert)
            y += 1

    dc.value(1)
    cs.value(0)
    command(0x10)
    dc.value(1)
    cs.value(0)
    plane(False)
    cs.value(1)
    command(0x13)
    dc.value(1)
    cs.value(0)
    plane(True)
    cs.value(1)
    command(0x12)
    time.sleep_ms(100)
    wait()
