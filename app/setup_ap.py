# Setup mode. One client, a short idle timer, and a portal that writes the
# protected flash config. Saved secrets are not echoed. A blank field keeps
# the previous value. The gateway URL has to be https.

import random

import board
import panel
import qr
import state
import tlsclient
import update

PORTAL = "http://%s/" % board.AP_IP
IDLE_S = 300
LIMIT_S = 600
_ALPHABET = "abcdefghijkmnopqrstuvwxyz23456789"


def mac_last4(mac):
    hexes = "".join(ch for ch in mac.lower() if ch in "0123456789abcdef")
    if len(hexes) < 4:
        hexes = ("0000" + hexes)[-4:]
    return hexes[-4:]


def ap_ssid(mac):
    return "pireader-" + mac_last4(mac)


def ap_password(rng=None):
    pick = rng.randrange if rng is not None else random.randrange
    chars = []
    for _ in range(8):
        chars.append(_ALPHABET[pick(len(_ALPHABET))])
    return "".join(chars)


def wifi_payload(ssid, password):
    return "WIFI:T:WPA;S:%s;P:%s;;" % (_escape(ssid), _escape(password))


def _escape(text):
    out = []
    for ch in text:
        if ch in "\\;,:\"":
            out.append("\\")
        out.append(ch)
    return "".join(out)


def _clock(hw, now):
    if now is not None:
        return int(now)
    fn = getattr(hw, "setup_clock", None)
    if fn is not None:
        return int(fn())
    import time
    return int(time.time())


class Session:
    def __init__(self, hw, flash_root, now=None, rng=None):
        self.hw = hw
        self.flash_root = flash_root
        self.started = _clock(hw, now)
        self.last = self.started
        self.client = None
        self.closed = ""
        self.status = ""
        self.ssid = ap_ssid(hw.mac())
        self.password = ap_password(rng)
        self.portal = PORTAL
        self.max_clients = 1


def poll(session, now):
    if session.closed:
        return
    if now - session.started >= LIMIT_S:
        session.closed = "timeout"
    elif now - session.last >= IDLE_S:
        session.closed = "idle"


def accept_client(session, client_id, now):
    """One station. A second client is refused. Activity resets the idle timer."""
    poll(session, now)
    if session.closed:
        return False
    if session.client is None:
        session.client = client_id
    elif session.client != client_id:
        return False
    session.last = now
    return True


def _esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _unquote(text):
    text = text.replace("+", " ")
    out = []
    i = 0
    while i < len(text):
        if text[i] == "%" and i + 2 < len(text):
            try:
                out.append(chr(int(text[i + 1:i + 3], 16)))
                i += 3
                continue
            except ValueError:
                pass
        out.append(text[i])
        i += 1
    return "".join(out)


def parse_multipart(body, content_type):
    """Text fields plus one uploaded PEM. The file field is rootfile."""
    if isinstance(body, str):
        body = body.encode("utf-8")
    marker = ""
    for piece in str(content_type or "").split(";"):
        piece = piece.strip()
        if piece.lower().startswith("boundary="):
            marker = piece.split("=", 1)[1].strip().strip('"')
    if not marker:
        return {}
    delim = b"--" + marker.encode("utf-8")
    out = {}
    for chunk in body.split(delim):
        if b"Content-Disposition" not in chunk:
            continue
        head, _, data = chunk.partition(b"\r\n\r\n")
        if data.endswith(b"\r\n"):
            data = data[:-2]
        if data.endswith(b"--"):
            data = data[:-2]
        try:
            text = data.decode("utf-8")
        except UnicodeError:
            continue
        disp = head.decode("utf-8", "replace")
        name = ""
        if 'name="' in disp:
            name = disp.split('name="', 1)[1].split('"', 1)[0]
        if not name:
            continue
        out[name] = text
    return out


def parse_request(body, content_type=""):
    if "multipart/form-data" in str(content_type or "").lower():
        return parse_multipart(body, content_type)
    return parse_form(body)


