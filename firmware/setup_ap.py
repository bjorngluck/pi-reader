# Phone setup. The access point password is generated per session.

import json


def _main():
    try:
        import __main__ as mod
        if hasattr(mod, "draw"):
            return mod
    except ImportError:
        pass
    import main
    return main


SSID = "pi-reader"
SETUP_URL = "http://192.168.4.1"
GATEWAY_DEFAULT = "https://gateway.example.com:10443"
_ALPHABET = "abcdefghijkmnpqrstuvwxyz23456789"


def need_setup(wifi, reader, config=None):
    """True only when no network is saved. A saved network leaves the radio off."""
    return wifi_credentials(wifi, config) is None


def wifi_credentials(wifi, config=None):
    """SSID and password from wifi.json, or from config.json when that is where they are."""
    return _credential_pair(wifi) or _credential_pair(config)


def _credential_pair(obj):
    if not isinstance(obj, dict):
        return None
    ssid = str(obj.get("ssid") or "").strip()
    password = str(obj.get("password") or "")
    if not ssid or not password:
        return None
    return ssid, password


def _usable_wifi(obj):
    return _credential_pair(obj) is not None


def _usable_reader(obj):
    return (
        isinstance(obj, dict)
        and bool(str(obj.get("device_id") or "").strip())
        and bool(str(obj.get("gateway") or "").strip())
        and bool(str(obj.get("key") or "").strip())
    )


def session_password(random_bytes):
    chars = []
    for byte in random_bytes[:8]:
        chars.append(_ALPHABET[byte % len(_ALPHABET)])
    return "".join(chars)


def saved_password(existing, random_bytes, save):
    """Reuse the access-point password so the phone can join again."""
    if isinstance(existing, dict):
        password = str(existing.get("password") or "")
        if len(password) >= 8:
            return password
    password = session_password(random_bytes)
    save({"password": password})
    return password


def device_id(random_bytes):
    parts = ["r-"]
    for byte in random_bytes[:4]:
        parts.append("%02x" % byte)
    return "".join(parts)


def confirm_lines():
    """Shown before the radio starts, so USB stays up."""
    return [
        "Press home to set up Wi-Fi",
        "",
        "The computer can still see this reader",
        "",
        "Press menu to read",
    ]


def failure_lines(reason, password, ssid=""):
    """The error first, then the attempt, then the join details."""
    lines = [reason, ""]
    if ssid:
        lines.extend(["Tried:", ssid, ""])
    return lines + panel_lines(password)


def panel_lines(password, gateway=""):
    return [
        "Please connect to WiFi to setup the Pi Reader",
        "",
        "Wifi Network:",
        SSID,
        "Password:",
        password,
        "Open Browser and go to",
        "192.168.4.1",
        "",
        "Gateway:",
    ] + _chunks(gateway or GATEWAY_DEFAULT, 26)


def layout(lines):
    """(text, scale, x, y) in the 480x800 portrait.

    Glyphs are twice the 8px font, so 16px. That is half the 32px block.
    Long sentences wrap. The block sits in the middle.
    """
    main = _main()
    scale = 2
    gap = 8
    pieces = []
    for text in lines:
        if text == "":
            pieces.append("")
        else:
            pieces.extend(_wrap(text, 26))
    total = 0
    index = 0
    while index < len(pieces):
        text = pieces[index]
        if text == "":
            total += 18
        else:
            total += 8 * scale
            if index + 1 < len(pieces) and pieces[index + 1] != "":
                total += gap
        index += 1
    y = (main.PORTRAIT_H - total) // 2
    rows = []
    for text in pieces:
        if text == "":
            y += 18
            continue
        width = 8 * len(text) * scale
        x = (main.PORTRAIT_W - width) // 2
        rows.append((text, scale, x, y))
        y += 8 * scale + gap
    return rows


def _chunks(text, limit):
    out = []
    rest = str(text)
    while rest:
        out.append(rest[:limit])
        rest = rest[limit:]
    return out


def _wrap(text, limit):
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if len(trial) <= limit:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def parse_form(body):
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    fields = {}
    for part in str(body).split("&"):
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        fields[_unquote(key)] = _unquote(value)
    return fields


