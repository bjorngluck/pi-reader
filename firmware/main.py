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
BUTTONS = (("next", 26), ("prev", 14), ("menu", 20), ("home", 21))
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
MARK_W = 8
# Bit 7 is the left pixel. 'up' is arcs over a dot. 'ap' is a ring with a dot.
MARKS = {
    "up": (
        0b01111100,
        0b01000010,
        0b00111100,
        0b00100010,
        0b00011000,
        0b00001000,
        0b00000000,
        0b00000000,
    ),
    "ap": (
        0b00111000,
        0b01000100,
        0b10010010,
        0b10111010,
        0b10010010,
        0b01000100,
        0b00111000,
        0b00000000,
    ),
}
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
    """Mount /sd. Return True, or the error to print.

    Setup mounts the card before the book starts. A second mount is refused,
    so an existing /sd is already success.
    """
    try:
        os.listdir("/sd")
        return True
    except OSError:
        pass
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


def _mkdir(path):
    try:
        os.mkdir(path)
    except OSError:
        pass


def _replace_json(path, obj):
    """Write path via a temp file. A crash leaves the previous file or no file."""
    tmp = path + ".tmp"
    handle = open(tmp, "w")
    try:
        handle.write(json.dumps(obj))
    finally:
        handle.close()
    try:
        os.remove(path)
    except OSError:
        pass
    os.rename(tmp, path)


def _read_json(path):
    """Parsed JSON, None when missing, or 'bad' when the file is not JSON."""
    try:
        handle = open(path, "rb")
    except OSError:
        return None
    try:
        try:
            return json.loads(handle.read().decode("utf-8"))
        except KeyboardInterrupt:
            raise
        except Exception:
            return "bad"
    finally:
        handle.close()


def hex_id(raw):
    digits = "0123456789abcdef"
    out = ""
    for byte in raw:
        out += digits[byte >> 4] + digits[byte & 15]
    return out


def book_id(path):
    """32 lowercase hex digits. Header bytes 52..67."""
    handle = open(path, "rb")
    try:
        handle.seek(52)
        raw = handle.read(16)
    finally:
        handle.close()
    if len(raw) != 16:
        raise ValueError("book id")
    return hex_id(raw)


def _profile_path(root, name):
    return _join(_join(root, "profiles"), name + ".json")


def list_profiles(root):
    """Sorted profile names. An empty directory gains default.json."""
    folder = _join(root, "profiles")
    names = []
    try:
        found = os.listdir(folder)
    except OSError:
        found = []
    for name in found:
        if not name.lower().endswith(".json"):
            continue
        stem = name[:-5]
        if not stem or "/" in stem or "\\" in stem:
            continue
        names.append(stem)
    names = sorted(set(names))
    if not names:
        _mkdir(folder)
        _replace_json(_profile_path(root, "default"), {})
        names = ["default"]
    return names


def _good_entry(entry):
    if not isinstance(entry, dict):
        return False
    offset = entry.get("offset")
    size = entry.get("size_px")
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        return False
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        return False
    return True


def load_profile(root, name):
    """Book id to position. A missing file is empty and prints nothing."""
    data = _read_json(_profile_path(root, name))
    if data is None:
        return {}
    if data == "bad" or not isinstance(data, dict):
        print("profile ignored")
        return {}
    kept = {}
    for key, entry in data.items():
        if not _hex_key(key) or not _good_entry(entry):
            continue
        kept[key] = entry
    return kept


def _hex_key(key):
    if not isinstance(key, str) or len(key) != 32:
        return False
    for ch in key:
        if ch not in "0123456789abcdef":
            return False
    return True


def save_profile(root, name, profile):
    _mkdir(_join(root, "profiles"))
    _replace_json(_profile_path(root, name), profile)


def save_active(root, name, book="", page=None):
    """Active profile, the open file, and the page index in that file."""
    obj = {"profile": name}
    if book:
        obj["book"] = book
    if page is not None:
        obj["page"] = page
    _replace_json(_join(root, "state.json"), obj)


def save_place(root, profile_name, filename, page, size, book_key, offset, profile):
    """Remember this page under book_key. Other books in the file stay."""
    entry = profile.get(book_key)
    if not isinstance(entry, dict):
        entry = {}
    entry["offset"] = offset
    entry["size_px"] = size
    entry["page"] = page
    entry["last_read"] = 0
    profile[book_key] = entry
    save_profile(root, profile_name, profile)


