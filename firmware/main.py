# Book list, then pages. Timed lightsleep only while the cover is closed.

import json
import os
import struct

PAGE = 48000
WIDTH = 800
HEIGHT = 480
PORTRAIT_W = 480
PORTRAIT_H = 800
PORTRAIT_ROW = PORTRAIT_W // 8
FULL_EVERY = 10
HEADER = "<4sHHHHBBBBB3xIIIIIIII16s"
ENTRY = "<IIIIIBBH"
BUTTONS = (("next", 26), ("prev", 14), ("menu", 20), ("back", 21))
REED_GP = 7
USB_GP = 6
GAUGE_ADDR = 0x36
REG_SOC = 0x04
SDA_GP = 4
SCL_GP = 5
LABEL_Y = 8
LABEL_MARGIN = 8
LABEL_GAP = 8
GLYPH = 8
# Same one-hour timeout as bench/pico/03_buttons_sleep.py. No argument would
# enter dormant mode and would not wake on these pins.
SLEEP_MS = 3600000
EARLY_MS = 50
SETTLE_MS = 200
COVER_POLL_MS = 50
DEBOUNCE_MS = 20
pressed = {"name": None}


def _packbits_py(src, dst):
    """Host PackBits. The device uses the viper loop from bench 02_sd_stream.py."""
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


try:
    import micropython

    @micropython.viper
    def _packbits_viper(src, dst) -> int:
        # Same decoder as bench/pico/02_sd_stream.py. A Python walk of a
        # text page is about a second and a half on the Pico.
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

    @micropython.viper
    def _invert_into(src: ptr8, dst: ptr8):
        i: int = 0
        while i < 48000:
            dst[i] = (src[i] ^ 0xFF) & 0xFF
            i += 1
except ImportError:
    _packbits_viper = None
    _invert_into = None


def packbits_into(src, dst):
    if _packbits_viper is not None:
        if _packbits_viper(src, dst) != len(dst):
            raise ValueError("decoded %d, expected %d" % (0, len(dst)))
        return
    _packbits_py(src, dst)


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