def parse_form(body):
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    out = {}
    for part in body.split("&"):
        if not part:
            continue
        if "=" in part:
            key, val = part.split("=", 1)
        else:
            key, val = part, ""
        out[_unquote(key)] = _unquote(val)
    return out


def _mark(value):
    return "set" if value else ""


def page(session, saved=None):
    """One form. Passwords and the key are never put back into the inputs."""
    saved = saved if saved is not None else (update.load_reader(session.flash_root) or {})
    nets = saved.get("networks") or []
    parts = ["<html><body><h1>Reader setup</h1><p>Open %s</p>" % _esc(session.portal)]
    parts.append("<form method=post action=/save enctype=multipart/form-data>")
    for index in range(3):
        old = nets[index] if index < len(nets) else {}
        n = index + 1
        parts.append("<p>Network %d<br>ssid <input name=ssid%d value=\"%s\">" % (
            n, n, _esc(old.get("ssid") or "")))
        parts.append("secret <input name=pass%d type=password value=\"\"> %s</p>" % (
            n, _mark(old.get("password"))))
    parts.append("<p>Gateway <input name=gateway value=\"%s\"> https only</p>" % _esc(
        saved.get("gateway") or ""))
    parts.append("<p>Pairing code <input name=code value=\"\"></p>")
    parts.append("<p>Key <input name=key type=password value=\"\"> %s</p>" % _mark(
        saved.get("key")))
    label = tlsclient.root_label(session.flash_root)
    parts.append("<p>Root %s<br>" % _esc(label))
    parts.append("<textarea name=root></textarea> ")
    parts.append("<input name=rootfile type=file> blank keeps the current root</p>")
    parts.append("<p><button name=reset_roots value=1>Reset to Let's Encrypt</button></p>")
    parts.append("<p><button name=recover value=1>Install last good build</button></p>")
    parts.append("<p><button type=submit>Save</button></p></form>")
    if session.status:
        parts.append("<p>%s</p>" % _esc(session.status))
    parts.append("</body></html>")
    return "".join(parts)


def screen(session):
    """SSID, password, portal address, and the WIFI QR beside them."""
    buf = bytearray(panel.PAGE)
    panel.draw_text(buf, session.ssid[:24], 16, 16)
    panel.draw_text(buf, session.password[:24], 16, 40)
    panel.draw_text(buf, session.portal[:40], 16, 64)
    panel.draw_text(buf, tlsclient.root_label(session.flash_root)[:40], 16, 88)
    if session.status:
        panel.draw_text(buf, session.status[:40], 16, 112)
    grid = qr.matrix(wifi_payload(session.ssid, session.password))
    qr.draw(buf, grid, 520, 16, 4, panel.set_pixel)
    return buf


def _hex_key(text):
    text = (text or "").strip()
    if len(text) < 32 or len(text) % 2:
        return ""
    for ch in text:
        if ch not in "0123456789abcdefABCDEF":
            return ""
    return text.lower()


def choose_roots(old_roots, form):
    """Return (choice, pems).

    choice is keep, set, reset, or bad. A blank paste and upload keeps the
    stored roots. Reset drops them so verification uses the ISRG files.
    """
    if str(form.get("reset_roots") or "") == "1":
        return "reset", []
    pasted = form.get("root") or ""
    uploaded = form.get("rootfile") or ""
    if not str(pasted).strip() and not str(uploaded).strip():
        kept = []
        for item in old_roots or []:
            pem = tlsclient.parse_root_pem(item)
            if pem:
                kept.append(pem)
            if len(kept) == 2:
                break
        return "keep", kept
    slots = []
    for blob in (pasted, uploaded):
        if not str(blob).strip():
            continue
        pem = tlsclient.parse_root_pem(blob)
        if not pem:
            return "bad", []
        if pem not in slots:
            slots.append(pem)
        if len(slots) == 2:
            break
    return "set", slots


