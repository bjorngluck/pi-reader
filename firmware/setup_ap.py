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


def device_id(random_bytes):
    parts = ["r-"]
    for byte in random_bytes[:4]:
        parts.append("%02x" % byte)
    return "".join(parts)


def panel_lines(password):
    return [SSID, password, SETUP_URL]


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
    """The four trimmed fields, or None when one is empty."""
    found = {}
    for key in ("ssid", "password", "gateway", "code"):
        value = str(form.get(key) or "").strip()
        if not value:
            return None
        found[key] = value
    return found


def apply(fields, ntp, join, pair, save_wifi, save_reader, ident):
    """Save, join, set the clock, then pair.

    Returns paired, empty, wifi, ntp, tls, or pair.
    reader.json is written only after a 200 and a key.
    """
    if not fields:
        return "empty"
    try:
        join(fields["ssid"], fields["password"])
    except Exception:
        return "wifi"
    save_wifi({"ssid": fields["ssid"], "password": fields["password"]})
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


def form_html():
    return (
        "<!doctype html><html><body><form method=post action=/>"
        "<p>ssid <input name=ssid></p>"
        "<p>password <input name=password type=password></p>"
        "<p>gateway <input name=gateway value=\"%s\"></p>"
        "<p>code <input name=code></p>"
        "<p><button type=submit>save</button></p>"
        "</form></body></html>"
    ) % GATEWAY_DEFAULT


def result_html(outcome):
    return "<!doctype html><html><body><p>%s</p></body></html>" % outcome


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
    password = session_password(os.urandom(8))
    ident = device_id(os.urandom(4))
    _show(panel_lines(password))
    _serve(password, ident)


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


def _show(lines):
    import main
    import epd
    panel = epd.EPD(10, 11, 9, 8, 12, 13)
    main.draw(panel, main.text_image(lines), 0, "full")


def _serve(password, ident):
    import socket
    ap = _start_ap(password)
    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
    sock = socket.socket()
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(addr)
        sock.listen(1)
        while True:
            conn, _addr = sock.accept()
            try:
                done = _handle(conn, ident)
            finally:
                conn.close()
            if done:
                break
    finally:
        sock.close()
        ap.active(False)


def _start_ap(password):
    import network
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid=SSID, password=password)
    return ap


def _join(ssid, password):
    import network
    import time
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    sta.connect(ssid, password)
    for _count in range(30):
        if sta.isconnected():
            return
        time.sleep(0.5)
    raise OSError("wifi")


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


def _handle(conn, ident):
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
    if method == "POST":
        outcome = apply(
            form_fields(parse_form(rest[:length])),
            _ntp, _join, _pair,
            lambda obj: _save("wifi.json", obj),
            lambda obj: _save("reader.json", obj),
            ident,
        )
        body = result_html(outcome).encode("utf-8")
        if outcome == "paired":
            _show(["paired"])
            done = True
    else:
        body = form_html().encode("utf-8")
    header = (
        "HTTP/1.0 200 OK\r\nContent-Type: text/html\r\nContent-Length: %d\r\nConnection: close\r\n\r\n"
        % len(body)
    ).encode("utf-8")
    conn.send(header + body)
    return done