def _join(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def load_full_every(root):
    """full_every from /sd/config.json. Never writes the file."""
    try:
        handle = open(_join(root, "config.json"), "rb")
        try:
            data = json.loads(handle.read().decode("utf-8"))
        finally:
            handle.close()
        if isinstance(data, dict) and "full_every" in data:
            value = data["full_every"]
            if isinstance(value, int) and not isinstance(value, bool) and value >= 1:
                return value
    except KeyboardInterrupt:
        raise
    except Exception:
        pass
    print("full_every %d" % FULL_EVERY)
    return FULL_EVERY


def load_state(root, names):
    """(cursor, book, page) from state.json. A missing file is page 0.

    A bad file or a book that is not in the list prints one line and is ignored.
    """
    path = _join(root, "state.json")
    try:
        handle = open(path, "rb")
    except OSError:
        return 0, "", 0
    try:
        try:
            data = json.loads(handle.read().decode("utf-8"))
        except KeyboardInterrupt:
            raise
        except Exception:
            print("state ignored")
            return 0, "", 0
    finally:
        handle.close()
    book = data.get("book") if isinstance(data, dict) else None
    page = data.get("page") if isinstance(data, dict) else None
    if (
        not isinstance(book, str)
        or book not in names
        or isinstance(page, bool)
        or not isinstance(page, int)
        or page < 0
    ):
        print("state ignored")
        return 0, "", 0
    return names.index(book), book, page


def save_state(root, book, page):
    """Replace state.json. A crash leaves the previous file or no file."""
    path = _join(root, "state.json")
    tmp = path + ".tmp"
    handle = open(tmp, "w")
    try:
        handle.write(json.dumps({"book": book, "page": page}))
    finally:
        handle.close()
    try:
        os.remove(path)
    except OSError:
        pass
    os.rename(tmp, path)


def plan(partials, every):
    """After a full, partials is 0. The next `every` draws are partials."""
    if partials >= every:
        return "full", 0
    return "partial", partials + 1


def partial_image(page, polarity):
    """Same bytes 02 sends to display_partial. Polarity 1 is inverted once.

    A Python walk of the 48000 bytes is about half a second on the Pico.
    """
    if polarity != 1:
        return page
    if _invert_into is not None and len(page) == PAGE:
        dst = bytearray(PAGE)
        _invert_into(page, dst)
        return dst
    return bytes(b ^ 0xFF for b in page)


def charge_label(soc):
    """Nearest integer percent, clamped. Same SOC scale as bench 04_gauge.py."""
    n = int(soc + 0.5)
    if n < 0:
        n = 0
    elif n > 100:
        n = 100
    return "%d%%" % n


def vsys_label(raw):
    """Volts from an ADC3 sample. Same scale as bench 04_gauge.py."""
    volts = raw * 3 * 3.3 / 65535
    return "%.2fV" % volts


def book_caption(name):
    """File name with one trailing .epbk removed."""
    if name.lower().endswith(".epbk"):
        return name[:-5]
    return name


def clip_caption(caption, battery):
    """Keep the name clear of the battery label, with an 8 px gap."""
    if not caption:
        return ""
    batt_w = GLYPH * len(battery) if battery else 0
    right = PORTRAIT_W - LABEL_MARGIN
    if battery:
        right -= batt_w + LABEL_GAP
    room = (right - LABEL_MARGIN) // GLYPH
    if room <= 0:
        return ""
    if len(caption) <= room:
        return caption
    if room <= 3:
        return caption[:room]
    return caption[:room - 3] + "..."


def battery_from(read_soc, read_vsys):
    """SOC label, or the VSYS label when the gauge read fails."""
    try:
        return read_soc()
    except KeyboardInterrupt:
        raise
    except Exception:
        pass
    try:
        return read_vsys()
    except KeyboardInterrupt:
        raise
    except Exception:
        return ""


def sample_vsys(pin, read_u16, high, mode):
    """Drive the pin so ADC3 can be read, then restore its level."""
    level = pin.value()
    pin.init(mode=mode, value=high)
    try:
        return read_u16()
    finally:
        pin.init(mode=mode, value=level)


def battery_text():
    """Charge from the gauge, or VSYS volts. Empty when both reads fail."""
    def read_soc():
        from machine import I2C, Pin
        i2c = I2C(0, sda=Pin(SDA_GP), scl=Pin(SCL_GP), freq=100000)
        raw = i2c.readfrom_mem(GAUGE_ADDR, REG_SOC, 2)
        value = (raw[0] << 8) | raw[1]
        return charge_label(value / 256.0)

    def read_vsys():
        from machine import ADC, Pin
        pin = Pin(25)
        raw = sample_vsys(pin, lambda: ADC(29).read_u16(), 1, Pin.OUT)
        return vsys_label(raw)

    return battery_from(read_soc, read_vsys)


def _native_bit(buf, px, py, ones):
    """Write one portrait pixel into the panel buffer. Same map as rotate270."""
    nx = (PORTRAIT_H - 1) - py
    ny = px
    index = ny * (WIDTH // 8) + (nx >> 3)
    mask = 1 << (7 - (nx & 7))
    if ones:
        buf[index] |= mask
    else:
        buf[index] &= (mask ^ 0xFF)


def _glyph_ink(text):
    """Ink pixels of an 8 px string. None when there is no framebuf."""
    try:
        import framebuf
    except ImportError:
        return None
    width = GLYPH * len(text)
    row = width // 8
    buf = bytearray(row * GLYPH)
    fb = framebuf.FrameBuffer(buf, width, GLYPH, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.text(text, 0, 0, 0)
    pixels = []
    y = 0
    while y < GLYPH:
        x = 0
        while x < width:
            bit = (buf[y * row + (x >> 3)] >> (7 - (x & 7))) & 1
            if bit == 0:
                pixels.append((x, y))
            x += 1
        y += 1
    return pixels


def _paint_label(image, text, x, y, polarity):
    pixels = _glyph_ink(text)
    if not pixels:
        return
    paper = polarity != 1
    width = GLYPH * len(text)
    py = y
    while py < y + GLYPH:
        px = x
        while px < x + width:
            _native_bit(image, px, py, paper)
            px += 1
        py += 1
    ink = polarity == 1
    for dx, dy in pixels:
        _native_bit(image, x + dx, y + dy, ink)


def stamp(image, caption, battery, polarity):
    """Top margin in portrait space. The battery sits at the right."""
    battery = battery or ""
    caption = clip_caption(caption or "", battery)
    if caption:
        _paint_label(image, caption, LABEL_MARGIN, LABEL_Y, polarity)
    if battery:
        x = PORTRAIT_W - LABEL_MARGIN - GLYPH * len(battery)
        _paint_label(image, battery, x, LABEL_Y, polarity)


def draw(epd, page, polarity, kind, caption=""):
    """Same calls as 02_sd_stream.show_page. The returned ms is refresh() only.

    display_epbk and display do not call init(). display_partial leaves the
    controller in partial mode (partial LUT, CDI 0xA9, partial_on set). A
    later full has to call init() first, or 0x12 is a partial refresh and
    0x13 is read as 1 = white.
    """
    stamp(page, caption, battery_text(), polarity)
    if kind == "full":
        epd.init()
        if polarity == 1:
            return epd.display_epbk(page)
        return epd.display(page)
    return epd.display_partial(partial_image(page, polarity), 0, 0, epd.width, epd.height)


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
        payload = bytearray(comp_len)
        got = handle.readinto(payload)
    finally:
        handle.close()
    if got != comp_len:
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


def page_count(path):
    """Page count from the header. Does not decode a page."""
    handle = open(path, "rb")
    try:
        raw = handle.read(72)
    finally:
        handle.close()
    if len(raw) < 72:
        raise ValueError("not an EPBK file")
    fields = struct.unpack_from(HEADER, raw, 0)
    if fields[0] != b"EPBK":
        raise ValueError("not an EPBK file")
    return fields[10]


def portrait_text(lines):
    """480x800, MSB first, 1 = white. Same layout the renderer rotates."""
    buf = bytearray(PORTRAIT_ROW * PORTRAIT_H)
    try:
        import framebuf
    except ImportError:
        return buf
    fb = framebuf.FrameBuffer(buf, PORTRAIT_W, PORTRAIT_H, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    y = 16
    for line in lines:
        fb.text(line, 16, y, 0)
        y += 16
    return buf


def _rotate270_py(src, dst):
    """Same mapping as the viper loop. Host tests run this one."""
    row_bytes = WIDTH // 8
    for y in range(HEIGHT):
        sbi = y >> 3
        sshift = 7 - (y & 7)
        row = y * row_bytes
        for x in range(WIDTH):
            sy = WIDTH - 1 - x
            if (src[sy * PORTRAIT_ROW + sbi] >> sshift) & 1:
                dst[row + (x >> 3)] |= 1 << (7 - (x & 7))


try:
    import micropython

    @micropython.viper
    def _rotate270_into(src: ptr8, dst: ptr8):
        # Literals only. 480x800 portrait, 60 bytes a row, into 800x480.
        # dest (x, y) is source (y, 799 - x). A Python loop here takes a
        # few seconds on the Pico, so a press looks ignored until it ends.
        y: int = 0
        while y < 480:
            sbi: int = y >> 3
            sshift: int = 7 - (y & 7)
            row: int = y * 100
            x: int = 0
            while x < 800:
                sy: int = 799 - x
                if (src[sy * 60 + sbi] >> sshift) & 1:
                    dx: int = row + (x >> 3)
                    dst[dx] = dst[dx] | (1 << (7 - (x & 7)))
                x += 1
            y += 1
except ImportError:
    def _rotate270_into(src, dst):
        _rotate270_py(src, dst)


def rotate270(src):
    """Portrait 480x800 to 800x480 in one pass.

    Renderer default: PIL ROTATE_90, then ROTATE_180. That is ROTATE_270.
    dest (x, y) is source (y, 799 - x). Stored pages are not passed through here.
    """
    dst = bytearray(PAGE)
    _rotate270_into(src, dst)
    return dst


def text_image(lines):
    return rotate270(portrait_text(lines))


def list_image(names, cursor):
    lines = []
    for i, name in enumerate(names):
        mark = ">" if i == cursor else " "
        lines.append("%s %s" % (mark, name))
    return text_image(lines)


def show_text(panel, text):
    draw(panel, text_image([text]), 0, "full")


def on_edge(name):
    def handler(_pin):
        if pressed["name"] is None:
            pressed["name"] = name
    return handler


def arm(pin, name, trigger):
    # Input and pull-up after any SPI claim, then the falling-edge latch.
    from machine import Pin
    pin.init(mode=Pin.IN, pull=Pin.PULL_UP)
    pin.irq(on_edge(name), trigger=trigger)
    return pin


def make_pins():
    from machine import Pin
    pins = []
    for name, gp in BUTTONS:
        pins.append((name, arm(Pin(gp, Pin.IN, Pin.PULL_UP), name, Pin.IRQ_FALLING)))
    return pins


def make_cover():
    """Reed GP7 with pull-up. USB-present GP6 has no pull. High means USB is in."""
    from machine import Pin
    reed = Pin(REED_GP, Pin.IN, Pin.PULL_UP)
    usb = Pin(USB_GP, Pin.IN)
    return reed, usb


def poll(pins, last):
    """20 ms wait. A latched falling edge wins, even if the pin is high again.

    The latch is cleared before returning. With no latch, a 1-to-0 sample
    is one press, including a long hold. A later sample of the same low
    pin is not a second press.
    """
    import time
    time.sleep_ms(20)
    latched = pressed["name"]
    if latched is not None:
        pressed["name"] = None
        for name, pin in pins:
            last[name] = pin.value()
        return latched
    found = None
    for name, pin in pins:
        level = pin.value()
        if last[name] != 0 and level == 0 and found is None:
            found = name
        last[name] = level
    # An edge during this sample is the same press, so clear it here.
    extra = pressed["name"]
    if extra is not None:
        pressed["name"] = None
        if found is None:
            found = extra
    return found


def _remember(pins, reed, last):
    for name, pin in pins:
        last[name] = pin.value()
    last["reed"] = reed.value()


def _fresh_low(pins, last):
    """A button that is low now and was not already held."""
    for name, pin in pins:
        if pin.value() == 0 and last.get(name, 1) != 0:
            return name
    return None


def _wake_button(pins, last):
    """A new low. A release is stored so the same hold is not a second press."""
    found = None
    for name, pin in pins:
        level = pin.value()
        if level == 0 and last.get(name, 1) != 0 and found is None:
            found = name
        elif level != 0:
            last[name] = level
    return found


def _arm_reed(reed, handler):
    """Arm the edge that leaves the level just read. A held level is not a wake."""
    from machine import Pin
    reed.init(mode=Pin.IN, pull=Pin.PULL_UP)
    if reed.value() == 0:
        trigger = Pin.IRQ_RISING
    else:
        trigger = Pin.IRQ_FALLING
    reed.irq(handler, trigger=trigger)


def wait_closed(pins, reed, usb, last, lightsleep=None, sleep_ms=None, ticks_ms=None, ticks_diff=None):
    """Wait until the cover opens, a button is low, or one hour passes.

    lightsleep is always called with one positive timeout. The latched IRQ
    name is not a press: the pin has to be low after 20 ms. A low reed is
    not a button. A return in under EARLY_MS with no edge polls for the rest
    of this hour. USB present does the same poll and does not call lightsleep.
    """
    import time
    from machine import Pin
    if lightsleep is None:
        import machine
        lightsleep = machine.lightsleep
    if sleep_ms is None:
        sleep_ms = time.sleep_ms
    if ticks_ms is None:
        ticks_ms = time.ticks_ms
    if ticks_diff is None:
        ticks_diff = time.ticks_diff

    hit = {"edge": False}

    def on_reed(_pin):
        hit["edge"] = True

    for name, pin in pins:
        arm(pin, name, Pin.IRQ_FALLING)
    _arm_reed(reed, on_reed)
    sleep_ms(SETTLE_MS)
    pressed["name"] = None
    hit["edge"] = False
    print("cover closed")
    t0 = ticks_ms()
    polling = False
    while ticks_diff(ticks_ms(), t0) < SLEEP_MS:
        remain = SLEEP_MS - ticks_diff(ticks_ms(), t0)
        if remain <= 1:
            break
        slept = None
        if polling or usb.value() == 1:
            if not polling:
                print("polling")
                polling = True
            step = COVER_POLL_MS if remain > COVER_POLL_MS else remain
            sleep_ms(step)
        else:
            before = ticks_ms()
            lightsleep(remain)
            slept = ticks_diff(ticks_ms(), before)
            sleep_ms(DEBOUNCE_MS)
        edge = pressed["name"] is not None or hit["edge"]
        pressed["name"] = None
        hit["edge"] = False
        if reed.value() == 1:
            _remember(pins, reed, last)
            return "cover", None
        button = _wake_button(pins, last)
        if button is not None:
            _remember(pins, reed, last)
            return "button", button
        if slept is not None and slept < EARLY_MS and not edge:
            if not polling:
                print("polling")
            polling = True
    _remember(pins, reed, last)
    return "timeout", None


def _paint(panel, root, names, cursor, view, book, page, screens, kind):
    if view == "list":
        if names:
            image = list_image(names, cursor)
            shown = (names[cursor], None)
        else:
            image = text_image(["no books"])
            shown = ("", None)
        polarity = 0
    else:
        image, polarity, _count = read_page(_join(root, book), page)
        shown = (book, page)
    caption = book_caption(book) if view == "page" else ""
    draw(panel, image, polarity, kind, caption)
    if screens is not None:
        screens.append(shown)


def _press(names, cursor, view, book, page, count, key, remembered=None):
    if view == "list":
        if key == "next" and names and cursor < len(names) - 1:
            return cursor + 1, view, book, page, count, True
        if key == "prev" and cursor > 0:
            return cursor - 1, view, book, page, count, True
        if key == "menu" and names:
            chosen = names[cursor]
            open_page = 0
            if remembered is not None and remembered[0] == chosen:
                open_page = remembered[1]
            return cursor, "page", chosen, open_page, 0, True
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
        pressed["name"] = None
        pins = make_pins()
        reed, usb = make_cover()
        last = {}
        for name, pin in pins:
            last[name] = pin.value()
    every = load_full_every(root)
    names = list_books(root)
    cursor, saved_book, saved_page = load_state(root, names)
    view = "list"
    book = ""
    page = 0
    count = 0
    partials = 0
    panel_asleep = False
    _paint(panel, root, names, cursor, view, book, page, screens, "full")
    while True:
        from_sleep = False
        if presses is not None:
            if not presses:
                return
            key = presses.pop(0)
        elif reed.value() == 0 and pressed["name"] is None and _fresh_low(pins, last) is None:
            # The controller is already off across a timeout. Sleeping it
            # again waits on BUSY and does not return.
            if not panel_asleep:
                panel.sleep()
                panel_asleep = True
            reason, key = wait_closed(pins, reed, usb, last)
            if reason == "timeout":
                continue
            if reason == "cover":
                partials = 0
                _paint(panel, root, names, cursor, view, book, page, screens, "full")
                panel_asleep = False
                continue
            from_sleep = True
        else:
            key = poll(pins, last)
            if key is None:
                continue
        prev_view = view
        cursor, view, book, page, count, changed = _press(
            names, cursor, view, book, page, count, key,
            (saved_book, saved_page))
        if not changed:
            if from_sleep:
                partials = 0
                _paint(panel, root, names, cursor, view, book, page, screens, "full")
                panel_asleep = False
            continue
        if view == "page" and prev_view != "page":
            count = page_count(_join(root, book))
            if page < 0 or page >= count:
                page = 0
            partials = 0
            _paint(panel, root, names, cursor, view, book, page, screens, "full")
            save_state(root, book, page)
            saved_book, saved_page = book, page
        elif view == "list" and prev_view == "page":
            _paint(panel, root, names, cursor, view, book, page, screens, "full")
        elif view == "page":
            if from_sleep:
                partials = 0
                kind = "full"
            else:
                kind, partials = plan(partials, every)
            _paint(panel, root, names, cursor, view, book, page, screens, kind)
            save_state(root, book, page)
            saved_book, saved_page = book, page
        else:
            kind = "full" if from_sleep else "partial"
            _paint(panel, root, names, cursor, view, book, page, screens, kind)
        panel_asleep = False


def main():
    run()


if __name__ == "__main__":
    main()