def merge(old, form):
    """Blank inputs keep the stored value. Secrets are not read back from HTML."""
    old = old or {}
    old_nets = old.get("networks") or []
    networks = []
    for index in range(3):
        prev = old_nets[index] if index < len(old_nets) else {}
        ssid = form.get("ssid%d" % (index + 1), "")
        secret = form.get("pass%d" % (index + 1), "")
        if ssid == "":
            ssid = prev.get("ssid") or ""
        if secret == "":
            secret = prev.get("password") or ""
        if ssid:
            networks.append({"ssid": ssid, "password": secret})
    gateway = form.get("gateway", "")
    if gateway == "":
        gateway = old.get("gateway") or ""
    return networks, gateway


def save(session, form, now=None):
    """Test wifi and the gateway. A failure leaves the previous file bytes in place."""
    now = _clock(session.hw, now if now is not None else session.last)
    if not accept_client(session, session.client or "local", now):
        return "closed"
    path = update.config_path(session.flash_root)
    try:
        with open(path, "rb") as handle:
            before = handle.read()
    except OSError:
        before = None
    old = update.load_reader(session.flash_root) or {}
    networks, gateway = merge(old, form)
    key = old.get("key") or ""
    raw = _hex_key(form.get("key", ""))
    code = (form.get("code") or "").strip()
    choice, roots = choose_roots(old.get("roots") or [], form)
    if choice == "bad":
        session.status = "bad cert"
        return "fail"
    if gateway and not gateway.startswith("https://"):
        session.status = "failed"
        return "fail"
    if not update.try_wifi(session.hw, networks):
        session.status = "failed"
        return "fail"
    device = old.get("device_id") or ("pireader-" + mac_last4(session.hw.mac()))
    if choice == "set":
        cas = tlsclient.materialize(session.flash_root, roots, tlsclient.PENDING_NAMES)
    elif choice == "reset":
        cas = tlsclient.default_ca_paths(session.flash_root)
    else:
        cas = tlsclient.ca_paths(session.flash_root)
    if code:
        try:
            key = update.redeem_code(gateway, code, device, cas, session.hw)
        except (update.UpdateError, tlsclient.TlsError, ValueError, OSError):
            session.status = "failed"
            tlsclient.clear_named(session.flash_root, tlsclient.PENDING_NAMES)
            return "fail"
    elif raw:
        key = raw
    if not update.probe_gateway(gateway, key, device, cas, session.hw):
        session.status = "failed"
        tlsclient.clear_named(session.flash_root, tlsclient.PENDING_NAMES)
        _same(path, before)
        return "fail"
    data = {
        "device_id": device,
        "gateway": gateway,
        "networks": networks,
        "key": key,
    }
    if choice == "set":
        data["roots"] = roots
    elif choice == "keep" and roots:
        data["roots"] = roots
    update.save_reader(session.flash_root, data)
    tlsclient.clear_named(session.flash_root, tlsclient.PENDING_NAMES)
    if choice == "set":
        tlsclient.materialize(session.flash_root, roots, tlsclient.OVERRIDE_NAMES)
        tlsclient.clear_named(session.flash_root, tlsclient.OVERRIDE_NAMES[len(roots):])
    elif choice == "reset":
        tlsclient.clear_named(session.flash_root, tlsclient.OVERRIDE_NAMES)
    session.status = "saved"
    session.closed = "saved"
    if form.get("recover") != "1":
        st = state.load(session.hw.sd_root)
        st["pending_sync"] = 1
        state.save(session.hw.sd_root, st)
    if form.get("recover") == "1":
        try:
            update.recover(session.hw.sd_root, session.flash_root, session.hw)
            session.status = "recovered"
        except (update.UpdateError, tlsclient.TlsError, OSError, ValueError):
            session.status = "recover failed"
    return "ok"


def _same(path, before):
    if before is None:
        try:
            os_remove = __import__("os").remove
            os_remove(path)
        except OSError:
            pass
        return
    try:
        with open(path, "rb") as handle:
            after = handle.read()
    except OSError:
        return
    if after != before:
        state.atomic_write(path, before)


