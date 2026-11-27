# Waveshare 7.5in V2 driver plus a full refresh every N partials.
# Command sequence follows bench/pico/epd75.py.
# EPBK stores 1 = black. A full refresh writes those bytes to command 0x13
# unchanged. A partial refresh inverts them: Waveshare's Python
# display_Partial sends ~getbuffer to 0x13.
# Command 0x10 (old data, full refresh only) gets each byte inverted,
# which is 1 = white in the Waveshare framebuffer.

# Status glyphs are the ASCII range of Terminus 16 (8x16), unmodified.
# Copyright (C) 2020 Dimitar Toshkov Zhekov, SIL Open Font License 1.1,
# with Reserved Font Name "Terminus Font". License: renderer/fonts/Terminus-OFL.txt.

WIDTH = 800
HEIGHT = 480
ROW = 100
PAGE = ROW * HEIGHT

FONT = bytes.fromhex(
    "0000000000000000000000000000000000001010101010101000101000000000002424240000"
    "0000000000000000000000002424247e24247e242424000000000010107c9290907c1212927c"
    "101000000000649468081010202c524c00000000000018242418304a4444443a000000000010"
    "1010000000000000000000000000000008102020202020201008000000000000201008080808"
    "0808102000000000000000000024187e1824000000000000000000000010107c101000000000"
    "000000000000000000000000101020000000000000000000007e000000000000000000000000"
    "0000000000001010000000000000040408081010202040400000000000003c4242464a526242"
    "423c0000000000000818280808080808083e0000000000003c42420204081020407e00000000"
    "00003c4242021c020242423c00000000000002060a1222427e0202020000000000007e404040"
    "7c020202423c0000000000001c2040407c424242423c0000000000007e020204040808101010"
    "0000000000003c4242423c424242423c0000000000003c424242423e02020438000000000000"
    "0000001010000000101000000000000000000010100000001010200000000000000408102040"
    "201008040000000000000000007e00007e000000000000000000004020100804081020400000"
    "000000003c4242420408080008080000000000007c829ea2a2a2a69a807e0000000000003c42"
    "4242427e424242420000000000007c4242427c424242427c0000000000003c42424040404042"
    "423c000000000000784442424242424244780000000000007e40404078404040407e00000000"
    "00007e4040407840404040400000000000003c424240404e4242423c00000000000042424242"
    "7e4242424242000000000000381010101010101010380000000000000e040404040404444438"
    "000000000000424448506060504844420000000000004040404040404040407e000000000000"
    "82c6aa9292828282828200000000000042424262524a464242420000000000003c4242424242"
    "4242423c0000000000007c424242427c404040400000000000003c424242424242424a3c0200"
    "000000007c424242427c504844420000000000003c4240403c020242423c000000000000fe10"
    "10101010101010100000000000004242424242424242423c0000000000004242424242242424"
    "181800000000000082828282829292aac6820000000000004242242418182424424200000000"
    "0000828244442810101010100000000000007e02020408102040407e00000000000038202020"
    "2020202020380000000000004040202010100808040400000000000038080808080808080838"
    "0000000000102844000000000000000000000000000000000000000000000000007e00001008"
    "000000000000000000000000000000000000003c023e4242423e0000000000004040407c4242"
    "4242427c0000000000000000003c42404040423c0000000000000202023e42424242423e0000"
    "000000000000003c42427e40403c0000000000000e10107c1010101010100000000000000000"
    "003e42424242423e02023c0000004040407c4242424242420000000000001010003010101010"
    "10380000000000000404000c0404040404044444380000004040404244487048444200000000"
    "000030101010101010101038000000000000000000fc9292929292920000000000000000007c"
    "4242424242420000000000000000003c42424242423c0000000000000000007c42424242427c"
    "4040400000000000003e42424242423e0202020000000000005e604040404040000000000000"
    "0000003e40403c02027c0000000000001010107c10101010100e000000000000000000424242"
    "4242423e000000000000000000424242242418180000000000000000008282929292927c0000"
    "00000000000000424224182442420000000000000000004242424242423e02023c0000000000"
    "007e04081020407e0000000000000c10101020101010100c0000000000001010101010101010"
    "101000000000000030080808040808080830000000000062928c000000000000000000000000"
)


def plan(partials, every):
    """Return (kind, new_partials). A full refresh runs every `every` partials.

    partials is how many partials have happened since the last full refresh.
    When partials >= every the next refresh is full and the counter returns to 0.
    """
    if partials >= every:
        return "full", 0
    return "partial", partials + 1


def _glyph(ch):
    code = ord(ch)
    if code < 32 or code > 126:
        code = 32
    start = (code - 32) * 16
    return FONT[start:start + 16]


def set_pixel(buf, x, y):
    if x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT:
        return
    index = y * ROW + (x >> 3)
    buf[index] |= 0x80 >> (x & 7)


def draw_text(buf, text, x, y):
    for ch in text:
        glyph = _glyph(ch)
        for row, bits in enumerate(glyph):
            yy = y + row
            if yy >= HEIGHT:
                break
            for col in range(8):
                if bits & (0x80 >> col):
                    set_pixel(buf, x + col, yy)
        x += 8
        if x >= WIDTH:
            break


def clear_rows(buf, y, height):
    start = y * ROW
    end = min(PAGE, (y + height) * ROW)
    for index in range(start, end):
        buf[index] = 0


def battery_text(reading):
    percent = reading.get("percent")
    if percent is None:
        return "%.2fV" % reading["voltage"]
    return "%d%%" % int(percent)