def _unquote(text):
    raw = text.replace("+", " ")
    out = []
    index = 0
    while index < len(raw):
        if raw[index] == "%" and index + 2 < len(raw):
            try:
                out.append(chr(int(raw[index + 1:index + 3], 16)))
                index += 3
                continue
            except ValueError:
                pass
        out.append(raw[index])
        index += 1
    return "".join(out)


def form_fields(form):
    """The four trimmed fields, or None when one is empty.

    A typed name wins over the selected network.
    """
    typed = str(form.get("ssid_other") or "").strip()
    chosen = typed or str(form.get("ssid") or "").strip()
    found = {"ssid": chosen}
    for key in ("password", "gateway", "code"):
        found[key] = str(form.get(key) or "").strip()
    for key in ("ssid", "password", "gateway", "code"):
        if not found[key]:
            return None
    return found


def merge_names(*groups):
    """Unique network names from every scan, including a name that failed."""
    names = []
    seen = {}
    for group in groups:
        for name in group or []:
            text = str(name or "").strip()
            if not text or text in seen:
                continue
            seen[text] = True
            names.append(text)
    names.sort()
    return names


def _row_name_rssi(row):
    raw = row[0] if row else ""
    if isinstance(raw, (bytes, bytearray)):
        try:
            name = bytes(raw).decode("utf-8").strip()
        except UnicodeError:
            return "", -120
    else:
        name = str(raw).strip()
    rssi = -120
    if row and len(row) > 3:
        try:
            rssi = int(row[3])
        except (TypeError, ValueError):
            rssi = -120
    return name, rssi


def network_names(rows, limit=3):
    """The strongest unique names. RSSI is column 3. Higher is stronger."""
    best = {}
    for row in rows or []:
        raw = row[0] if row else ""
        if isinstance(raw, bytes):
            try:
                raw = raw.decode("utf-8")
            except UnicodeError:
                continue
        name = str(raw).strip()
        if not name:
            continue
        rssi = -120
        if len(row) > 3:
            try:
                rssi = int(row[3])
            except (TypeError, ValueError):
                rssi = -120
        if name not in best or rssi > best[name]:
            best[name] = rssi
    ranked = sorted(best.items(), key=lambda item: (-item[1], item[0]))
    return [name for name, _rssi in ranked[:limit]]


def apply(fields, ntp, join, pair, save_wifi, save_reader, ident):
    """Save the network and the code the user typed, then join.

    The code is their secret. The gateway does not invent one.
    """
    del ntp, pair, save_reader, ident
    if not fields:
        return "empty"
    saved = {
        "ssid": fields["ssid"],
        "password": fields["password"],
        "gateway": fields["gateway"],
        "code": fields["code"],
    }
    save_wifi(saved)
    try:
        join(fields["ssid"], fields["password"])
    except Exception as exc:
        text = str(exc).strip()
        if not text or text == "wifi":
            return "Could not join that Wi-Fi"
        return text
    saved["joined"] = True
    save_wifi(saved)
    return "joined"


def _page(body):
    return (
        "<!doctype html><html><head>"
        "<meta name=viewport content=\"width=device-width,initial-scale=1\">"
        "<style>"
        "body{font-family:sans-serif;font-size:20px;margin:0;padding:20px;"
        "background:#fff;color:#111}"
        "h1{font-size:28px;margin:0 0 8px}"
        "p.lead{font-size:18px;margin:0 0 8px}"
        "label{display:block;font-size:18px;margin:20px 0 8px}"
        "input,select{width:100%;box-sizing:border-box;font-size:22px;"
        "padding:14px;border:1px solid #333;border-radius:10px}"
        "button{width:100%;font-size:22px;padding:16px;margin-top:28px;"
        "background:#111;color:#fff;border:0;border-radius:10px}"
        "label.pick{display:flex;align-items:center;font-size:22px;font-weight:400;"
        "padding:14px;border:1px solid #ccc;border-radius:10px;margin:8px 0}"
        "label.pick input{width:auto;min-height:0;margin:0 12px 0 0;padding:0}"
        "</style></head><body>"
        + body
        + "</body></html>"
    )


def _html(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\"", "&quot;")
    )


