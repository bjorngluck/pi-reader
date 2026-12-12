# LAN pages for the gateway. Stdlib only. Off until a password is saved.

import hashlib
import hmac
import html
import ipaddress
import json
import os
import re
import time

import gateway.store as store

COOKIE = "pr_session"
TTL = 8 * 3600
_WINDOW = 300
_LIMIT = 5
_fails = {}
_BOOK = re.compile(r"^(.+)\.s(\d+)\.epbk$")


def _field(data, name, nbytes):
    value = data.get(name) if isinstance(data, dict) else None
    if not isinstance(value, str) or len(value) != nbytes * 2:
        return None
    try:
        raw = bytes.fromhex(value)
    except ValueError:
        return None
    if len(raw) != nbytes:
        return None
    return raw


def set_password(data_dir, pw):
    if isinstance(pw, str):
        pw = pw.encode("utf-8")
    salt = os.urandom(16)
    digest = hashlib.scrypt(pw, salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    store.save_web(data_dir, {
        "salt": salt.hex(),
        "hash": digest.hex(),
        "secret": os.urandom(32).hex(),
    })


def enabled(data_dir):
    data = store.load_web(data_dir)
    return (
        _field(data, "salt", 16) is not None
        and _field(data, "hash", 32) is not None
        and _field(data, "secret", 32) is not None
    )


def check_password(data_dir, pw):
    data = store.load_web(data_dir)
    salt = _field(data, "salt", 16)
    saved = _field(data, "hash", 32)
    if salt is None or saved is None:
        return False
    if isinstance(pw, str):
        pw = pw.encode("utf-8")
    try:
        digest = hashlib.scrypt(pw, salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    except (TypeError, ValueError):
        return False
    return hmac.compare_digest(digest, saved)


def _secret(data_dir):
    return _field(store.load_web(data_dir), "secret", 32)


def _mac(secret, exp):
    return hmac.new(secret, str(int(exp)).encode("ascii"), hashlib.sha256).hexdigest()


def make_cookie(data_dir, now):
    secret = _secret(data_dir)
    exp = int(now) + TTL
    return "%d.%s" % (exp, _mac(secret, exp))


def valid_cookie(data_dir, value, now):
    secret = _secret(data_dir)
    if secret is None or not isinstance(value, str) or "." not in value:
        return False
    exp_text, mac = value.split(".", 1)
    if not exp_text.isdigit():
        return False
    exp = int(exp_text)
    if exp <= int(now):
        return False
    return hmac.compare_digest(_mac(secret, exp), mac)


def is_lan(addr):
    try:
        ip = ipaddress.ip_address(addr)
    except ValueError:
        return False
    mapped = getattr(ip, "ipv4_mapped", None)
    if mapped is not None:
        ip = mapped
    return bool(ip.is_private or ip.is_loopback)


def _recent(addr, now):
    times = [stamp for stamp in _fails.get(addr, ()) if now - stamp < _WINDOW]
    _fails[addr] = times
    return times


def throttled(addr, now):
    return len(_recent(addr, now)) >= _LIMIT


def note_fail(addr, now):
    times = _recent(addr, now)
    times.append(now)
    _fails[addr] = times


def _utc(stamp):
    parts = time.gmtime(int(stamp))
    return "%04d-%02d-%02d %02d:%02d:%02d UTC" % parts[:6]


def page(title, active, body):
    links = (
        ("books", "Books", "/ui/books"),
        ("devices", "Devices", "/ui/devices"),
        ("firmware", "Firmware", "/ui/firmware"),
    )
    nav = []
    for key, label, href in links:
        kind = "active" if key == active else "link"
        nav.append('<a class="%s" href="%s">%s</a>' % (
            html.escape(kind), html.escape(href), html.escape(label)))
    nav.append('<a href="/ui/logout">%s</a>' % html.escape("Log out"))
    style = (
        "body{font-family:sans-serif;margin:2rem}"
        "nav a{margin-right:1rem}"
        "table{border-collapse:collapse}"
        "td,th{border:1px solid #ccc;padding:0.3rem 0.6rem;text-align:left}"
    )
    return (
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
        "<title>%s</title><style>%s</style></head><body><nav>%s</nav><h1>%s</h1>%s"
        "</body></html>"
    ) % (html.escape(title), style, "".join(nav), html.escape(title), body)


def login_page(error=""):
    note = "<p>%s</p>" % html.escape(error) if error else ""
    return (
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>%s</title>"
        "<style>body{font-family:sans-serif;margin:2rem}</style></head><body>"
        "<h1>%s</h1>%s<form method=\"post\" action=\"/ui/login\">"
        "<label>%s <input type=\"password\" name=\"password\"></label> "
        "<button type=\"submit\">%s</button></form></body></html>"
    ) % (
        html.escape("Log in"),
        html.escape("Log in"),
        note,
        html.escape("Password"),
        html.escape("Log in"),
    )


def _book_id(path):
    try:
        with open(path, "rb") as handle:
            head = handle.read(68)
    except OSError:
        return ""
    if len(head) < 68 or not head.startswith(b"EPBK"):
        return ""
    return head[52:68].hex()[:8]


def books_body(gateway):
    rows = []
    for name in gateway.book_names():
        found = _BOOK.match(name)
        title = found.group(1) if found else name
        size = found.group(2) if found else ""
        path = gateway.book_path(name)
        kb = ""
        ident = ""
        if path:
            try:
                kb = str(os.path.getsize(path) // 1024)
            except OSError:
                kb = ""
            ident = _book_id(path)
        rows.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            html.escape(title), html.escape(size), html.escape(kb), html.escape(ident)))
    head = "<tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        html.escape("Title"), html.escape("Size px"), html.escape("File KB"), html.escape("Id"))
    return "<table>%s%s</table>" % (head, "".join(rows))


def devices_body(gateway):
    card = store.saved_card(gateway.data_dir)
    if card is None:
        return "<p>%s</p>" % html.escape("No reader has posted yet.")
    try:
        synced = _utc(os.path.getmtime(store.progress_path(gateway.data_dir)))
    except OSError:
        synced = ""
    free = card.get("free")
    total = card.get("total")
    if isinstance(free, bool) or not isinstance(free, int) or free < 0:
        free = 0
    if isinstance(total, bool) or not isinstance(total, int) or total < 0:
        total = 0
    lines = [
        "<p>%s %s</p>" % (html.escape("Last sync"), html.escape(synced)),
        "<p>%s</p>" % html.escape("%d KB of %d KB" % (free // 1024, total // 1024)),
    ]
    rows = []
    for item in card.get("files") or []:
        if not isinstance(item, dict):
            continue
        name = item.get("name") if isinstance(item.get("name"), str) else ""
        size = item.get("size")
        if isinstance(size, bool) or not isinstance(size, int):
            size = 0
        ident = item.get("book_id") if isinstance(item.get("book_id"), str) else ""
        rows.append("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            html.escape(name), html.escape(str(size // 1024)), html.escape(ident)))
    head = "<tr><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        html.escape("File"), html.escape("KB"), html.escape("Id"))
    lines.append("<table>%s%s</table>" % (head, "".join(rows)))
    lines.append("<p>%s</p>" % html.escape("Firmware: not reported yet"))
    lines.append("<p>%s</p>" % html.escape(
        "Readers share one code, so this is the last card any reader posted."))
    return "".join(lines)


def firmware_body(gateway):
    try:
        data = json.loads(gateway.manifest())
        if not isinstance(data, dict):
            raise ValueError("manifest")
        when = os.path.getmtime(os.path.join(gateway.publish_dir, "manifest.json"))
    except (OSError, ValueError):
        return "<p>%s</p>" % html.escape("Nothing published.")
    files = data.get("files")
    count = len(files) if isinstance(files, list) else 0
    version = data.get("version")
    channel = data.get("channel")
    return "<p>%s</p><p>%s</p><p>%s</p><p>%s</p>" % (
        html.escape("Version %s" % version),
        html.escape("Channel %s" % channel),
        html.escape("%d files" % count),
        html.escape(_utc(when)),
    )