def paint_status(buf, page, count, reading):
    """White strip along the bottom, then page and battery text."""
    clear_rows(buf, HEIGHT - 16, 16)
    label = "%d/%d  %s" % (page + 1, count, battery_text(reading))
    draw_text(buf, label, 8, HEIGHT - 16)


def menu_image(lines, index, title="Menu"):
    buf = bytearray(PAGE)
    draw_text(buf, title, 16, 8)
    y = 32
    for row, line in enumerate(lines):
        prefix = "> " if row == index else "  "
        draw_text(buf, (prefix + line)[:48], 16, y)
        y += 20
        if y >= HEIGHT - 16:
            break
    return buf


def low_battery_image(reading):
    buf = bytearray(PAGE)
    draw_text(buf, "low battery", 16, 200)
    draw_text(buf, battery_text(reading), 16, 220)
    return buf


def message_image(text):
    buf = bytearray(PAGE)
    draw_text(buf, text[:48], 16, 200)
    return buf


class Panel:
    def __init__(self, hw, every=10):
        self.hw = hw
        self.every = every
        self.last_kind = None
        self.last_image = None

    def _cmd(self, command):
        self.hw.pin_value("panel_dc", 0)
        self.hw.pin_value("panel_cs", 0)
        self.hw.spi_write("panel", bytes((command,)))
        self.hw.pin_value("panel_cs", 1)

    def _data(self, value):
        self.hw.pin_value("panel_dc", 1)
        self.hw.pin_value("panel_cs", 0)
        self.hw.spi_write("panel", bytes((value,)))
        self.hw.pin_value("panel_cs", 1)

    def _bytes(self, buf):
        self.hw.pin_value("panel_dc", 1)
        self.hw.pin_value("panel_cs", 0)
        self.hw.spi_write("panel", buf)
        self.hw.pin_value("panel_cs", 1)

    def _wait_ready(self):
        for _ in range(10000):
            if self.hw.pin_value("panel_busy") != 0:
                self.hw.sleep_ms(20)
                return
            self._cmd(0x71)
            self.hw.sleep_ms(20)

    def _refresh(self):
        t0 = self.hw.ticks_ms()
        self._cmd(0x12)
        self.hw.sleep_ms(100)
        self._wait_ready()
        self.hw.sleep_ms(20)
        return self.hw.ticks_ms() - t0

    def _reset(self):
        self.hw.pin_value("panel_rst", 1)
        self.hw.sleep_ms(50)
        self.hw.pin_value("panel_rst", 0)
        self.hw.sleep_ms(2)
        self.hw.pin_value("panel_rst", 1)
        self.hw.sleep_ms(50)

    def init(self):
        self._reset()
        self._cmd(0x06)
        self._data(0x17)
        self._data(0x17)
        self._data(0x28)
        self._data(0x17)
        self._cmd(0x01)
        self._data(0x07)
        self._data(0x07)
        self._data(0x28)
        self._data(0x17)
        self._cmd(0x04)
        self.hw.sleep_ms(100)
        self._wait_ready()
        self._cmd(0x00)
        self._data(0x1F)
        self._cmd(0x61)
        self._data(0x03)
        self._data(0x20)
        self._data(0x01)
        self._data(0xE0)
        self._cmd(0x15)
        self._data(0x00)
        self._cmd(0x50)
        self._data(0x10)
        self._data(0x07)
        self._cmd(0x60)
        self._data(0x22)
        self.hw.panel_mode = "full"

    def init_part(self):
        self._reset()
        self._cmd(0x00)
        self._data(0x1F)
        self._cmd(0x04)
        self.hw.sleep_ms(100)
        self._wait_ready()
        self._cmd(0xE0)
        self._data(0x02)
        self._cmd(0xE5)
        self._data(0x6E)
        self.hw.panel_mode = "partial"

    def _rows(self, image, invert):
        for y in range(HEIGHT):
            part = image[y * ROW:(y + 1) * ROW]
            if invert:
                part = bytes(byte ^ 0xFF for byte in part)
            self._bytes(part)

    def _full(self, image):
        if getattr(self.hw, "panel_mode", None) != "full":
            self.init()
        self._cmd(0x10)
        self._rows(image, True)
        self._cmd(0x13)
        self._rows(image, False)
        self._refresh()
        self.hw.panel_mode = "full"
        self.hw.panel_awake = True

    def _partial(self, image):
        if getattr(self.hw, "panel_mode", None) != "partial":
            self.init_part()
        # epd7in5_V2 display_Partial: CDI 0xA9 here, not in init_part.
        self._cmd(0x50)
        self._data(0xA9)
        self._data(0x07)
        self._cmd(0x91)
        self._cmd(0x90)
        self._data(0x00)
        self._data(0x00)
        self._data(0x03)
        self._data(0x1F)
        self._data(0x00)
        self._data(0x00)
        self._data(0x01)
        self._data(0xDF)
        self._data(0x01)
        self._cmd(0x13)
        self._rows(image, True)
        self._refresh()
        self.hw.panel_mode = "partial"
        self.hw.panel_awake = True

    def show(self, image, partials):
        if len(image) != PAGE:
            raise ValueError("page")
        kind, nxt = plan(partials, self.every)
        self.last_kind = kind
        self.last_image = bytes(image)
        if kind == "full":
            self._full(image)
        else:
            self._partial(image)
        return nxt

    def sleep(self):
        if not getattr(self.hw, "panel_awake", False):
            return
        self._cmd(0x50)
        self._data(0xF7)
        self._cmd(0x02)
        self._wait_ready()
        self._cmd(0x07)
        self._data(0xA5)
        self.hw.panel_mode = None
        self.hw.panel_awake = False