def form_html(networks=None, notice="", previous=None):
    """The last attempt is filled in, even when that network was wrong."""
    banner = ""
    if notice:
        banner = "<h1>" + _html(notice) + "</h1>"
    earlier = previous if isinstance(previous, dict) else {}
    ssid = str(earlier.get("ssid") or "").strip()
    password = str(earlier.get("password") or "")
    gateway = str(earlier.get("gateway") or "").strip() or GATEWAY_DEFAULT
    code = str(earlier.get("code") or "")
    names = []
    for name in list(networks or []):
        text = str(name or "").strip()
        if text and text not in names:
            names.append(text)
    if ssid and ssid not in names:
        names.insert(0, ssid)
    chosen = ssid if ssid in names else (names[0] if names else "")
    if names:
        options = []
        for name in names:
            safe = _html(name)
            mark = " checked" if name == chosen else ""
            options.append(
                "<label class=pick><input type=radio name=ssid value=\"%s\"%s>%s</label>"
                % (safe, mark, safe)
            )
        wifi = (
            "<label>Wifi Network</label>"
            + "".join(options)
            + "<label>Or type a name</label>"
            "<input name=ssid_other autocapitalize=none autocorrect=off>"
        )
    else:
        wifi = (
            "<label>Wifi Network</label>"
            "<input name=ssid value=\""
            + _html(ssid)
            + "\" autocapitalize=none autocorrect=off>"
        )
    return _page(
        banner
        + "<h1>Pi Reader</h1>"
        "<p class=lead>Join this reader to your Wi-Fi.</p>"
        "<form method=post action=/>"
        + wifi
        + "<label>Wi-Fi password</label>"
        "<input id=pw name=password type=password value=\""
        + _html(password)
        + "\" autocapitalize=none autocorrect=off>"
        "<label><input type=checkbox style=\"width:auto\" "
        "onclick=\"var p=document.getElementById('pw');p.type=this.checked?'text':'password'\"> "
        "Show password</label>"
        "<label>Gateway</label>"
        "<input name=gateway value=\""
        + _html(gateway)
        + "\" autocapitalize=none autocorrect=off>"
        "<label>Code</label>"
        "<input name=code value=\""
        + _html(code)
        + "\" autocapitalize=characters autocorrect=off>"
        "<button type=submit>Save</button>"
        "</form>"
    )


def result_html(outcome):
    return _page("<h1>%s</h1>" % outcome)


def radio_off():
    """Power the station down. Reading leaves the radio off."""
    try:
        import network
    except ImportError:
        return
    try:
        sta = network.WLAN(network.STA_IF)
        if not sta.active():
            return
    except Exception:
        return
    try:
        if sta.isconnected():
            sta.disconnect()
    except Exception:
        pass
    try:
        sta.active(False)
    except Exception:
        pass
    try:
        sta.deinit()
    except Exception:
        pass


def _mount_card():
    """Mount /sd. Same pins and baud search as the reader.

    Boot calls this before the port runs the reader. Importing the reader here
    would keep a second copy of it for the whole session.
    """
    import os
    try:
        os.listdir("/sd")
        return True
    except OSError:
        pass
    try:
        from machine import Pin, SPI
        import sdcard
    except ImportError:
        return False
    try:
        spi = SPI(
            0, baudrate=1000000, polarity=0, phase=0,
            sck=Pin(18), mosi=Pin(19), miso=Pin(16))
        card = sdcard.SDCard(spi, Pin(17, Pin.OUT))
        baud = None
        for rate in (20000000, 10000000, 5000000):
            spi.init(baudrate=rate, polarity=0, phase=0)
            try:
                first = bytearray(512)
                second = bytearray(512)
                card.readblocks(0, first)
                card.readblocks(0, second)
                if first == second and first[510] == 0x55 and first[511] == 0xAA:
                    baud = rate
                    break
            except OSError:
                pass
        if baud is None:
            return False
        os.mount(card, "/sd")
    except KeyboardInterrupt:
        raise
    except Exception:
        return False
    return True


def _release_reader():
    """Drop a reader imported only to draw setup. The port then loads it once."""
    import sys
    loaded = sys.modules.get("main")
    if loaded is None:
        return
    try:
        import __main__ as current
    except ImportError:
        current = None
    if current is loaded or hasattr(current, "draw"):
        return
    sys.modules.pop("main", None)
    try:
        import gc
        gc.collect()
    except Exception:
        pass


