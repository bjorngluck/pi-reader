# Phone setup. The access point password is generated per session.

import json

SSID = "pi-reader"
SETUP_URL = "http://192.168.4.1"
GATEWAY_DEFAULT = "https://gateway.example:8443"
_ALPHABET = "abcdefghijkmnpqrstuvwxyz23456789"


def need_setup(wifi, reader):
    """True when the home network or the reader key is missing."""
    return not _usable_wifi(wifi) or not _usable_reader(reader)


def _usable_wifi(obj):
    return (
        isinstance(obj, dict)
        and bool(str(obj.get("ssid") or "").strip())
        and bool(str(obj.get("password") or "").strip())
    )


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


def panel_lines(password):
    return [
        "Please connect to WiFi to setup the Pi Reader",
        "",
        "Wifi Network:",
        SSID,
        "Password:",
        password,
        "Open Browser and go to",
        "192.168.4.1",
    ]


def layout(lines):
    """(text, scale, x, y) in the 480x800 portrait.

    Glyphs are twice the 8px font, so 16px. That is half the 32px block.
    Long sentences wrap. The block sits in the middle.
    """
    import main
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


def network_names(rows):
    """Unique network names from a scan, strongest first is not required."""
    seen = {}
    names = []
    for row in rows:
        raw = row[0] if row else ""
        if isinstance(raw, bytes):
            try:
                raw = raw.decode("utf-8")
            except UnicodeError:
                continue
        name = str(raw).strip()
        if not name or name in seen:
            continue
        seen[name] = True
        names.append(name)
    names.sort()
    return names


def apply(fields, ntp, join, pair, save_wifi, save_reader, ident):
    """Save, join, set the clock, then pair.

    Returns paired, empty, wifi, ntp, tls, or pair.
    reader.json is written only after a 200 and a key.
    """
    if not fields:
        return "empty"
    save_wifi({
        "ssid": fields["ssid"],
        "password": fields["password"],
        "gateway": fields["gateway"],
        "code": fields["code"],
    })
    try:
        join(fields["ssid"], fields["password"])
    except Exception as exc:
        text = str(exc).strip()
        if not text or text == "wifi":
            return "Could not join that Wi-Fi"
        return text
    try:
        ntp()
    except Exception:
        return "ntp"
    try:
        status, key = pair(fields["gateway"], fields["code"], ident)
    except Exception:
        return "tls"
    if status != 200 or not key:
        return "pair"
    save_reader({
        "device_id": ident,
        "gateway": fields["gateway"],
        "key": key,
    })
    return "paired"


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
        "a.rescan{display:inline-block;margin:0 0 8px 12px;padding:10px 14px;"
        "font-size:18px;background:#111;color:#fff;text-decoration:none;border-radius:10px}"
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
    names = merge_names(networks, [ssid] if ssid else [])
    ssid_head = (
        "<div style=\"display:flex;align-items:center;justify-content:space-between\">"
        "<label style=\"margin:20px 0 8px\">Wifi Network</label>"
        "<a class=rescan href=\"/rescan\">Rescan</a></div>"
    )
    if names:
        options = ["<option value=\"\">Choose a network</option>"]
        for name in names:
            safe = _html(name)
            picked = " selected" if name == ssid else ""
            options.append("<option value=\"%s\"%s>%s</option>" % (safe, picked, safe))
        wifi = (
            ssid_head
            + "<select name=ssid>"
            + "".join(options)
            + "</select><label>Or type a name</label>"
            "<input name=ssid_other autocapitalize=none autocorrect=off>"
        )
    else:
        wifi = (
            ssid_head
            + "<input name=ssid value=\""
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
        "<label>Pairing code</label>"
        "<input name=code value=\""
        + _html(code)
        + "\" autocapitalize=characters autocorrect=off>"
        "<button type=submit>Save</button>"
        "</form>"
    )


def result_html(outcome):
    return _page("<h1>%s</h1>" % outcome)


def run():
    """On the device: setup when needed, then return so the book can start."""
    import os
    try:
        os.listdir("/sd")
    except OSError:
        import main
        if main.mount_sd() is not True:
            print("setup failed")
            return
    wifi = _read_json("/sd/wifi.json")
    reader = _read_json("/sd/reader.json")
    if not need_setup(wifi, reader):
        return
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
            networks = _scan(down=True)
            _show(panel_lines(password))
            _collect()
            _serve(password, ident, networks)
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