def handle(session, method, path, body, client_id, now=None, content_type=""):
    now = _clock(session.hw, now)
    if not accept_client(session, client_id, now):
        return 403, b"one client"
    if method == "GET" and path.split("?", 1)[0] in ("/", "/save"):
        return 200, page(session).encode("utf-8")
    if method == "POST" and path.split("?", 1)[0] == "/save":
        result = save(session, parse_request(body, content_type), now)
        text = page(session)
        if result == "ok":
            return 200, text.encode("utf-8")
        return 400, text.encode("utf-8")
    return 404, b"missing"


def show_screen(session):
    """Draw the QR screen through panel.Panel. PicoHardware has no show method."""
    image = screen(session)
    view = panel.Panel(session.hw, 10)
    partials = int(getattr(session.hw, "partials", 10) or 0)
    session.hw.partials = view.show(image, partials)
    session.hw.last_image = view.last_image
    session.hw.last_kind = view.last_kind
    return image


def keep_unconfigured(session, now):
    """Timeout on an unconfigured reader redraws the QR and stays open.

    A configured reader still closes. This never sleeps the panel.
    """
    poll(session, now)
    if session.closed not in ("idle", "timeout"):
        return False
    if update.configured(session.flash_root):
        return False
    session.closed = ""
    session.status = ""
    session.started = now
    session.last = now
    show_screen(session)
    return True


def serve(hw, flash_root=None, session=None, now=None):
    """One session. The AP credentials are the ones drawn on the panel.

    Blocks until save, or until idle or the 10 minute cap on a reader that
    already has a network and gateway. An unconfigured timeout redraws the QR
    and keeps the portal up, so the panel never sleeps blank.
    """
    if session is None:
        session = Session(hw, flash_root or hw.app_dir, now=now)
    hw.start_ap(session.ssid, session.password)
    show_screen(session)
    hw.setup_session = session
    if getattr(hw, "fake", False) and not getattr(hw, "portal_listen", False):
        return session
    import socket
    srv = socket.socket()
    try:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except OSError:
        pass
    srv.bind(("0.0.0.0", 80))
    srv.listen(1)
    srv.settimeout(1)
    try:
        while not session.closed:
            now = _clock(hw, None)
            if keep_unconfigured(session, now):
                continue
            if session.closed:
                break
            try:
                conn, addr = srv.accept()
            except OSError:
                continue
            client = addr[0] if isinstance(addr, tuple) else "client"
            if not accept_client(session, client, _clock(hw, None)):
                try:
                    conn.send(b"HTTP/1.0 403 Forbidden\r\nConnection: close\r\nContent-Length: 10\r\n\r\none client\n")
                except OSError:
                    pass
                conn.close()
                continue
            try:
                data = b""
                while b"\r\n\r\n" not in data and len(data) < 8192:
                    block = conn.recv(1024)
                    if not block:
                        break
                    data += block
                head, _, rest = data.partition(b"\r\n\r\n")
                line = head.split(b"\r\n", 1)[0].decode("utf-8")
                bits = line.split(" ")
                method = bits[0] if bits else "GET"
                target = bits[1] if len(bits) > 1 else "/"
                length = 0
                content_type = ""
                for row in head.split(b"\r\n")[1:]:
                    if row.lower().startswith(b"content-length:"):
                        length = int(row.split(b":", 1)[1].strip() or b"0")
                    elif row.lower().startswith(b"content-type:"):
                        content_type = row.split(b":", 1)[1].strip().decode("utf-8")
                while len(rest) < length:
                    block = conn.recv(1024)
                    if not block:
                        break
                    rest += block
                status, body = handle(
                    session, method, target, rest[:length], client, content_type=content_type)
                conn.send(b"HTTP/1.0 %d\r\nConnection: close\r\nContent-Length: %d\r\n\r\n" % (
                    status, len(body)) + body)
            except OSError:
                pass
            finally:
                conn.close()
    finally:
        srv.close()
        if hasattr(hw, "stop_ap"):
            hw.stop_ap()
    return session