def _known_names(files):
    known = {}
    for _title, pairs in files.items():
        for _size, name in pairs:
            known[name] = _size
    return known


def _saved_book(files, raw):
    book = raw.get("book") if isinstance(raw, dict) else None
    if isinstance(book, str) and book in _known_names(files):
        return book
    return ""


def _page_index(raw):
    if not isinstance(raw, dict):
        return None
    page = raw.get("page")
    if isinstance(page, bool) or not isinstance(page, int) or page < 0:
        return None
    return page


def load_reader_state(root, profiles, files):
    """(active name, profile dict, file, page index or None).

    Migrates an old file that has only book and page, and no profile name.
    """
    raw = _read_json(_join(root, "state.json"))
    fallback = "default" if "default" in profiles else profiles[0]
    if raw is None:
        save_active(root, fallback)
        return fallback, load_profile(root, fallback), "", None
    if raw == "bad" or not isinstance(raw, dict):
        print("state ignored")
        return profiles[0], load_profile(root, profiles[0]), "", None
    chosen = raw.get("profile")
    page = _page_index(raw)
    old_page = "profile" not in raw and isinstance(raw.get("book"), str) and page is not None
    if isinstance(chosen, str) and chosen in profiles and not old_page:
        return chosen, load_profile(root, chosen), _saved_book(files, raw), page
    if old_page:
        dest = "default"
        book = raw.get("book")
        if dest not in profiles:
            profiles.append(dest)
            profiles.sort()
        data = load_profile(root, dest)
        known = _known_names(files)
        used = None
        if book in known and _hex_key_ok_to_add(data):
            used = _migrate_book(root, data, book, page, known[book])
            save_profile(root, dest, data)
        kept = book if used is not None else ""
        save_active(root, dest, kept, used)
        return dest, data, kept, used
    print("state ignored")
    return profiles[0], load_profile(root, profiles[0]), "", None


def _hex_key_ok_to_add(data):
    return isinstance(data, dict)


def _migrate_book(root, data, book, page, size):
    path = _book_path(root, book)
    try:
        count = page_count(path)
        use = page if page < count else 0
        key = book_id(path)
    except KeyboardInterrupt:
        raise
    except Exception:
        return
    if key in data:
        return use
    data[key] = {
        "offset": start_char(path, use),
        "size_px": size,
        "page": use,
        "last_read": 0,
    }
    return use


def _places(profile, ids):
    """title -> (size_px, offset) for books this profile remembers."""
    found = {}
    reverse = {}
    for title, key in ids.items():
        reverse[key] = title
    for key, entry in profile.items():
        title = reverse.get(key)
        if title is None or not _good_entry(entry):
            continue
        found[title] = (entry["size_px"], entry["offset"], entry.get("page"))
    return found


def _title_ids(root, files):
    ids = {}
    for title, pairs in files.items():
        if not pairs:
            continue
        try:
            ids[title] = book_id(_book_path(root, pairs[0][1]))
        except KeyboardInterrupt:
            raise
        except Exception:
            pass
    return ids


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


def clip_caption(caption, battery, mark=""):
    """Keep the name clear of the battery label and the corner mark."""
    if not caption:
        return ""
    batt_w = GLYPH * len(battery) if battery else 0
    right = PORTRAIT_W - LABEL_MARGIN
    if battery:
        right -= batt_w + LABEL_GAP
    if mark in MARKS:
        right -= MARK_W + LABEL_GAP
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


def link_mark():
    """Corner mark from the radio, or empty when it is off."""
    try:
        import link
        found = link.mode()
    except Exception:
        return ""
    if found in MARKS:
        return found
    return ""


def _paint_mark(image, kind, x, y, polarity):
    rows = MARKS.get(kind)
    if not rows:
        return
    paper = polarity != 1
    ink = polarity == 1
    height = len(rows)
    py = y
    while py < y + height:
        px = x
        while px < x + MARK_W:
            _native_bit(image, px, py, paper)
            px += 1
        py += 1
    dy = 0
    for bits in rows:
        dx = 0
        while dx < MARK_W:
            if bits & (1 << (7 - dx)):
                _native_bit(image, x + dx, y + dy, ink)
            dx += 1
        dy += 1