def portrait_setup(lines):
    """White 480x800 with the setup lines in the middle."""
    import main
    buf = bytearray(b"\xff" * (main.PORTRAIT_ROW * main.PORTRAIT_H))
    for text, scale, x, y in layout(lines):
        _stamp(buf, text, x, y, scale)
    return buf


def _stamp(buf, text, x, y, scale):
    import main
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
    import main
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


def _show(lines):
    import main
    import epd
    panel = epd.EPD(10, 11, 9, 8, 12, 13)
    main.draw(panel, main.rotate270(portrait_setup(lines)), 0, "full")


def _scan(down=True):
    """Scan for the phone's network list.

    down=False leaves the radio up. Setup uses that so the access point,
    which is already broadcasting, is not switched off to scan.
    """
    import network
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    try:
        rows = sta.scan()
    except Exception:
        rows = []
    if down:
        try:
            sta.active(False)
        except Exception:
            pass
    return network_names(rows)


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


def _serve(password, ident, networks):
    notice = {"text": ""}
    found = {"names": list(networks or [])}
    import socket
    import time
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
    import network
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid=SSID, password=password)
    return ap


def _join_reason(status):
    if status == -3:
        return "Wrong Wi-Fi password"
    if status == -2:
        return "Network not found. Use 2.4 GHz"
    return ""


def _try_join(ssid, password, seconds):
    import network
    import time
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    time.sleep(0.5)
    try:
        sta.disconnect()
    except Exception:
        pass
    sta.connect(ssid, password)
    loops = seconds * 2
    count = 0
    while count < loops:
        if sta.isconnected():
            return ""
        status = 0
        try:
            status = sta.status()
        except Exception:
            status = 0
        reason = _join_reason(status)
        if reason:
            return reason
        time.sleep(0.5)
        count += 1
    return "Could not join that Wi-Fi"


def _restore_ap():
    """Bring the setup network back after a join attempt paused it."""
    stored = _read_json("/sd/ap.json")
    pw = ""
    if isinstance(stored, dict):
        pw = str(stored.get("password") or "")
    if len(pw) >= 8:
        _start_ap(pw)


def _join(ssid, password):
    """Join the home network. The access point is paused for a second try."""
    import network
    import time
    reason = _try_join(ssid, password, 20)
    if not reason:
        return
    ap = network.WLAN(network.AP_IF)
    try:
        ap.active(False)
    except Exception:
        pass
    time.sleep(0.5)
    try:
        reason = _try_join(ssid, password, 25)
    finally:
        _restore_ap()
    if reason:
        raise OSError(reason)


def _ntp():
    import ntptime
    ntptime.settime()


def _pair(gateway, code, ident):
    import tlsclient
    return tlsclient.pair(gateway, code, ident, tlsclient.tls_post)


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


def _previous_fields():
    stored = _read_json("/sd/wifi.json")
    if not isinstance(stored, dict):
        return {}
    return stored


def _rescan(found):
    """Pause the access point so the scan can hear other channels, then merge."""
    import time
    earlier = _previous_fields()
    ssid = str(earlier.get("ssid") or "").strip()
    _show(["Rescanning networks", "", "The phone will disconnect", "Reconnect and reload"])
    import network
    ap = network.WLAN(network.AP_IF)
    try:
        ap.active(False)
    except Exception:
        pass
    time.sleep(0.4)
    try:
        fresh = _scan(down=True)
    finally:
        _restore_ap()
    found["names"] = merge_names(found.get("names"), fresh, [ssid] if ssid else [])
    stored = _read_json("/sd/ap.json")
    pw = ""
    if isinstance(stored, dict):
        pw = str(stored.get("password") or "")
    if pw:
        _show(panel_lines(pw))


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
        if path.split("?")[0] == "/rescan":
            _rescan(found)
            body = form_html(
                _network_names(found), notice["text"], _previous_fields(),
            ).encode("utf-8")
        elif method == "POST":
            outcome = apply(
                form_fields(parse_form(rest[:length])),
                _ntp, _join, _pair,
                lambda obj: _save("wifi.json", obj),
                lambda obj: _save("reader.json", obj),
                ident,
            )
            body = result_html(outcome).encode("utf-8")
            if outcome == "paired":
                notice["text"] = ""
                _show(["Paired"])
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