def run(root="/sd"):
    """Setup when no network is saved. A saved network leaves the radio off.

    A saved network returns after the wifi file is read. The reader is not
    imported on that path.
    """
    import os
    try:
        os.listdir(root)
    except OSError:
        if root != "/sd":
            print("setup failed")
            return
        if _mount_card() is not True:
            print("setup failed")
            return
    slash = "" if root.endswith("/") else "/"
    wifi = _read_json(root + slash + "wifi.json")
    config = _read_json(root + slash + "config.json")
    if wifi_credentials(wifi, config):
        return
    offer()
    _release_reader()


def offer(panel=None):
    """Confirm screen. House starts setup. Menu returns to the book.

    A panel passed in is the book loop's panel. It stays powered. Building
    another one drives GP1 low before BUSY is idle.
    """
    shared = panel is not None
    if shared:
        _held[0] = panel
    try:
        _offer()
    finally:
        if shared:
            _held[0] = None
        else:
            _panel_off()
        radio_off()


def _offer():
    import os
    while True:
        _show(confirm_lines())
        if _wait_choice() != "setup":
            return
        try:
            _collect()
            password = saved_password(
                _read_json("/sd/ap.json"), os.urandom(8), lambda obj: _save("ap.json", obj))
            ident = device_id(os.urandom(4))
            _show(["Looking for Wi-Fi networks"])
            networks = _scan_best()
            ap = _start_ap(password)
            lines = panel_lines(password, _saved_gateway())
            if networks:
                lines = lines + ["", "Networks:"] + list(networks)
            else:
                lines = lines + ["", "No networks found"]
            _show(lines)
            _collect()
            _serve(password, ident, networks, ap)
            return
        except Exception as exc:
            _note_error(exc)
            _show(_error_lines(exc) + ["", "Press home to retry", "Press menu to read"])
            if _wait_choice() != "setup":
                return


def _read_json(path):
    try:
        handle = open(path, "rb")
    except OSError:
        return None
    try:
        try:
            return json.loads(handle.read().decode("utf-8"))
        except (ValueError, UnicodeError):
            return None
    finally:
        handle.close()


def _fill(buf, value):
    """Paint buf in place. A full-size temporary is what the sync bar cannot spare."""
    block = bytes((value,)) * 256
    size = len(buf)
    pos = 0
    while pos + 256 <= size:
        buf[pos:pos + 256] = block
        pos += 256
    rest = size - pos
    if rest:
        buf[pos:size] = block[:rest]


def portrait_setup(lines, reuse=None):
    """White 480x800 with the setup lines in the middle.

    reuse is [portrait, turned]. The portrait buffer is cleared and filled
    in place. Without it, a new buffer is allocated as before.
    """
    main = _main()
    if reuse is None:
        buf = bytearray(b"\xff" * (main.PORTRAIT_ROW * main.PORTRAIT_H))
    else:
        buf = reuse[0]
        _fill(buf, 0xFF)
    for text, scale, x, y in layout(lines):
        _stamp(buf, text, x, y, scale)
    return buf