def stamp(image, caption, battery, polarity, mark=""):
    """Top margin in portrait space. The battery sits at the right.

    A joined station or the setup radio draws its mark just left of the charge.
    """
    battery = battery or ""
    mark = mark if mark in MARKS else ""
    caption = clip_caption(caption or "", battery, mark)
    if caption:
        _paint_label(image, caption, LABEL_MARGIN, LABEL_Y, polarity)
    x = PORTRAIT_W - LABEL_MARGIN
    if battery:
        x -= GLYPH * len(battery)
        _paint_label(image, battery, x, LABEL_Y, polarity)
        x -= LABEL_GAP
    if mark:
        if battery:
            x -= MARK_W
        else:
            x = PORTRAIT_W - LABEL_MARGIN - MARK_W
        _paint_mark(image, mark, x, LABEL_Y, polarity)


def draw(epd, page, polarity, kind, caption=""):
    """Same calls as 02_sd_stream.show_page. The returned ms is refresh() only.

    display_epbk and display do not call init(). display_partial leaves the
    controller in partial mode (partial LUT, CDI 0xA9, partial_on set). A
    later full has to call init() first, or 0x12 is a partial refresh and
    0x13 is read as 1 = white.
    """
    stamp(page, caption, battery_text(), polarity, link_mark())
    if kind == "full":
        epd.init()
        if polarity == 1:
            return epd.display_epbk(page)
        return epd.display(page)
    return epd.display_partial(partial_image(page, polarity), 0, 0, epd.width, epd.height)


def parse_book_name(name):
    """(title, size) from `<title>.s<px>.epbk`, or None."""
    if not name.lower().endswith(".epbk"):
        return None
    stem = name[:-5]
    mark = stem.rfind(".s")
    if mark <= 0:
        return None
    digits = stem[mark + 2:]
    if not digits.isdigit():
        return None
    return stem[:mark], int(digits)


def _is_epbk_file(path):
    try:
        if os.stat(path)[0] & 0x4000:
            return False
    except OSError:
        return False
    try:
        handle = open(path, "rb")
    except OSError:
        return False
    try:
        return handle.read(4) == b"EPBK"
    finally:
        handle.close()


def list_library(root):
    """Sorted titles, and for each a list of (size, filename) sorted by size.

    One row per size. `s07` and `s7` are the same size; the first file name
    in sort order is the one that is kept. Unsized names and non-EPBK files
    are skipped.
    """
    folder = _join(root, "books")
    try:
        found = os.listdir(folder)
    except OSError:
        return [], {}
    prefix = folder if folder.endswith("/") else folder + "/"
    grouped = {}
    for name in found:
        parsed = parse_book_name(name)
        if parsed is None:
            continue
        title, size = parsed
        if not _is_epbk_file(prefix + name):
            continue
        grouped.setdefault(title, []).append((size, name))
    titles = sorted(grouped)
    files = {}
    for title in titles:
        pairs = grouped[title]
        pairs.sort()
        kept = []
        seen = {}
        for size, name in pairs:
            if size in seen:
                continue
            seen[size] = name
            kept.append((size, name))
        files[title] = kept
    return titles, files


def _book_path(root, name):
    return _join(_join(root, "books"), name)


def _page_table(path):
    """(count, table bytes) from the header. Does not decode a page."""
    handle = open(path, "rb")
    try:
        raw = handle.read(72)
        if len(raw) < 72:
            raise ValueError("not an EPBK file")
        fields = struct.unpack_from(HEADER, raw, 0)
        if fields[0] != b"EPBK":
            raise ValueError("not an EPBK file")
        count = fields[10]
        handle.seek(fields[11])
        blob = handle.read(count * 24)
    finally:
        handle.close()
    if len(blob) != count * 24:
        raise ValueError("page table")
    return count, blob


def start_char(path, page):
    """Code-point offset of the first character on this page. Out of range is 0."""
    count, blob = _page_table(path)
    if page < 0 or page >= count:
        return 0
    return struct.unpack_from(ENTRY, blob, page * 24)[4]


