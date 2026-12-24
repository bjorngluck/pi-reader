# Book list, then pages. Timed lightsleep only while the cover is closed.

import json
import os
import struct
import time

import home

PAGE = 48000
WIDTH = 800
HEIGHT = 480
PORTRAIT_W = 480
PORTRAIT_H = 800
PORTRAIT_ROW = PORTRAIT_W // 8
FULL_EVERY = 10
IDLE_MS = 300000
HEADER = "<4sHHHHBBBBB3xIIIIIIII16s"
ENTRY = "<IIIIIBBH"
BUTTONS = (("next", 15), ("prev", 14), ("menu", 20), ("home", 21))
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
MENU_SCALE = 2
MENU_PAD_X = 16
MENU_PAD_Y = 12
MENU_GAP = 14
COVER_W = 184
COVER_H = 276
COVER_BYTES = 6348
MARK_W = 8
# Same 8px type as the battery number. A bitmap here never showed up.
MARK_TEXT = {"up": "Wi-Fi", "wait": "...", "ap": "AP", "down": "No", "send": "Sync"}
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
    "wait": (
        0b00000000,
        0b00011000,
        0b00111100,
        0b00111100,
        0b00011000,
        0b00000000,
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
EDGE_MS = 80
COVER_HOLD_MS = 3000
pressed = {"name": None}
_edge_at = {}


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
        # Same loop as bench/pico/02_sd_stream.py. A failure returns how many
        # bytes were written. A Python walk of a text page is about a second
        # and a half on the Pico.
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
                    return o
                if end_o > out_len:
                    return o
                while i < end_i:
                    dp[o] = int(sp[i]) & 0xff
                    i = i + 1
                    o = o + 1
            else:
                if c > 128:
                    if i >= n:
                        return o
                    run = 257 - c
                    end_o = o + run
                    if end_o > out_len:
                        return o
                    b = int(sp[i]) & 0xff
                    i = i + 1
                    while o < end_o:
                        dp[o] = b
                        o = o + 1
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
        got = _packbits_viper(src, dst)
        if got != len(dst):
            raise ValueError("decoded %d, expected %d" % (got, len(dst)))
        return
    _packbits_py(src, dst)


def _sector_ok(card):
    first = bytearray(512)
    second = bytearray(512)
    card.readblocks(0, first)
    card.readblocks(0, second)
    return first == second and first[510] == 0x55 and first[511] == 0xAA


def mount_sd():
    # Mount /sd. Return True, or the error to print.
    # Setup mounts the card before the book starts. A second mount is refused,
    # so an existing /sd is already success.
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
            card.init_spi(rate)
            try:
                if _sector_ok(card):
                    baud = rate
                    break
            except OSError:
                pass
        if baud is None:
            raise OSError("sd baud")
        os.mount(card, "/sd")
        sdcard.live()
    except KeyboardInterrupt:
        raise
    except Exception as exc:
        return exc
    return True


def _join(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def save_full_every(root, value):
    """Write full_every and keep every other key. Reject a value under 1."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        return False
    path = _join(root, "config.json")
    data = _read_json(path)
    if not isinstance(data, dict):
        data = {}
    data["full_every"] = value
    _replace_json(path, data)
    return True


def save_idle_min(root, value):
    """Write idle_min and keep every other key. Reject a value outside 1 to 30."""
    if (
        isinstance(value, bool) or not isinstance(value, int)
        or value < home.IDLE_MIN_MIN or value > home.IDLE_MIN_MAX
    ):
        return False
    path = _join(root, "config.json")
    data = _read_json(path)
    if not isinstance(data, dict):
        data = {}
    data["idle_min"] = value
    _replace_json(path, data)
    return True


def load_idle_min(root):
    """idle_min from config.json. Missing or bad uses the default. Prints nothing."""
    try:
        handle = open(_join(root, "config.json"), "rb")
        try:
            data = json.loads(handle.read().decode("utf-8"))
        finally:
            handle.close()
        if isinstance(data, dict) and "idle_min" in data:
            value = data["idle_min"]
            if (
                isinstance(value, int) and not isinstance(value, bool)
                and home.IDLE_MIN_MIN <= value <= home.IDLE_MIN_MAX
            ):
                return value
    except KeyboardInterrupt:
        raise
    except Exception:
        pass
    return IDLE_MS // 60000


def load_full_every(root):
    """full_every from /sd/config.json. Missing or bad uses the default."""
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


def _face_path(root, name):
    return _join(_join(root, "profiles"), name + ".pic")


def list_profiles(root):
    """Sorted profile names. default.json is created only when profiles/ is absent."""
    folder = _join(root, "profiles")
    try:
        found = os.listdir(folder)
    except OSError as exc:
        code = getattr(exc, "errno", None)
        if code is None and exc.args and isinstance(exc.args[0], int):
            code = exc.args[0]
        if code != 2:
            return []
        _mkdir(folder)
        _replace_json(_profile_path(root, "default"), {})
        return ["default"]
    names = []
    for name in found:
        if not name.lower().endswith(".json"):
            continue
        stem = name[:-5]
        if not stem or "/" in stem or "\\" in stem:
            continue
        names.append(stem)
    return sorted(set(names))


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
    """Update a profile file that is already on the card. A missing name is left absent."""
    path = _profile_path(root, name)
    try:
        os.stat(path)
    except OSError:
        return
    _replace_json(path, profile)


def card_bytes(root):
    """(free, total) from the card, or None when the space cannot be read."""
    try:
        st = os.statvfs(root)
    except OSError:
        return None
    fr = st[1] or st[0]
    return int(st[4] * fr), int(st[2] * fr)


def space_label(free):
    """Megabytes still free, for the first storage row."""
    if not isinstance(free, int) or isinstance(free, bool) or free < 0:
        return "Space unknown"
    return _size_label(free) + " free"


def storage_rows(root):
    """Free-space label, then one label per book. Names line up with the book rows."""
    space = card_bytes(root)
    free = space[0] if space else None
    rows = [space_label(free)]
    names = []
    titles, files = list_library(root)
    for title in titles:
        for _size, name in files[title]:
            try:
                nbytes = os.stat(_book_path(root, name))[6]
            except OSError:
                nbytes = 0
            rows.append("%s %s" % (title, _size_label(nbytes)))
            names.append(name)
    return rows, names


def _size_label(nbytes):
    """Bytes as MB, or GB from 1 GB up, one decimal."""
    if not isinstance(nbytes, int) or isinstance(nbytes, bool) or nbytes < 0:
        nbytes = 0
    if nbytes >= 1024 * 1024 * 1024:
        return "%.1f GB" % (nbytes / (1024 * 1024 * 1024))
    return "%.1f MB" % (nbytes / (1024 * 1024))


def drop_book(root, name):
    """Remove one book under /books and its id from every profile."""
    if not isinstance(name, str) or not name or "/" in name or "\\" in name:
        return False
    if name in (".", "..") or not name.lower().endswith(".epbk"):
        return False
    folder = _join(root, "books")
    path = _join(folder, name)
    prefix = folder if folder.endswith("/") else folder + "/"
    if not path.startswith(prefix) or path[len(prefix):] != name:
        return False
    key = ""
    try:
        key = book_id(path)
    except Exception:
        key = ""
    try:
        os.remove(path)
    except OSError:
        return False
    if _hex_key(key):
        _forget_book(root, key)
    return True


def _forget_book(root, key):
    for name in list_profiles(root):
        profile = load_profile(root, name)
        if key not in profile:
            continue
        del profile[key]
        save_profile(root, name, profile)


def save_active(root, name, book="", page=None):
    """Active profile, the open file, and the page index in that file."""
    obj = {"profile": name}
    if book:
        obj["book"] = book
    if page is not None:
        obj["page"] = page
    _replace_json(_join(root, "state.json"), obj)


def _read_time():
    """Unix time once the clock is set. Otherwise 0."""
    try:
        if time.gmtime()[0] < 2024:
            return 0
        return int(time.time())
    except Exception:
        return 0


def save_place(root, profile_name, filename, page, size, book_key, offset, profile):
    """Remember this page under book_key. Other books in the file stay."""
    entry = profile.get(book_key)
    if not isinstance(entry, dict):
        entry = {}
    prev = entry.get("last_read", 0)
    if isinstance(prev, bool) or not isinstance(prev, int) or prev < 0:
        prev = 0
    moved = entry.get("offset") != offset or entry.get("size_px") != size
    had = entry.get("page")
    if not isinstance(had, bool) and isinstance(had, int) and had != page:
        moved = True
    when = _read_time()
    if when == 0 and moved:
        # No date yet. The progress post fills the time in before it compares.
        entry["unset"] = 1
    elif when == 0:
        when = prev
    else:
        entry.pop("unset", None)
    entry["offset"] = offset
    entry["size_px"] = size
    entry["page"] = page
    entry["last_read"] = when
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


def _state_profile(root, profiles):
    """The active name in state.json when that profile is still on the card."""
    raw = _read_json(_join(root, "state.json"))
    if not isinstance(raw, dict):
        return ""
    name = raw.get("profile")
    if isinstance(name, str) and name in profiles:
        return name
    return ""


def load_reader_state(root, profiles, files):
    # (active name, profile dict, file, page index or None).
    # Migrates an old file that has only book and page, and no profile name,
    # into default when that file is already on the card.
    if not profiles:
        return "", {}, "", None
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
    if old_page and "default" in profiles:
        dest = "default"
        book = raw.get("book")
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
    # Same bytes 02 sends to display_partial. Polarity 1 is inverted once.
    # 
    # The decoded page is inverted in place. A second 48000-byte buffer is not
    # allocated. A Python walk of the 48000 bytes is about half a second on the Pico.
    # 
    if polarity != 1:
        return page
    if isinstance(page, bytearray) and len(page) == PAGE:
        if _invert_into is not None:
            _invert_into(page, page)
        else:
            i = 0
            while i < PAGE:
                page[i] = (page[i] ^ 0xFF) & 0xFF
                i += 1
        return page
    return bytes((b ^ 0xFF) & 0xFF for b in page)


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
    if mark in MARK_TEXT:
        right -= GLYPH * len(MARK_TEXT[mark]) + LABEL_GAP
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
    # Charge from the gauge. Empty when the gauge does not answer.
    # 
    # GP25 is the radio chip select and GP29 is its clock. A voltage read
    # takes those pins, and the station then stops finding the access point.
    # 
    try:
        from machine import I2C, Pin
        i2c = I2C(0, sda=Pin(SDA_GP), scl=Pin(SCL_GP), freq=100000)
        raw = i2c.readfrom_mem(GAUGE_ADDR, REG_SOC, 2)
        value = (raw[0] << 8) | raw[1]
        return charge_label(value / 256.0)
    except KeyboardInterrupt:
        raise
    except Exception:
        return ""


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
    if found in MARK_TEXT:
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
    # Top margin in portrait space. The battery sits at the right.
    # A joined station or the setup radio draws its mark just left of the charge.
    battery = battery or ""
    label = MARK_TEXT.get(mark, "")
    caption = clip_caption(caption or "", battery, mark if label else "")
    if caption:
        _paint_label(image, caption, LABEL_MARGIN, LABEL_Y, polarity)
    x = PORTRAIT_W - LABEL_MARGIN
    if battery:
        x -= GLYPH * len(battery)
        _paint_label(image, battery, x, LABEL_Y, polarity)
        x -= LABEL_GAP
    if label:
        x -= GLYPH * len(label)
        _paint_label(image, label, x, LABEL_Y, polarity)


def _ticks():
    fn = getattr(time, "ticks_ms", None)
    if fn is None:
        return 0
    return fn()


def _elapsed(now, then):
    fn = getattr(time, "ticks_diff", None)
    if fn is None:
        return now - then
    return fn(now, then)


def _cold(epd):
    """True when the rail is off or the panel still needs a full frame."""
    return getattr(epd, "needs_full", False) or not getattr(epd, "rail_on", True)


_panel_started = [False]


def draw(epd, page, polarity, kind, caption=""):
    # Same calls as 02_sd_stream.show_page. The returned ms is refresh() only.
    # display_epbk and display do not call init(). display_partial leaves the
    # controller in partial mode (partial LUT, CDI 0xA9, partial_on set). A
    # later full has to call init() first, or 0x12 is a partial refresh and
    # 0x13 is read as 1 = white. A paint does not deep-sleep. A power cycle is
    # a full init and a full refresh before any partial.
    if _cold(epd):
        kind = "full"
    just = getattr(epd, "fresh", False)
    if hasattr(epd, "fresh"):
        epd.fresh = False
    stamp(page, caption, battery_text(), polarity, link_mark())
    if kind == "full":
        _panel_started[0] = True
        if not getattr(epd, "rail_on", True) and hasattr(epd, "power_on"):
            epd.power_on()
            if hasattr(epd, "fresh"):
                epd.fresh = False
        elif not just:
            epd.init()
        if polarity == 1:
            shown = epd.display_epbk(page)
        else:
            shown = epd.display(page)
        if hasattr(epd, "needs_full"):
            epd.needs_full = False
        return shown
    image = partial_image(page, polarity)
    _panel_started[0] = True
    return epd.display_partial(image, 0, 0, epd.width, epd.height)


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
    # Sorted titles, and for each a list of (size, filename) sorted by size.
    # 
    # One row per size. `s07` and `s7` are the same size; the first file name
    # in sort order is the one that is kept. Unsized names and non-EPBK files
    # are skipped.
    # 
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
    # Code-point offset of the first character on this page. Out of range is 0.
    # 
    # One 24-byte index entry. The rest of the page index stays on the card, so a
    # page turn does not take the free gap the next page image needs.
    # 
    handle = open(path, "rb")
    try:
        raw = handle.read(72)
        if len(raw) < 72:
            raise ValueError("not an EPBK file")
        fields = struct.unpack_from(HEADER, raw, 0)
        if fields[0] != b"EPBK":
            raise ValueError("not an EPBK file")
        count = fields[10]
        if page < 0 or page >= count:
            return 0
        handle.seek(fields[11] + page * 24)
        entry = handle.read(24)
    finally:
        handle.close()
    if len(entry) != 24:
        raise ValueError("page table")
    return struct.unpack_from(ENTRY, entry, 0)[4]


def page_for_char(path, offset):
    # Last page whose start_char is less than or equal to offset.
    # 
    # One index entry at a time. Holding the whole table here takes the free gap
    # the page image needs, so the confirm that opens the book does nothing and
    # the next press is the one that draws.
    # 
    handle = open(path, "rb")
    try:
        raw = handle.read(72)
        if len(raw) < 72:
            raise ValueError("not an EPBK file")
        fields = struct.unpack_from(HEADER, raw, 0)
        if fields[0] != b"EPBK":
            raise ValueError("not an EPBK file")
        count = fields[10]
        table = fields[11]
        found = 0
        index = 0
        while index < count:
            take = count - index
            if take > 40:
                take = 40
            handle.seek(table + index * 24)
            blob = handle.read(take * 24)
            if len(blob) != take * 24:
                raise ValueError("page table")
            step = 0
            while step < take:
                if struct.unpack_from(ENTRY, blob, step * 24)[4] <= offset:
                    found = index + step
                step += 1
            index += take
    finally:
        handle.close()
    return found


def _page_parts(path, n):
    """Compressed page bytes, polarity, count, codec, and compressed length."""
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
    return payload, polarity, count, codec, comp_len


def _page_image(payload, codec):
    if codec == 0:
        if len(payload) != PAGE:
            raise ValueError("raw page length")
        return payload
    raise ValueError("codec")


def read_page(path, n):
    # Decoded page. The image buffer is taken before the compressed bytes.
    # A compressed page is about half of this buffer. Read first, it lands in the
    # only gap the image fits in, the draw fails, and the next press is the one
    # that turns the page. The same gap is what a menu or Settings confirm uses.
    page = bytearray(PAGE)
    payload, polarity, count, codec, comp_len = _page_parts(path, n)
    if codec != 1:
        return _page_image(payload, codec), polarity, count
    try:
        packbits_into(payload, page)
    except ValueError:
        payload = None
        payload, polarity, count, codec, comp_len = _page_parts(path, n)
        if codec != 1:
            return _page_image(payload, codec), polarity, count
        try:
            packbits_into(payload, page)
        except ValueError as exc:
            raise ValueError("%s compressed %d" % (exc, comp_len))
    payload = None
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


def _menu_fit(count, height):
    """Box height, gap, and how many rows fit in the portrait page."""
    text_h = GLYPH * MENU_SCALE
    box_h = text_h + MENU_PAD_Y * 2
    gap = MENU_GAP
    if count < 1:
        count = 1
    limit = height - 48
    total = count * box_h + (count - 1) * gap
    while total > limit and gap > 6 and count > 1:
        gap -= 2
        total = count * box_h + (count - 1) * gap
    rows = count
    while rows > 1:
        total = rows * box_h + (rows - 1) * gap
        if total <= limit:
            break
        rows -= 1
    return box_h, gap, rows


def menu_layout(names, cursor, width=PORTRAIT_W, height=PORTRAIT_H):
    # Centered boxes for a list. The selected row is marked.
    # A long list shows a window around the cursor. Text that does not fit
    # the box is cut. Each box is (x, y, w, h, label, selected).
    labels = []
    for name in names:
        labels.append("" if name is None else str(name))
    if not labels:
        labels = [""]
    if cursor < 0 or cursor >= len(labels):
        cursor = 0
    box_h, gap, rows = _menu_fit(len(labels), height)
    start = 0
    if len(labels) > rows:
        start = cursor - rows // 2
        if start < 0:
            start = 0
        if start + rows > len(labels):
            start = len(labels) - rows
    shown = labels[start:start + rows]
    longest = 1
    for label in shown:
        if len(label) > longest:
            longest = len(label)
    char_w = GLYPH * MENU_SCALE
    box_w = longest * char_w + MENU_PAD_X * 2
    max_w = width - 48
    if box_w > max_w:
        box_w = max_w
    if box_w < 96:
        box_w = 96
    chars = (box_w - MENU_PAD_X * 2) // char_w
    if chars < 1:
        chars = 1
    x0 = (width - box_w) // 2
    total = len(shown) * box_h + (len(shown) - 1) * gap
    y = (height - total) // 2
    boxes = []
    for offset, label in enumerate(shown):
        picked = (start + offset) == cursor
        boxes.append((x0, y, box_w, box_h, label[:chars], picked))
        y += box_h + gap
    return boxes


def _scaled_text(fb, text, x, y, color, scale):
    """Draw an 8 px glyph string at an integer scale."""
    import framebuf
    if not text or scale < 1:
        return
    width = GLYPH * len(text)
    row = (width + 7) // 8
    buf = bytearray(row * GLYPH)
    small = framebuf.FrameBuffer(buf, width, GLYPH, framebuf.MONO_HLSB)
    small.fill(0xFF)
    small.text(text, 0, 0, 0)
    sy = 0
    while sy < GLYPH:
        sx = 0
        while sx < width:
            bit = (buf[sy * row + (sx >> 3)] >> (7 - (sx & 7))) & 1
            if bit == 0:
                px = x + sx * scale
                py = y + sy * scale
                dy = 0
                while dy < scale:
                    dx = 0
                    while dx < scale:
                        fb.pixel(px + dx, py + dy, color)
                        dx += 1
                    dy += 1
            sx += 1
        sy += 1


def _checker(fb, x, y, w, h):
    """Drop every other pixel so a 1-bit row reads as grey. No extra buffer."""
    yy = 0
    while yy < h:
        xx = 0
        row = y + yy
        while xx < w:
            if ((x + xx + row) & 1) == 0:
                fb.pixel(x + xx, row, 1)
            xx += 1
        yy += 1


def _menu_box(fb, x, y, w, h, label, selected, dim=False):
    text_h = GLYPH * MENU_SCALE
    text_w = GLYPH * MENU_SCALE * len(label)
    text_x = x + (w - text_w) // 2
    text_y = y + (h - text_h) // 2
    if selected:
        fb.fill_rect(x, y, w, h, 0)
        if dim:
            # Checker greys the row. A white matte keeps the label solid black,
            # so the strokes do not vanish into the white checker pixels.
            _checker(fb, x, y, w, h)
            fb.fill_rect(text_x, text_y, text_w, text_h, 1)
            _scaled_text(fb, label, text_x, text_y, 0, MENU_SCALE)
            return
        _scaled_text(fb, label, text_x, text_y, 1, MENU_SCALE)
        return
    fb.rect(x, y, w, h, 0)
    if w > 4 and h > 4:
        fb.rect(x + 1, y + 1, w - 2, h - 2, 0)
    _scaled_text(fb, label, text_x, text_y, 0, MENU_SCALE)
    if dim:
        _checker(fb, x, y, w, h)


def menu_portrait(names, cursor, dim=()):
    """480x800 list. Boxes sit in the middle. The selected row is filled."""
    buf = bytearray(PORTRAIT_ROW * PORTRAIT_H)
    try:
        import framebuf
    except ImportError:
        return buf
    fb = framebuf.FrameBuffer(buf, PORTRAIT_W, PORTRAIT_H, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    faded = dim or ()
    for x, y, w, h, label, selected in menu_layout(names, cursor):
        _menu_box(fb, x, y, w, h, label, selected, label in faded)
    return buf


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


def _zero(buf):
    """Clear buf in place. The turn ORs white bits, so a reused buffer must start at 0."""
    block = bytes(256)
    size = len(buf)
    pos = 0
    while pos + 256 <= size:
        buf[pos:pos + 256] = block
        pos += 256
    rest = size - pos
    if rest:
        buf[pos:size] = block[:rest]


def rotate270(src, dst=None):
    # Portrait 480x800 to 800x480 in one pass.
    # Renderer default: PIL ROTATE_90, then ROTATE_180. That is ROTATE_270.
    # dest (x, y) is source (y, 799 - x). Stored pages are not passed through here.
    # dst, when given, is cleared and written in place. Otherwise a new buffer
    # is allocated.
    if dst is None:
        dst = bytearray(PAGE)
    else:
        _zero(dst)
    _rotate270_into(src, dst)
    return dst


def text_image(lines):
    return rotate270(portrait_text(lines))


def list_image(names, cursor, dim=()):
    return rotate270(menu_portrait(names, cursor, dim))


def _wrap_title(title, chars, lines):
    """Up to `lines` rows, `chars` wide. A long word is cut."""
    if chars < 1:
        chars = 1
    words = str(title).split(" ")
    rows = []
    current = ""
    for word in words:
        if not word:
            continue
        while len(word) > chars:
            if current:
                rows.append(current)
                current = ""
                if len(rows) >= lines:
                    return rows
            rows.append(word[:chars])
            word = word[chars:]
            if len(rows) >= lines:
                return rows
        if not word:
            continue
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= chars:
            current = current + " " + word
        else:
            rows.append(current)
            current = word
            if len(rows) >= lines:
                return rows[:lines]
    if current and len(rows) < lines:
        rows.append(current)
    return rows[:lines]


def shelf_layout(titles, cursor, width=PORTRAIT_W, height=PORTRAIT_H):
    # Up to four books from the whole list. The selected book is marked.
    # 
    # Two columns and two rows. Next moves one title. The four on screen
    # change only when the selection leaves them. Each box is
    # (x, y, w, h, label, selected). The heading is the position in the list.
    # 
    if not titles:
        return "", []
    if cursor < 0 or cursor >= len(titles):
        cursor = 0
    slots = 4
    start = (cursor // slots) * slots
    shown = list(range(start, min(start + slots, len(titles))))
    letter = "%d/%d" % (cursor + 1, len(titles))
    gap = 16
    margin = 32
    cols = 2
    box_w = (width - margin * 2 - gap) // cols
    box_h = COVER_H + 8
    LABEL_H = 8 + 3 * (GLYPH * MENU_SCALE) + 2 * 4
    rows = (len(shown) + cols - 1) // cols
    block_w = box_w if len(shown) == 1 else cols * box_w + gap
    x0 = (width - block_w) // 2
    head = GLYPH * MENU_SCALE
    total = head + 16 + rows * (box_h + LABEL_H) + (rows - 1) * gap
    y = (height - total) // 2 + head + 16
    chars = box_w // (GLYPH * MENU_SCALE)
    boxes = []
    for offset, index in enumerate(shown):
        col = offset % cols
        row = offset // cols
        if len(shown) == 1:
            x = x0
        else:
            x = x0 + col * (box_w + gap)
        by = y + row * (box_h + LABEL_H + gap)
        label = _wrap_title(titles[index], chars, 3)
        boxes.append((x, by, box_w, box_h, label, index == cursor))
    return letter, boxes


def size_layout(labels, cursor, width=PORTRAIT_W, height=PORTRAIT_H):
    """One centered row of size boxes. Each is (x, y, w, h, label, selected)."""
    if not labels:
        labels = [""]
    if cursor < 0 or cursor >= len(labels):
        cursor = 0
    gap = 16
    box_h = GLYPH * MENU_SCALE + MENU_PAD_Y * 2
    longest = 1
    for label in labels:
        if len(str(label)) > longest:
            longest = len(str(label))
    box_w = longest * GLYPH * MENU_SCALE + MENU_PAD_X * 2
    if box_w < 72:
        box_w = 72
    total = len(labels) * box_w + (len(labels) - 1) * gap
    max_w = width - 48
    if total > max_w and len(labels) > 0:
        box_w = (max_w - (len(labels) - 1) * gap) // len(labels)
        if box_w < 48:
            box_w = 48
        total = len(labels) * box_w + (len(labels) - 1) * gap
    x = (width - total) // 2
    y = (height - box_h) // 2
    boxes = []
    for index, label in enumerate(labels):
        text = str(label)
        chars = (box_w - 8) // (GLYPH * MENU_SCALE)
        if chars < 1:
            chars = 1
        boxes.append((x, y, box_w, box_h, text[:chars], index == cursor))
        x += box_w + gap
    return boxes


def _draw_wrapped(fb, lines, x, y, w, h, color):
    """Center up to three 16 px lines inside a box."""
    if not lines:
        return
    text_h = GLYPH * MENU_SCALE
    block = len(lines) * text_h + (len(lines) - 1) * 4
    top = y + (h - block) // 2
    for index, line in enumerate(lines):
        text_w = GLYPH * MENU_SCALE * len(line)
        tx = x + (w - text_w) // 2
        ty = top + index * (text_h + 4)
        _scaled_text(fb, line, tx, ty, color, MENU_SCALE)


def _missing(exc):
    """True when the file is not on the card. Any other card error is not."""
    code = getattr(exc, "errno", None)
    if code is None and exc.args and isinstance(exc.args[0], int):
        code = exc.args[0]
    return code == 2


def read_face(path, buf):
    # True when path is one 184x276 cover bitmap. The bytes are read into buf.
    # False means the file is missing or the wrong size. A card error is raised
    # so the box is not drawn as a letter.
    try:
        handle = open(path, "rb")
    except OSError as exc:
        if _missing(exc):
            return False
        raise
    try:
        if handle.readinto(buf) != COVER_BYTES:
            return False
        return handle.read(1) == b""
    except OSError:
        raise
    except Exception:
        return False
    finally:
        handle.close()


def read_cover(path, buf):
    """True when the book has a shelf cover after file_size. It is read into buf."""
    try:
        handle = open(path, "rb")
    except OSError:
        return False
    try:
        fields = struct.unpack_from(HEADER, handle.read(72), 0)
        if fields[0] != b"EPBK":
            return False
        handle.seek(fields[17])
        head = handle.read(8)
        if len(head) != 8 or head[:4] != b"EPCV":
            return False
        if struct.unpack_from("<HH", head, 4) != (COVER_W, COVER_H):
            return False
        return handle.readinto(buf) == COVER_BYTES
    except Exception:
        return False
    finally:
        handle.close()


def _shelf_cover(root, pairs, buf):
    """The first size of this title that has a cover."""
    for _size, name in pairs:
        if read_cover(_book_path(root, name), buf):
            return True
    return False


def shelf_portrait(titles, cursor, root=None, files=None):
    """480x800 shelf. Up to four books, with the position above them."""
    buf = bytearray(PORTRAIT_ROW * PORTRAIT_H)
    try:
        import framebuf
    except ImportError:
        return buf
    fb = framebuf.FrameBuffer(buf, PORTRAIT_W, PORTRAIT_H, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    letter, boxes = shelf_layout(titles, cursor)
    first = (cursor // 4) * 4 if 0 <= cursor < len(titles) else 0
    art = None
    if root is not None and files:
        art = bytearray(COVER_BYTES)
        pic = framebuf.FrameBuffer(art, COVER_W, COVER_H, framebuf.MONO_HLSB)
    if boxes:
        head = GLYPH * MENU_SCALE
        hx = (PORTRAIT_W - head * len(letter)) // 2
        hy = boxes[0][1] - 16 - head
        _scaled_text(fb, letter, hx, hy, 0, MENU_SCALE)
    LABEL_H = 8 + 3 * (GLYPH * MENU_SCALE) + 2 * 4
    for offset, (x, y, w, h, label, selected) in enumerate(boxes):
        if art is not None and _shelf_cover(root, files.get(titles[first + offset], ()), art):
            if selected:
                fb.fill_rect(x, y, w, h, 0)
            else:
                fb.rect(x, y, w, h, 0)
                fb.rect(x + 1, y + 1, w - 2, h - 2, 0)
            fb.blit(pic, x + (w - COVER_W) // 2, y + (h - COVER_H) // 2)
            _draw_wrapped(fb, label, x, y + h + 8, w, LABEL_H - 8, 0)
        elif selected:
            fb.fill_rect(x, y, w, h, 0)
            _draw_wrapped(fb, label, x, y, w, h, 1)
        else:
            fb.rect(x, y, w, h, 0)
            if w > 4 and h > 4:
                fb.rect(x + 1, y + 1, w - 2, h - 2, 0)
            _draw_wrapped(fb, label, x, y, w, h, 0)
    return buf


def size_portrait(labels, cursor):
    """480x800 row of text-size boxes. The selected size is filled."""
    buf = bytearray(PORTRAIT_ROW * PORTRAIT_H)
    try:
        import framebuf
    except ImportError:
        return buf
    fb = framebuf.FrameBuffer(buf, PORTRAIT_W, PORTRAIT_H, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    for x, y, w, h, label, selected in size_layout(labels, cursor):
        _menu_box(fb, x, y, w, h, label, selected)
    return buf


def _initial(fb, x, y, w, h, name, color):
    """One large letter, centred in the box. The name stays under the box."""
    ch = name[:1]
    if not ch:
        return
    scale = 12
    tw = GLYPH * scale
    th = GLYPH * scale
    _scaled_text(fb, ch, x + (w - tw) // 2, y + (h - th) // 2, color, scale)


def profile_portrait(names, cursor, root=None):
    """480x800 profile boxes. Up to four, a picture or the first letter, then the name."""
    buf = bytearray(PORTRAIT_ROW * PORTRAIT_H)
    try:
        import framebuf
    except ImportError:
        return buf
    fb = framebuf.FrameBuffer(buf, PORTRAIT_W, PORTRAIT_H, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    letter, boxes = shelf_layout(names, cursor)
    first = (cursor // 4) * 4 if 0 <= cursor < len(names) else 0
    art = None
    pic = None
    if root is not None:
        art = bytearray(COVER_BYTES)
        pic = framebuf.FrameBuffer(art, COVER_W, COVER_H, framebuf.MONO_HLSB)
    if boxes:
        head = GLYPH * MENU_SCALE
        hx = (PORTRAIT_W - head * len(letter)) // 2
        hy = boxes[0][1] - 16 - head
        _scaled_text(fb, letter, hx, hy, 0, MENU_SCALE)
    label_h = 8 + 3 * (GLYPH * MENU_SCALE) + 2 * 4
    for offset, (x, y, w, h, label, selected) in enumerate(boxes):
        name = names[first + offset] if first + offset < len(names) else ""
        missed = False
        try:
            got = art is not None and read_face(_face_path(root, name), art)
        except OSError:
            got = False
            missed = True
        if got:
            if selected:
                fb.fill_rect(x, y, w, h, 0)
            else:
                fb.rect(x, y, w, h, 0)
                fb.rect(x + 1, y + 1, w - 2, h - 2, 0)
            fb.blit(pic, x + (w - COVER_W) // 2, y + (h - COVER_H) // 2)
        elif selected:
            fb.fill_rect(x, y, w, h, 0)
            if not missed:
                _initial(fb, x, y, w, h, name, 1)
        else:
            fb.rect(x, y, w, h, 0)
            if w > 4 and h > 4:
                fb.rect(x + 1, y + 1, w - 2, h - 2, 0)
            if not missed:
                _initial(fb, x, y, w, h, name, 0)
        _draw_wrapped(fb, label, x, y + h + 8, w, label_h - 8, 0)
    return buf


def profile_image(names, cursor, root=None):
    return rotate270(profile_portrait(names, cursor, root))


def shelf_image(titles, cursor, root=None, files=None):
    return rotate270(shelf_portrait(titles, cursor, root, files))


def size_image(labels, cursor):
    return rotate270(size_portrait(labels, cursor))


def show_text(panel, text):
    draw(panel, text_image([text]), 0, "full")


def on_edge(name):
    def handler(_pin):
        # A falling edge within EDGE_MS of this button's last one is bounce.
        now = _ticks()
        before = _edge_at.get(name)
        _edge_at[name] = now
        if before is not None and _elapsed(now, before) < EDGE_MS:
            return
        # Home wins over a second edge, so a confirm press cannot steal it.
        if pressed["name"] is None or name == "home":
            pressed["name"] = name
    return handler


def _cover_held(reed, since):
    """True once the reed has read closed for COVER_HOLD_MS with no open read. Never waits."""
    if reed.value() != 0:
        since[0] = None
        return False
    now = _ticks()
    if since[0] is None:
        since[0] = now
    return _elapsed(now, since[0]) >= COVER_HOLD_MS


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
    import log
    log._reed = reed
    return reed, usb


def poll(pins, last):
    # 20 ms wait. A latched falling edge wins, even if the pin is high again.
    # The latch is cleared before returning. An edge for a button that was
    # still held is the bounce as it releases, not a second press. With no
    # latch, a 1-to-0 sample is one press, including a long hold.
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
    if found is None:
        import log
        found = log.hold_poll(pins, log._view, _ticks(), _elapsed(_ticks(), log._held_at), _elapsed(_ticks(), log._step_at))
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


def _mark_slept(root):
    """Record one real cover sleep. The next start keeps this image."""
    try:
        handle = open(_join(root, "slept"), "w")
        try:
            handle.write("1")
        finally:
            handle.close()
    except OSError:
        pass


def wait_closed(pins, reed, usb, last, lightsleep=None, sleep_ms=None, ticks_ms=None, ticks_diff=None, on_slept=None):
    # Wait until the cover opens, a button is low, or one hour passes.
    # On battery each lightsleep is sleep_poll_s seconds, then GP7 and the
    # buttons are read by level. rp2 does not wake a timed lightsleep on GPIO.
    # lightsleep is always called with one positive timeout. The latched IRQ
    # name is not a press: the pin has to be low after 20 ms. A low reed is
    # not a button. A return in under EARLY_MS with no edge polls for the rest
    # of this hour. USB present does the same poll and does not call lightsleep.
    # An open reed returns at once and does not call lightsleep.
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

    def _opened():
        # GP7 high is open. Never lightsleep while the cover is already off.
        if reed.value() != 1:
            return False
        _remember(pins, reed, last)
        return True

    sleep_ms(SETTLE_MS)
    pressed["name"] = None
    hit["edge"] = False
    print("cover closed")
    if _opened():
        return "cover", None
    t0 = ticks_ms()
    polling = False
    data = _read_json("/sd/config.json")
    value = data.get("sleep_poll_s") if isinstance(data, dict) else 5
    if type(value) is not int:
        value = 5
    elif value < 1:
        value = 1
    elif value > 60:
        value = 60
    poll_ms = value * 1000
    while ticks_diff(ticks_ms(), t0) < SLEEP_MS:
        remain = SLEEP_MS - ticks_diff(ticks_ms(), t0)
        if remain <= 1:
            break
        if _opened():
            return "cover", None
        slept = None
        if polling or usb.value() == 1:
            if not polling:
                print("polling")
                polling = True
            step = COVER_POLL_MS if remain > COVER_POLL_MS else remain
            sleep_ms(step)
        else:
            before = ticks_ms()
            if remain > poll_ms:
                remain = poll_ms
            lightsleep(remain)
            # Wake sets clk_peri to clk_sys. The card divider was chosen while
            # clk_peri was the 48 MHz USB clock. Put that clock back before
            # any card access. SPI, I2C and UART baud all come from clk_peri.
            try:
                import machine
                machine.freq(machine.freq(), 48000000)
            except TypeError:
                pass
            slept = ticks_diff(ticks_ms(), before)
            sleep_ms(DEBOUNCE_MS)
            if on_slept is not None and slept >= EARLY_MS and hit.get("told") != 1:
                hit["told"] = on_slept() or 1
        edge = pressed["name"] is not None or hit["edge"]
        pressed["name"] = None
        hit["edge"] = False
        if _opened():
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


def _set_rows(root, nav):
    """Settings rows."""
    return list(home.settings_rows(home.station_saved(root)))


def _paint(panel, root, profiles, profile_i, titles, files, title_i, size_i, view, book, page, screens, kind, nav):
    # Merge the gap the last image left before this screen asks for another.
    import log
    log._view = view
    import gc
    gc.collect()
    caption = ""
    if view == "page":
        image, polarity, _count = read_page(_book_path(root, book), page)
        shown = (book, page)
        if titles:
            caption = titles[title_i]
    elif view == "shelf":
        resume = nav.get("resume") or ""
        dim = ()
        if _open_saved(root, titles, files, {}, resume, None) is None:
            dim = ("Continue reading",)
        image = list_image(home.TOP, nav["shelf"], dim)
        shown = (home.TOP[nav["shelf"]], None)
        polarity = 0
    elif view == "settings":
        rows = _set_rows(root, nav)
        image = list_image(rows, nav["set"])
        shown = (rows[nav["set"]], None)
        polarity = 0
    elif view == "storage":
        rows, _names = storage_rows(root)
        cursor = nav.get("store", 0)
        if cursor < 0 or cursor >= len(rows):
            cursor = 0
        image = list_image(rows, cursor)
        shown = (rows[cursor], None)
        polarity = 0
    elif view == "drop":
        lines = [
            "Delete %s?" % (nav.get("gone") or ""),
            "",
            "Press home to delete",
            "",
            "Press menu to keep",
        ]
        image = text_image(lines)
        shown = (lines[0], None)
        polarity = 0
    elif view == "refresh":
        label = str(nav["draft"])
        image = list_image([label], 0)
        shown = (label, None)
        polarity = 0
    elif view == "sleep":
        label = "%d min" % nav.get("idle_draft", IDLE_MS // 60000)
        image = list_image([label], 0)
        shown = (label, None)
        polarity = 0
    elif view == "note":
        lines = nav.get("lines") or [home.later_line()]
        image = text_image(lines)
        shown = (lines[0], None)
        polarity = 0
    elif view == "profiles" and profiles:
        image = profile_image(profiles, profile_i, root)
        shown = (profiles[profile_i], None)
        polarity = 0
    elif view == "sizes" and titles:
        pairs = files[titles[title_i]]
        rows = []
        for size, _name in pairs:
            rows.append("%d" % size)
        image = size_image(rows, size_i)
        shown = (titles[title_i], pairs[size_i][0])
        polarity = 0
    elif titles:
        image = shelf_image(titles, title_i, root, files)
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


def _press(profiles, profile_i, titles, files, title_i, size_i, view, book, page, count, key, places, many, nav=None, panel=None):
    # Return profile, title, size, view, book, page, count, changed.
    if nav is None:
        nav = {}
    shelf = nav.get("shelf", 0)
    set_i = nav.get("set", 0)
    draft = nav.get("draft", FULL_EVERY)
    top = "profiles" if many else "shelf"
    import log
    if log.hold_armed:
        return log.finish_hold(view, key, profile_i, title_i, size_i, book, page, count, titles, files, profiles, nav, _ticks())
    log.hold_press(key, _ticks(), title_i, page)

    def keep():
        nav["shelf"] = shelf
        nav["set"] = set_i
        nav["draft"] = draft
        return profile_i, title_i, size_i, view, book, page, count, False

    def go(new_view, new_book=None, new_page=None, new_count=None, t_i=None, s_i=None, p_i=None):
        nonlocal shelf
        if new_view == "shelf" and view != "shelf":
            shelf = 0
        nav["shelf"] = shelf
        nav["set"] = set_i
        nav["draft"] = draft
        return (
            profile_i if p_i is None else p_i,
            title_i if t_i is None else t_i,
            size_i if s_i is None else s_i,
            new_view,
            book if new_book is None else new_book,
            page if new_page is None else new_page,
            count if new_count is None else new_count,
            True,
        )

    if view == "profiles":
        if key == "next" and profile_i < len(profiles) - 1:
            return go(view, p_i=profile_i + 1)
        if key == "prev" and profile_i > 0:
            return go(view, p_i=profile_i - 1)
        if key == "menu" and profiles:
            shelf = 0
            return go("shelf", t_i=0, s_i=0)
        return keep()
    if view == "shelf":
        if key == "home" and many:
            return go(top)
        if key == "next" and shelf < len(home.TOP) - 1:
            shelf += 1
            return go(view)
        if key == "prev" and shelf > 0:
            shelf -= 1
            return go(view)
        if key == "menu" and 0 <= shelf < len(home.TOP):
            label = home.TOP[shelf]
            if label == "Settings":
                set_i = 0
                return go("settings")
            if label == "Books":
                return go("titles")
            if label == "Continue reading":
                name = nav.get("resume") or ""
                opened = _open_saved(nav.get("root", "/sd"), titles, files, places, name, None)
                if opened is None:
                    return keep()
                t_i, s_i, new_page, new_count = opened
                return go("page", name, new_page, new_count, t_i=t_i, s_i=s_i)
        return keep()
    if view == "settings":
        rows = _set_rows(nav.get("root", "/sd"), nav)
        if key == "home":
            return go(top)
        if key == "next" and set_i < len(rows) - 1:
            set_i += 1
            return go(view)
        if key == "prev" and set_i > 0:
            set_i -= 1
            return go(view)
        if key == "menu" and set_i == 0:
            try:
                nav["lines"] = home.check(nav.get("root", "/sd"), panel)
            except Exception as exc:
                _report(exc)
                nav["lines"] = ["Check failed"]
            return go("note")
        if key == "menu" and set_i == 1:
            try:
                nav["lines"] = home.fetch_books(nav.get("root", "/sd"), panel, pressed)
            except Exception as exc:
                _report(exc)
                nav["lines"] = ["Sync failed"]
            nav["rescan"] = True
            return go("note")
        if key == "menu" and set_i == 2:
            nav["store"] = 0
            return go("storage")
        if key == "menu" and set_i == 3:
            draft = nav.get("every", FULL_EVERY)
            return go("refresh")
        if key == "menu" and set_i == 4:
            nav["idle_draft"] = nav.get("idle_min", IDLE_MS // 60000)
            return go("sleep")
        if key == "menu" and rows[set_i] == "Upload log":
            try:
                nav["lines"] = home.send_log(nav.get("root", "/sd"), panel)
            except Exception as exc:
                _report(exc)
                nav["lines"] = ["Failed"]
            return go("note")
        if key == "menu" and set_i == len(rows) - 1:
            try:
                home.offer(panel)
            except Exception as exc:
                _report(exc)
            return go(view)
        if key == "menu":
            nav["lines"] = [home.later_line()]
            return go("note")
        return keep()
    if view == "storage":
        rows, names = storage_rows(nav.get("root", "/sd"))
        cursor = nav.get("store", 0)
        if cursor < 0 or cursor >= len(rows):
            cursor = 0
        if key == "home":
            return go(top)
        if key == "next" and cursor < len(rows) - 1:
            nav["store"] = cursor + 1
            return go(view)
        if key == "prev" and cursor > 0:
            nav["store"] = cursor - 1
            return go(view)
        if key == "menu" and cursor > 0 and (cursor - 1) < len(names):
            nav["gone"] = names[cursor - 1]
            return go("drop")
        return keep()
    if view == "drop":
        if key == "home":
            if drop_book(nav.get("root", "/sd"), nav.get("gone")):
                nav["rescan"] = True
            nav["store"] = 0
            return go("storage")
        if key == "menu":
            return go("storage")
        return keep()
    if view == "refresh":
        if key == "home":
            return go(top)
        if key == "next" and draft < home.REFRESH_MAX:
            draft += 1
            return go(view)
        if key == "prev" and draft > home.REFRESH_MIN:
            draft -= 1
            return go(view)
        if key == "menu":
            if save_full_every(nav.get("root", "/sd"), draft):
                nav["every"] = draft
            return go("settings")
        return keep()
    if view == "sleep":
        mins = nav.get("idle_draft", IDLE_MS // 60000)
        if key == "home":
            return go(top)
        if key == "next" and mins < home.IDLE_MIN_MAX:
            nav["idle_draft"] = mins + 1
            return go(view)
        if key == "prev" and mins > home.IDLE_MIN_MIN:
            nav["idle_draft"] = mins - 1
            return go(view)
        if key == "menu":
            if save_idle_min(nav.get("root", "/sd"), mins):
                nav["idle_min"] = mins
                return go("settings")
            return keep()
        return keep()
    if view == "note":
        if key == "home":
            return go(top)
        if key == "menu":
            return go("settings")
        return keep()
    if view == "titles":
        if key == "home":
            return go(top)
        if key == "next" and titles and title_i < len(titles) - 1:
            return profile_i, title_i + 1, size_i, view, book, page, count, True
        if key == "prev" and title_i > 0:
            return profile_i, title_i - 1, size_i, view, book, page, count, True
        if key == "menu" and titles:
            pairs = files[titles[title_i]]
            if len(pairs) == 1:
                filename = pairs[0][1]
                return profile_i, title_i, 0, "page", filename, 0, 0, True
            picked = 0
            place = places.get(titles[title_i])
            if place is not None:
                picked = _size_cursor(pairs, place[0])
            return profile_i, title_i, picked, "sizes", book, page, count, True
        return profile_i, title_i, size_i, view, book, page, count, False
    if view == "sizes":
        pairs = files[titles[title_i]]
        if key == "home":
            return go(top)
        if key == "next" and size_i < len(pairs) - 1:
            return profile_i, title_i, size_i + 1, view, book, page, count, True
        if key == "prev" and size_i > 0:
            return profile_i, title_i, size_i - 1, view, book, page, count, True
        if key == "menu" and pairs:
            filename = pairs[size_i][1]
            return profile_i, title_i, size_i, "page", filename, 0, 0, True
        return profile_i, title_i, size_i, view, book, page, count, False
    if key == "home":
        return go(top)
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


def _latest_file(profile, files, ids):
    """The file of the book this profile read last, or "" when it is not on the card."""
    best = None
    for key, entry in profile.items():
        if not _good_entry(entry):
            continue
        if best is None or entry.get("last_read", 0) > profile[best].get("last_read", 0):
            best = key
    if best is None:
        return ""
    return _file_for_place(files, ids, best, profile[best]["size_px"])


def _open_saved(root, titles, files, places, filename, saved_page=None):
    # (title index, size index, page, count) for a file saved last time.
    #
    # The page index wins. The character offset is only the fallback, because
    # two early pages can share the same start_char.
    #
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
    elif place is not None and len(place) > 2 and isinstance(place[2], int) and not isinstance(place[2], bool) and place[0] == parsed[1]:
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


def _report(exc):
    """Print a traceback on USB, then let the caller sleep the panel."""
    import sys
    write = getattr(sys, "print_exception", None)
    if write is not None:
        write(exc)
        return
    import traceback
    traceback.print_exception(type(exc), exc, exc.__traceback__)


def _cut(panel):
    """Deep sleep, then GP1 low. A second call is safe."""
    if panel is None:
        return
    try:
        if hasattr(panel, "power_off"):
            panel.power_off()
        else:
            panel.sleep()
    except Exception:
        pass


def run(root="/sd", presses=None, screens=None, panel=None):
    live = [panel]
    try:
        return _run(root, presses, screens, panel, live)
    except KeyboardInterrupt:
        _cut(live[0])
        raise
    except Exception as exc:
        try:
            import log
            log.failed(exc)
        except Exception:
            pass
        _report(exc)
        _cut(live[0])


def _run(root="/sd", presses=None, screens=None, panel=None, live=None):
    if panel is None:
        import epd
        panel = epd.EPD(10, 11, 9, 8, 12, 13)
    if live is not None:
        live[0] = panel
    reed = None
    pins = None
    last = None
    if presses is None:
        mounted = mount_sd()
        if mounted is not True:
            print(mounted)
            show_text(panel, "no sd card")
            if hasattr(panel, "power_off"):
                panel.power_off()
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
    if active not in profiles and profiles:
        active = profiles[0]
        profile = load_profile(root, active)
        resume = ""
        saved_page = None
    profile_i = profiles.index(active) if active in profiles else 0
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
    nav = {
        "shelf": 0,
        "set": 0,
        "draft": every,
        "every": every,
        "idle_min": load_idle_min(root),
        "root": root,
        "resume": resume if resume else "",
        "last": {active: resume} if resume else {},
    }
    def _drop_press():
        # An edge during this press belongs to it. A pin still low is the same hold.
        # The level stored for the next sample is read now, after the draw.
        pressed["name"] = None
        if pins is None:
            return
        for name, pin in pins:
            last[name] = pin.value()

    def paint(kind, from_press=False):
        nonlocal panel_asleep, partials
        if _cold(panel):
            partials = 0
            asked = "full"
        else:
            asked = kind
        began = _ticks()
        _panel_started[0] = False
        try:
            _paint(
                panel, root, profiles, profile_i, titles, files, title_i, size_i,
                view, book, page, screens, kind, nav)
            panel_asleep = False
            drew = True
        except KeyboardInterrupt:
            raise
        except Exception as exc:
            waited = _elapsed(_ticks(), began)
            _report(exc)
            if _panel_started[0]:
                _cut(panel)
                if hasattr(panel, "needs_full"):
                    panel.needs_full = True
                panel_asleep = True
            drew = False
            try:
                import log
                log.draw_failed(asked, exc, waited)
            except Exception:
                pass
        if from_press:
            _drop_press()
        return drew

    def remember():
        if profile_i >= len(profiles):
            return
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
        nav["resume"] = book
        nav["last"][profiles[profile_i]] = book

    def _wrote(woke=False, src=None, dst=None, kind=""):
        """Card log after the draw. A card error does not change the press."""
        try:
            import log
            if woke:
                log.woke()
            if key:
                log.button(key)
            if kind:
                log.turned(book, src, dst, kind)
        except Exception:
            return

    paint("full")
    try:
        import log
        log.started()
    except Exception:
        pass
    nav["mark"] = link_mark()
    print("mark", nav["mark"] or "none")
    acted = _ticks()
    low_since = [None]
    while True:
        from_sleep = False
        if presses is not None:
            if not presses:
                return
            key = presses.pop(0)
            acted = _ticks()
            if not getattr(panel, "rail_on", True):
                from_sleep = True
        elif _cover_held(reed, low_since) and pressed["name"] is None and _fresh_low(pins, last) is None:
            home.cover_shut()
            woke = False
            if home.day_due(root):
                try:
                    home.post_day(root, panel, wait=True, reed=reed)
                except Exception:
                    pass
                woke = home.cover_woke()
            if not woke:
                if hasattr(panel, "power_off"):
                    panel.power_off()
                else:
                    panel.sleep()
                partials = 0
                panel_asleep = True
                try:
                    import log
                    log.shut()
                    log.slept()
                except Exception:
                    pass
                reason, key = wait_closed(pins, reed, usb, last, on_slept=lambda: _mark_slept(root))
                low_since[0] = None
                acted = _ticks()
                if reason == "timeout":
                    continue
                if reason == "cover":
                    woke = True
                else:
                    from_sleep = True
            if woke:
                low_since[0] = None
                acted = _ticks()
                partials = 0
                paint("full")
                try:
                    import log
                    log.opened()
                    log.woke()
                except Exception:
                    pass
                continue
        else:
            key = poll(pins, last)
            if key is None:
                if not getattr(panel, "rail_on", True):
                    continue
                if _elapsed(_ticks(), acted) >= nav["idle_min"] * 60000:
                    if hasattr(panel, "power_off"):
                        panel.power_off()
                    partials = 0
                    panel_asleep = True
                    try:
                        import log
                        log.slept()
                    except Exception:
                        pass
                else:
                    mark = link_mark()
                    if mark != nav.get("mark"):
                        nav["mark"] = mark
                        paint("partial")
                continue
            acted = _ticks()
            if not getattr(panel, "rail_on", True):
                from_sleep = True
        prev_view = view
        prev_title = title_i
        prev_profile = profile_i
        glass = page
        profile_i, title_i, size_i, view, book, page, count, changed = _press(
            profiles, profile_i, titles, files, title_i, size_i, view, book, page, count, key,
            places, many, nav, panel)
        if nav.pop("rescan", False):
            titles, files = list_library(root)
            ids = _title_ids(root, files)
            profiles = list_profiles(root)
            many = len(profiles) > 1
            switched = active not in profiles and bool(profiles)
            if switched:
                kept_name = _state_profile(root, profiles)
                if kept_name:
                    active = kept_name
                    switched = False
                else:
                    active = profiles[0]
                    save_active(root, active)
            profile_i = profiles.index(active) if active in profiles else 0
            profile = load_profile(root, active)
            places = _places(profile, ids)
            if switched:
                nav["resume"] = nav["last"].get(active) or _latest_file(profile, files, ids)
            if nav.get("resume") and nav["resume"] not in _known_names(files):
                nav["resume"] = _latest_file(profile, files, ids)
                nav["last"][active] = nav["resume"]
            if titles and title_i >= len(titles):
                title_i = len(titles) - 1
            if titles and size_i >= len(files[titles[title_i]]):
                size_i = 0
        every = nav["every"]
        if not changed:
            if from_sleep:
                paint("partial", True)
            _wrote(from_sleep)
            continue
        if prev_view == "profiles" and view == "shelf":
            active = profiles[profile_i]
            save_active(root, active)
            profile = load_profile(root, active)
            places = _places(profile, ids)
            nav["resume"] = nav["last"].get(active) or _latest_file(profile, files, ids)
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
            drawn = "full" if _cold(panel) else "partial"
            paint("partial", True)
            remember()
            _wrote(from_sleep, glass, page, drawn)
        elif prev_view == "page" and view != "page":
            paint("full" if view == "titles" else "partial", True)
            _wrote(from_sleep)
        elif view == "page":
            jumped = nav.pop("jump", 0)
            if jumped or _cold(panel):
                kind = "full"
                if jumped:
                    partials = 0
            else:
                kind, partials = plan(partials, every)
            if paint(kind, True):
                remember()
                if page != glass:
                    _wrote(from_sleep, glass, page, kind)
                else:
                    _wrote(from_sleep)
            else:
                page = glass
                _wrote(from_sleep)
        else:
            moved = False
            if view == "titles":
                moved = prev_view != "titles" or prev_title // 4 != title_i // 4
            elif view == "profiles":
                moved = prev_view != "profiles" or prev_profile // 4 != profile_i // 4
            kind = "full" if from_sleep or moved else "partial"
            paint(kind, True)
            _wrote(from_sleep)


def main():
    run()


if __name__ == "__main__":
    main()