def _stamp(buf, text, x, y, scale):
    main = _main()
    try:
        import framebuf
    except ImportError:
        return
    width = 8 * len(text)
    row = width // 8
    small = bytearray(row * 8)
    fb = framebuf.FrameBuffer(small, width, 8, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.text(text, 0, 0, 0)
    sy = 0
    while sy < 8:
        sx = 0
        while sx < width:
            bit = (small[sy * row + (sx >> 3)] >> (7 - (sx & 7))) & 1
            if bit == 0:
                py = y + sy * scale
                px = x + sx * scale
                _block(buf, px, py, scale, main.PORTRAIT_W, main.PORTRAIT_H, main.PORTRAIT_ROW)
            sx += 1
        sy += 1


def _block(buf, x, y, scale, width, height, row_bytes):
    dy = 0
    while dy < scale:
        dx = 0
        py = y + dy
        while dx < scale:
            px = x + dx
            if 0 <= px < width and 0 <= py < height:
                index = py * row_bytes + (px >> 3)
                buf[index] &= (1 << (7 - (px & 7))) ^ 0xFF
            dx += 1
        dy += 1


def choice_for(key, _menu_down=False):
    """Home starts Wi-Fi. Menu opens the book and leaves the radio off."""
    if key == "home":
        return "setup"
    if key == "menu":
        return "read"
    return ""


def _wait_choice():
    """Home starts the access point. Menu opens the book. USB stays up."""
    main = _main()
    main.pressed["name"] = None
    pins = main.make_pins()
    last = {}
    for name, pin in pins:
        last[name] = pin.value()
    while True:
        held = False
        for name, pin in pins:
            level = pin.value()
            last[name] = level
            if level == 0:
                held = True
        main.pressed["name"] = None
        if not held:
            break
        main.poll(pins, last)
    while True:
        key = main.poll(pins, last)
        menu_down = False
        for name, pin in pins:
            if name == "menu" and pin.value() == 0:
                menu_down = True
        choice = choice_for(key, menu_down)
        if choice:
            return choice


def _note_error(exc):
    try:
        import sys
        handle = open("/sd/setup-error.txt", "w")
        try:
            sys.print_exception(exc, handle)
        finally:
            handle.close()
    except Exception:
        pass


def _collect():
    try:
        import gc
        gc.collect()
    except Exception:
        pass


def _error_lines(exc):
    text = str(exc).strip() or type(exc).__name__
    return [type(exc).__name__, text]


_held = [None]


def _panel_off():
    """Drop the setup panel. GP1 goes low."""
    panel = _held[0]
    _held[0] = None
    if panel is None:
        return
    try:
        power = getattr(panel, "power_off", None)
        if power is not None:
            power()
        else:
            panel.sleep()
    except Exception:
        pass


def show_lines(lines, held, kind="partial", reuse=None):
    """Draw lines. The first call builds the panel. Later calls reuse it.

    A new panel resets the controller. Progress must not do that each time
    the bar moves. kind is partial or full. The corner mark is stamped
    from the station state at the moment of the draw. reuse is the portrait
    buffer and the turned buffer; both are filled in place instead of allocated.
    """
    main = _main()
    if held[0] is None:
        import epd
        held[0] = epd.EPD(10, 11, 9, 8, 12, 13)
    if reuse is None:
        image = main.rotate270(portrait_setup(lines))
    else:
        image = main.rotate270(portrait_setup(lines, reuse), reuse[1])
    main.draw(held[0], image, 0, kind)


def _row_of(lines, index):
    """Layout row for one input line. A blank line has none."""
    rows = layout(lines)
    seen = 0
    at = 0
    while at < len(lines):
        text = lines[at]
        parts = [""] if text == "" else _wrap(text, 26)
        part_i = 0
        while part_i < len(parts):
            if parts[part_i] != "":
                if at == index:
                    return rows[seen]
                seen += 1
            part_i += 1
        at += 1
    return None


def _stamp_strip(buf, text, x, y, scale, height):
    """Black glyphs in a short portrait strip. Same bits as _stamp."""
    main = _main()
    try:
        import framebuf
    except ImportError:
        return
    width = 8 * len(text)
    row = width // 8
    if row < 1:
        return
    small = bytearray(row * 8)
    fb = framebuf.FrameBuffer(small, width, 8, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.text(text, 0, 0, 0)
    sy = 0
    while sy < 8:
        sx = 0
        while sx < width:
            bit = (small[sy * row + (sx >> 3)] >> (7 - (sx & 7))) & 1
            if bit == 0:
                py = y + sy * scale
                px = x + sx * scale
                _block(buf, px, py, scale, main.PORTRAIT_W, height, main.PORTRAIT_ROW)
            sx += 1
        sy += 1


def _turn_strip(src, src_y, window, win_x, win_w):
    """Portrait strip into a panel window. Same map as rotate270.

    dest (x, y) is source (y, 799 - x). White bits are 1. window starts at 0.
    """
    main = _main()
    row_bytes = main.PORTRAIT_ROW
    height = len(src) // row_bytes
    wb = win_w // 8
    sy = 0
    while sy < height:
        dx = (main.WIDTH - 1 - (src_y + sy)) - win_x
        if 0 <= dx < win_w:
            dbyte = dx >> 3
            dmask = 1 << (7 - (dx & 7))
            base = sy * row_bytes
            sx = 0
            while sx < main.PORTRAIT_W:
                if (src[base + (sx >> 3)] >> (7 - (sx & 7))) & 1:
                    window[sx * wb + dbyte] |= dmask
                sx += 1
        sy += 1


def show_bar(lines, held):
    """Redraw only the bar line as a partial window.

    lines[2] is the bar. That one layout row is drawn into a 480-wide strip
    of line height, turned the same way as rotate270, and sent with
    display_partial. x and w are multiples of 8. White is 1. No full page.
    """
    main = _main()
    if held[0] is None:
        import epd
        held[0] = epd.EPD(10, 11, 9, 8, 12, 13)
    if len(lines) < 3:
        return
    placed = _row_of(lines, 2)
    if placed is None:
        return
    text, scale, x, y = placed
    line_h = 8 * scale
    left = (main.WIDTH - 1) - (y + line_h - 1)
    right = left + line_h
    win_x = left - (left & 7)
    rem = right & 7
    win_right = right if rem == 0 else right + (8 - rem)
    win_w = win_right - win_x
    src_y = (main.WIDTH - 1) - (win_right - 1)
    strip_h = win_w
    strip = bytearray(main.PORTRAIT_ROW * strip_h)
    _fill(strip, 0xFF)
    _stamp_strip(strip, text, x, y - src_y, scale, strip_h)
    window = bytearray((win_w // 8) * main.HEIGHT)
    _turn_strip(strip, src_y, window, win_x, win_w)
    strip = None
    held[0].display_partial(window, win_x, 0, win_w, main.HEIGHT)


def _show(lines, kind="partial"):
    show_lines(lines, _held, kind)


# Chip command for "set iovar". scan() itself always asks for the short default.
SET_VAR = 0x20F
# Milliseconds to sit on each 2.4 GHz channel. The firmware default is about
# 110, and that pass finishes in about 1.3 seconds and can hear nothing.
PASSIVE_DWELL_MS = 300


def iovar_u32(name, value):
    """Bytes for a chip variable: the name, a 0, then a little-endian integer."""
    raw = name.encode("utf-8") + b"\x00"
    buf = bytearray(len(raw) + 4)
    buf[: len(raw)] = raw
    buf[len(raw)] = value & 0xFF
    buf[len(raw) + 1] = (value >> 8) & 0xFF
    buf[len(raw) + 2] = (value >> 16) & 0xFF
    buf[len(raw) + 3] = (value >> 24) & 0xFF
    return buf


def listen(sta, passes=3, dwell_ms=PASSIVE_DWELL_MS, pause=None):
    """Passive scans with a longer per-channel listen. Stops once 3 names are in.

    A scan that raises is not an empty result. If every pass raises, the last
    error is raised so the panel does not say no networks were found.
    """
    try:
        sta.ioctl(SET_VAR, iovar_u32("scan_passive_time", dwell_ms))
    except Exception:
        pass
    rows_all = []
    seen = {}
    last_error = None
    for n in range(passes):
        try:
            found = sta.scan(passive=True) or []
        except Exception as exc:
            last_error = exc
            found = []
        for row in found:
            name, rssi = _row_name_rssi(row)
            if not name:
                continue
            rows_all.append((name, b"", 0, rssi))
            seen[name] = True
        if len(seen) >= 3 or n + 1 == passes:
            break
        if pause:
            pause(n)
    if not rows_all and last_error is not None:
        raise last_error
    return network_names(rows_all, limit=8)


def _scan_best():
    """Scan with the access point off. One pass listens longer than the default."""
    import network
    import time
    try:
        import rp2
        rp2.country("DE")
    except Exception:
        pass
    try:
        network.WLAN(network.AP_IF).active(False)
    except Exception:
        pass
    sta = network.WLAN(network.STA_IF)
    try:
        sta.active(False)
    except Exception:
        pass
    time.sleep(0.2)
    sta.active(True)
    time.sleep(0.8)
    try:
        sta.config(pm=0xa11140)
    except Exception:
        pass

    def pause(n):
        time.sleep(0.05 + 0.03 * n)

    return listen(sta, pause=pause)


def ap_should_stop(seen, connected, elapsed_ms, limit_ms=180000):
    """Keep setup up for 3 minutes. A dropped phone does not end it.

    An old saved password can join and fall off while the new one is typed.
    Returns (reason, seen). reason is "" to keep going, or "nobody" at 3 minutes.
    """
    if connected:
        seen = True
    if not connected and elapsed_ms >= limit_ms:
        return "nobody", seen
    return "", seen


def _serve(password, ident, networks, ap=None):
    notice = {"text": ""}
    found = {"names": list(networks or [])}
    import socket
    import time
    if ap is None:
        ap = _start_ap(password)
    started = time.ticks_ms()
    seen = False
    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
    sock = socket.socket()
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(addr)
        sock.listen(1)
        sock.settimeout(0.5)
        while True:
            why, seen = ap_should_stop(
                seen, _ap_has_client(ap), time.ticks_diff(time.ticks_ms(), started))
            if why == "nobody":
                if not notice["text"]:
                    _show(["Setup closed", "", "The 3 minutes ended"])
                break
            try:
                conn, _addr = sock.accept()
            except KeyboardInterrupt:
                raise
            except OSError:
                continue
            try:
                done = _handle(conn, ident, found, notice)
            except OSError:
                # The phone drops when the access point pauses to join Wi-Fi.
                # That is not a failed setup. The panel already shows the result.
                done = False
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
            if done:
                break
            if notice["text"]:
                seen = False
                started = time.ticks_ms()
    finally:
        sock.close()
        ap.active(False)


def _ap_has_client(ap):
    """True only for a station list. A status number is not a phone."""
    try:
        stations = ap.status("stations")
    except Exception:
        return False
    return isinstance(stations, (list, tuple)) and len(stations) > 0


def _start_ap(password):
    """Start pi-reader once. The name is set before the radio comes up."""
    import network
    ap = network.WLAN(network.AP_IF)
    try:
        ap.config(essid=SSID, password=password)
        ap.active(True)
    except Exception:
        ap.active(True)
        ap.config(essid=SSID, password=password)
    try:
        network.WLAN(network.STA_IF).active(False)
    except Exception:
        pass
    return ap


def station_connect(sta, ssid, password):
    """The normal Pico station call. No security override and no power-save change."""
    sta.connect(ssid, password)


def start_saved(ssid, password, timeout_s=30):
    """Country, radio on, one connect. The book is not held for an address.

    network.country is the call the other board uses. Without it the chip
    can see the network and still report that the join found nothing.
    deinit clears a stored failure so the next connect is not ignored.
    """
    del timeout_s
    import network
    import time
    try:
        network.country("GB")
    except Exception:
        pass
    sta = network.WLAN(network.STA_IF)
    try:
        sta.deinit()
    except Exception:
        pass
    time.sleep(1)
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    time.sleep(3)
    try:
        sta.config(pm=0xa11140)
    except Exception:
        pass
    try:
        sta.scan(passive=True)
    except Exception:
        pass
    if not sta.isconnected():
        sta.connect(ssid, password)
    return True


def wait_saved(timeout_s=20):
    """Wait until status is 3, or the chip reports a failure."""
    import network
    import time
    sta = network.WLAN(network.STA_IF)
    count = 0
    limit = int(timeout_s)
    while count < limit:
        try:
            status = sta.status()
        except Exception:
            status = 0
        if status == 3 or sta.isconnected():
            return True
        if status < 0:
            return False
        time.sleep(1)
        count += 1
    return sta.isconnected()


def _log(line):
    print(line)
    try:
        handle = open("/sd/wifi.log", "a")
        handle.write(line + "\n")
        handle.close()
    except Exception:
        pass


def connect_saved(ssid, password, seconds=30):
    """Join and wait. The book boot does not use this."""
    start_saved(ssid, password)
    if wait_saved(seconds):
        return ""
    return "Wi-Fi is not up yet"


def _join_saved(wifi, creds):
    """Start the saved network and return. Do not draw or open the setup network.

    The link comes up while the book opens. The corner mark follows the
    station. wifi is unused: the file is not rewritten before the link exists.
    """
    del wifi
    ssid, password = creds
    start_saved(ssid, password)


def _join_reason(status):
    if status == -3:
        return "Wrong Wi-Fi password"
    if status == -2:
        return "Could not join that Wi-Fi"
    return ""


def _try_join(ssid, password, seconds):
    """Standard station join. network.WLAN is the Pico CYW43 driver.

    Link status is stale for a while after connect, so a -2 right away is
    not "network not found". Only the state after the full wait counts.
    The station is already up. Turning it off here powers the chip down.
    """
    return connect_saved(ssid, password, seconds)


def _restore_ap():
    """Bring the setup network back after a join attempt paused it."""
    stored = _read_json("/sd/ap.json")
    pw = ""
    if isinstance(stored, dict):
        pw = str(stored.get("password") or "")
    if len(pw) >= 8:
        _start_ap(pw)


def _join(ssid, password):
    """Join the home network with the access point off.

    The station is turned on before the access point is turned off, so the
    chip stays powered. Turning the access point back on drops the join, so
    it stays off after a success. A failure brings it back for another try.
    """
    import network
    import time
    ap = network.WLAN(network.AP_IF)
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    time.sleep(0.2)
    try:
        ap.active(False)
    except Exception:
        pass
    time.sleep(0.5)
    reason = _try_join(ssid, password, 30)
    if reason:
        _restore_ap()
        raise OSError(reason)


def _ntp():
    import ntptime
    ntptime.settime()


def _save(name, obj):
    handle = open("/sd/" + name, "w")
    try:
        handle.write(json.dumps(obj))
    finally:
        handle.close()


def _network_names(found):
    """Names scanned before the access point started. A scan while it is up is empty."""
    if found["names"] is None:
        found["names"] = []
    return found["names"]


def _saved_gateway():
    stored = _read_json("/sd/wifi.json")
    if isinstance(stored, dict):
        gateway = str(stored.get("gateway") or "").strip()
        if gateway:
            return gateway
    return GATEWAY_DEFAULT


def _previous_fields():
    stored = _read_json("/sd/wifi.json")
    if not isinstance(stored, dict):
        return {}
    return stored


def _handle(conn, ident, found, notice):
    data = b""
    while b"\r\n\r\n" not in data:
        part = conn.recv(512)
        if not part:
            break
        data += part
        if len(data) > 4096:
            break
    head, _, rest = data.partition(b"\r\n\r\n")
    lines = head.decode("utf-8", "replace").split("\r\n")
    bits = lines[0].split(" ")
    method = bits[0] if bits else ""
    path = bits[1] if len(bits) > 1 else "/"
    length = 0
    for line in lines[1:]:
        if line.lower().startswith("content-length:"):
            try:
                length = int(line.split(":", 1)[1].strip())
            except ValueError:
                length = 0
    while len(rest) < length:
        part = conn.recv(512)
        if not part:
            break
        rest += part
    done = False
    try:
        if method == "POST":
            fields = form_fields(parse_form(rest[:length]))
            if fields:
                _show(["Joining", fields["ssid"]])
            outcome = apply(
                fields,
                _ntp, _join, _pair,
                lambda obj: _save("wifi.json", obj),
                lambda obj: _save("reader.json", obj),
                ident,
            )
            body = result_html(outcome).encode("utf-8")
            if outcome == "joined":
                notice["text"] = ""
                _show(["Joined"])
                done = True
            else:
                notice["text"] = outcome
                _restore_ap()
                stored = _read_json("/sd/ap.json")
                pw = ""
                if isinstance(stored, dict):
                    pw = str(stored.get("password") or "")
                tried = _previous_fields()
                _show(failure_lines(outcome, pw, str(tried.get("ssid") or "")))
                body = form_html(
                    _network_names(found), outcome, tried,
                ).encode("utf-8")
        else:
            body = form_html(
                _network_names(found), notice["text"], _previous_fields(),
            ).encode("utf-8")
        header = (
            "HTTP/1.0 200 OK\r\nContent-Type: text/html\r\nContent-Length: %d\r\nConnection: close\r\n\r\n"
            % len(body)
        ).encode("utf-8")
        conn.send(header + body)
    except OSError:
        return done
    return done