def page_for_char(path, offset):
    """Last page whose start_char is less than or equal to offset."""
    count, blob = _page_table(path)
    found = 0
    index = 0
    while index < count:
        if struct.unpack_from(ENTRY, blob, index * 24)[4] <= offset:
            found = index
        index += 1
    return found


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
        # Home wins over a second edge, so a confirm press cannot steal it.
        if pressed["name"] is None or name == "home":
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

    The latch is cleared before returning. An edge for a button that was
    still held is the bounce as it releases, not a second press. With no
    latch, a 1-to-0 sample is one press, including a long hold.
    """
    import time
    time.sleep_ms(20)
    latched = pressed["name"]
    if latched is not None:
        was = last.get(latched, 1)
        pressed["name"] = None
        level = 1
        for name, pin in pins:
            value = pin.value()
            if name == latched:
                level = value
            last[name] = value
        if was == 0:
            return None
        return latched
    found = None
    was = {}
    for name, pin in pins:
        was[name] = last.get(name, 1)
        level = pin.value()
        if was[name] != 0 and level == 0 and found is None:
            found = name
        last[name] = level
    # An edge during this sample is the same press, so clear it here.
    # An edge for a button that was still held is release bounce.
    extra = pressed["name"]
    if extra is not None:
        pressed["name"] = None
        if found is None and was.get(extra, 1) != 0:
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


def _paint(panel, root, profiles, profile_i, titles, files, title_i, size_i, view, book, page, screens, kind):
    caption = ""
    if view == "page":
        image, polarity, _count = read_page(_book_path(root, book), page)
        shown = (book, page)
        if titles:
            caption = titles[title_i]
    elif view == "profiles" and profiles:
        image = list_image(profiles, profile_i)
        shown = (profiles[profile_i], None)
        polarity = 0
    elif view == "sizes" and titles:
        pairs = files[titles[title_i]]
        rows = []
        for size, _name in pairs:
            rows.append("%d" % size)
        image = list_image(rows, size_i)
        shown = (titles[title_i], pairs[size_i][0])
        polarity = 0
    elif titles:
        image = list_image(titles, title_i)
        shown = (titles[title_i], None)
        polarity = 0
    else:
        image = text_image(["no books"])
        shown = ("", None)
        polarity = 0
    draw(panel, image, polarity, kind, caption)
    if screens is not None:
        screens.append(shown)


def _size_cursor(pairs, size):
    for i, (have, _name) in enumerate(pairs):
        if have == size:
            return i
    return 0


def _press(profiles, profile_i, titles, files, title_i, size_i, view, book, page, count, key, places, many):
    """Return profile, title, size, view, book, page, count, changed."""
    if view == "profiles":
        if key == "next" and profile_i < len(profiles) - 1:
            return profile_i + 1, title_i, size_i, view, book, page, count, True
        if key == "prev" and profile_i > 0:
            return profile_i - 1, title_i, size_i, view, book, page, count, True
        if key == "menu" and profiles:
            return profile_i, 0, 0, "titles", book, page, count, True
        return profile_i, title_i, size_i, view, book, page, count, False
    if view == "titles":
        if key == "home" and many:
            return profile_i, title_i, size_i, "profiles", book, page, count, True
        if key == "next" and titles and title_i < len(titles) - 1:
            return profile_i, title_i + 1, size_i, view, book, page, count, True
        if key == "prev" and title_i > 0:
            return profile_i, title_i - 1, size_i, view, book, page, count, True
        if key == "menu" and titles:
            pairs = files[titles[title_i]]
            picked = 0
            place = places.get(titles[title_i])
            if place is not None:
                picked = _size_cursor(pairs, place[0])
            return profile_i, title_i, picked, "sizes", book, page, count, True
        return profile_i, title_i, size_i, view, book, page, count, False
    if view == "sizes":
        pairs = files[titles[title_i]]
        if key == "home":
            top = "profiles" if many else "titles"
            return profile_i, title_i, size_i, top, book, page, count, True
        if key == "next" and size_i < len(pairs) - 1:
            return profile_i, title_i, size_i + 1, view, book, page, count, True
        if key == "prev" and size_i > 0:
            return profile_i, title_i, size_i - 1, view, book, page, count, True
        if key == "menu" and pairs:
            filename = pairs[size_i][1]
            return profile_i, title_i, size_i, "page", filename, 0, 0, True
        return profile_i, title_i, size_i, view, book, page, count, False
    if key == "home":
        top = "profiles" if many else "titles"
        return profile_i, title_i, size_i, top, book, page, count, True
    if key == "next" and page + 1 < count:
        return profile_i, title_i, size_i, view, book, page + 1, count, True
    if key == "prev" and page > 0:
        return profile_i, title_i, size_i, view, book, page - 1, count, True
    return profile_i, title_i, size_i, view, book, page, count, False


def _file_for_place(files, ids, book_key, size):
    """Filename for this book id at size, or the first size of that title."""
    for title, key in ids.items():
        if key != book_key:
            continue
        pairs = files.get(title) or []
        for have, name in pairs:
            if have == size:
                return name
        if pairs:
            return pairs[0][1]
    return ""


def _open_saved(root, titles, files, places, filename, saved_page=None):
    """(title index, size index, page, count) for a file saved last time.

    The page index wins. The character offset is only the fallback, because
    two early pages can share the same start_char.
    """
    parsed = parse_book_name(filename)
    if parsed is None or parsed[0] not in files:
        return None
    title = parsed[0]
    pairs = files[title]
    size_i = None
    for i, (_size, name) in enumerate(pairs):
        if name == filename:
            size_i = i
            break
    if size_i is None:
        return None
    path = _book_path(root, filename)
    place = places.get(title)
    page = None
    if saved_page is not None:
        page = saved_page
    elif place is not None and len(place) > 2 and isinstance(place[2], int) and not isinstance(place[2], bool):
        page = place[2]
    try:
        if page is None and place is not None:
            page = page_for_char(path, place[1])
        if page is None:
            page = 0
        count = page_count(path)
    except KeyboardInterrupt:
        raise
    except Exception:
        return None
    if count < 1:
        return None
    if page < 0 or page >= count:
        page = 0
    return titles.index(title), size_i, page, count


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
    titles, files = list_library(root)
    profiles = list_profiles(root)
    active, profile, resume, saved_page = load_reader_state(root, profiles, files)
    if active not in profiles:
        active = profiles[0]
        profile = load_profile(root, active)
        resume = ""
        saved_page = None
    profile_i = profiles.index(active)
    ids = _title_ids(root, files)
    places = _places(profile, ids)
    many = len(profiles) > 1
    title_i = 0
    size_i = 0
    view = "profiles" if many else "titles"
    book = ""
    page = 0
    count = 0
    if not many and not resume and len(profile) == 1:
        only = next(iter(profile))
        entry = profile[only]
        if _good_entry(entry):
            resume = _file_for_place(files, ids, only, entry["size_px"])
    if not many and resume:
        opened = _open_saved(root, titles, files, places, resume, saved_page)
        if opened is not None:
            title_i, size_i, page, count = opened
            book = resume
            view = "page"
    partials = 0
    panel_asleep = False

    def paint(kind):
        _paint(
            panel, root, profiles, profile_i, titles, files, title_i, size_i,
            view, book, page, screens, kind)

    def remember():
        path = _book_path(root, book)
        try:
            key = ids.get(titles[title_i])
            if not key:
                key = book_id(path)
                ids[titles[title_i]] = key
            offset = start_char(path, page)
        except KeyboardInterrupt:
            raise
        except Exception:
            return
        size = files[titles[title_i]][size_i][0]
        save_place(root, profiles[profile_i], book, page, size, key, offset, profile)
        save_active(root, profiles[profile_i], book, page)
        places[titles[title_i]] = (size, offset, page)

    paint("full")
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
                paint("partial")
                panel_asleep = False
                continue
            from_sleep = True
        else:
            key = poll(pins, last)
            if key is None:
                continue
        prev_view = view
        profile_i, title_i, size_i, view, book, page, count, changed = _press(
            profiles, profile_i, titles, files, title_i, size_i, view, book, page, count, key,
            places, many)
        if not changed:
            if from_sleep:
                paint("partial")
                panel_asleep = False
            continue
        if prev_view == "profiles" and view == "titles":
            active = profiles[profile_i]
            save_active(root, active)
            profile = load_profile(root, active)
            places = _places(profile, ids)
        if view == "page" and prev_view != "page":
            path = _book_path(root, book)
            place = places.get(titles[title_i]) if titles else None
            opening_size = files[titles[title_i]][size_i][0]
            page = 0
            if (
                place is not None
                and place[0] == opening_size
                and len(place) > 2
                and isinstance(place[2], int)
                and not isinstance(place[2], bool)
            ):
                page = place[2]
            elif place is not None:
                try:
                    page = page_for_char(path, place[1])
                except KeyboardInterrupt:
                    raise
                except Exception:
                    page = 0
            count = page_count(path)
            if page < 0 or page >= count:
                page = 0
            paint("partial")
            remember()
        elif prev_view == "page" and view != "page":
            paint("partial")
        elif view == "page":
            kind, partials = plan(partials, every)
            paint(kind)
            remember()
        else:
            kind = "full" if from_sleep else "partial"
            paint(kind)
        panel_asleep = False


def main():
    run()


if __name__ == "__main__":
    main()
