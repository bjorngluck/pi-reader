# LAN pages for the gateway. Stdlib only. Off until a password is saved.

import hashlib
import hmac
import html
import ipaddress
import json
import os
import re
import struct
import time
import zoneinfo
from datetime import datetime
from email import policy
from email.parser import BytesParser
from urllib.parse import quote

THEME = "theme"
THEME_MAX_AGE = 365 * 24 * 3600

import gateway.books as books
import gateway.jobs as jobs
import gateway.store as store

COOKIE = "pr_session"
TTL = 8 * 3600
_WINDOW = 300
_LIMIT = 5
_fails = {}
_BOOK = re.compile(r"^(.+)\.s(\d+)\.epbk$")
_LIGHT = (
    "--bg:#e8edf3;--surface:#ffffff;--text:#111827;--muted:#5b6472;"
    "--border:#a8b2c0;--nav:#dce3ed;--primary:#e60012;--accent:#00a651;"
    "--danger:#dc2626;--on-danger:#ffffff;--active:rgba(0,166,81,0.10);"
    "--err-bg:#fee2e2;--err-bd:#fecaca;--err-fg:#991b1b;"
    "--note-bg:#dbeafe;--note-bd:#93c5fd;--note-fg:#1e40af;"
    "--ok-bg:#d1fae5;--ok-bd:#a7f3d0;--ok-fg:#065f46;"
)
_DARK = (
    "--bg:#0a0f1c;--surface:#111827;--text:#f1f3f5;--muted:#a1a1aa;"
    "--border:#374151;--nav:#1e293b;--primary:#e60012;--accent:#00a651;"
    "--danger:#f87171;--on-danger:#0a0f1c;--active:rgba(0,166,81,0.15);"
    "--err-bg:rgba(185,28,28,0.25);--err-bd:#7f1d1d;--err-fg:#fca5a5;"
    "--note-bg:rgba(59,130,246,0.2);--note-bd:#1e3a8a;--note-fg:#93c5fd;"
    "--ok-bg:rgba(16,185,129,0.15);--ok-bd:#047857;--ok-fg:#6ee7b7;"
)
_STYLE = (
    ":root{" + _LIGHT + "}"
    "@media (prefers-color-scheme:dark){:root{" + _DARK + "}}"
    "html.light{" + _LIGHT + "}"
    "html.dark{" + _DARK + "}"
    "*{box-sizing:border-box}"
    "body{margin:0;background:var(--bg);color:var(--text);"
    "font-family:system-ui,-apple-system,\"Segoe UI\",Roboto,\"Helvetica Neue\",Arial,sans-serif;"
    "font-size:16px;line-height:1.45}"
    "#menu{position:absolute;opacity:0;width:1px;height:1px}"
    ".bar{display:flex;align-items:center;gap:0.5rem;background:var(--nav);"
    "border-bottom:1px solid var(--border);padding:0.4rem 0.75rem}"
    ".bar-title,.burger,.shade,.drawer{display:none}"
    ".desk,nav.login{display:flex;flex-wrap:wrap;gap:0.25rem;align-items:center;flex:1;"
    "overflow-x:auto;-webkit-overflow-scrolling:touch}"
    "nav.login{background:var(--nav);border-bottom:1px solid var(--border);padding:0.4rem 0.75rem}"
    ".desk a,nav.login a,.drawer a{display:inline-flex;align-items:center;min-height:44px;"
    "padding:0 0.75rem;color:var(--text);text-decoration:none;border-radius:0.5rem;white-space:nowrap}"
    ".desk a.active,.drawer a.active{color:var(--primary);font-weight:600;background:var(--active)}"
    ".themes{margin-left:auto;display:inline-flex;align-items:center}"
    "a[href=\"/ui/logout\"]{color:var(--danger)}"
    ".burger{align-items:center;justify-content:center;width:44px;height:44px;"
    "border-radius:0.5rem;cursor:pointer}"
    ".burger i{display:block;width:1.15rem;height:2px;background:var(--text);margin:3px 0}"
    ".sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}"
    "main{max-width:72rem;margin:0 auto;padding:1rem}"
    "h1{font-size:1.5rem;margin:0 0 1rem}"
    "h2{font-size:1.15rem;margin:0 0 0.75rem}"
    ".card{background:var(--surface);border:1px solid var(--border);border-radius:0.75rem;"
    "padding:1rem;margin:0 0 1rem}"
    ".card.tight{padding:0.75rem 0.9rem}"
    ".card.tight p{margin:0 0 0.25rem}"
    ".card.tight p:last-child{margin:0}"
    "p{margin:0 0 0.75rem}"
    ".muted,p.none{color:var(--muted)}"
    "a{color:var(--text)}"
    "table a{display:inline-flex;align-items:center;min-height:44px}"
    "table{width:100%;border-collapse:collapse}"
    "td,th{border-bottom:1px solid var(--border);padding:0.55rem 0.6rem;text-align:left;vertical-align:middle}"
    "th{color:var(--muted);font-weight:600}"
    "img{max-width:100%;height:auto;border-radius:0.4rem}"
    "label{display:block;margin:0 0 0.75rem}"
    "input,select,button{font:inherit}"
    "input:not([type=checkbox]),select{width:100%;min-height:44px;padding:0.4rem 0.6rem;"
    "border:1px solid var(--border);border-radius:0.5rem;background:var(--surface);color:var(--text)}"
    "input[type=file]{padding:0.45rem 0.5rem}"
    "input[type=checkbox]{width:1.15rem;height:1.15rem;min-height:0;margin-right:0.4rem}"
    "button,.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;"
    "padding:0.45rem 0.9rem;border:0;border-radius:0.5rem;background:var(--primary);color:#fff;"
    "font-weight:600;cursor:pointer;text-decoration:none}"
    "button.danger,.btn.danger{background:var(--danger);color:var(--on-danger)}"
    "td form{display:inline-flex;flex-wrap:wrap;align-items:center;gap:0.4rem;margin:0.15rem 0.4rem 0.15rem 0}"
    "td select{width:auto;min-width:7rem}"
    ".banner{padding:0.75rem 0.9rem;border-radius:0.6rem;border:1px solid;margin:0 0 1rem}"
    ".banner.error,p:has(>b){background:var(--err-bg);border-color:var(--err-bd);color:var(--err-fg)}"
    ".banner.note{background:var(--note-bg);border-color:var(--note-bd);color:var(--note-fg)}"
    ".banner.ok{background:var(--ok-bg);border-color:var(--ok-bd);color:var(--ok-fg)}"
    "p:has(>b){padding:0.75rem 0.9rem;border-radius:0.6rem;border:1px solid;margin:0 0 1rem}"
    "p:has(>b) b{font-weight:600}"
    ".shelf{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}"
    ".tile{display:block;color:var(--text);text-decoration:none;min-height:44px}"
    ".art{display:block;position:relative;aspect-ratio:2/3;border-radius:0.55rem;overflow:hidden;"
    "background:var(--nav);box-shadow:0 4px 12px rgba(0,0,0,0.18);transition:transform .15s ease}"
    ".art img,.art .ph{width:100%;height:100%;object-fit:cover;border-radius:0;display:block}"
    ".art .ph{display:flex;align-items:center;justify-content:center;padding:0.6rem;"
    "text-align:center;color:var(--muted);font-size:0.9rem}"
    ".tile:hover .art,.tile:focus .art{transform:scale(1.04)}"
    ".ttl{display:block;margin:0.45rem 0 0.15rem;font-weight:600}"
    ".tile .muted,.who .muted{display:block;font-size:0.85rem}"
    ".who{display:flex;flex-wrap:wrap;justify-content:center;gap:1.25rem;margin:0 0 1rem}"
    ".who a{display:block;width:8.5rem;text-align:center;text-decoration:none;color:var(--text)}"
    ".face{display:flex;align-items:center;justify-content:center;width:7.5rem;height:7.5rem;"
    "margin:0 auto;border-radius:0.7rem;overflow:hidden;background:var(--nav);"
    "box-shadow:0 4px 12px rgba(0,0,0,0.18);transition:transform .15s ease}"
    ".face img{width:100%;height:100%;object-fit:cover;border-radius:0}"
    ".face .ph{font-size:2.4rem;font-weight:700;color:var(--muted)}"
    ".who a:hover .face,.who a:focus .face{transform:scale(1.04)}"
    ".profile-head{display:flex;align-items:center;gap:1rem;margin:0 0 1rem}"
    ".profile-head .face{width:8rem;height:8rem;margin:0;flex:0 0 auto}"
    ".profile-head h1{margin:0 0 0.5rem}"
    ".head-acts{display:flex;flex-wrap:wrap;gap:0.5rem}"
    "main:has(.profile-head)>h1{display:none}"
    ".book-head{display:flex;flex-direction:column;align-items:center;gap:1rem;"
    "margin:0 0 1rem;text-align:center}"
    ".book-head .art{width:10rem;flex:0 0 auto}"
    ".book-head>div{min-width:0}"
    ".book-head h1{margin:0 0 0.5rem}"
    ".book-facts p{margin:0 0 0.25rem}"
    ".book-head .head-acts{justify-content:center}"
    ".who .meter{margin:0.35rem auto}"
    "main:has(.book-head)>h1{display:none}"
    "@media (min-width:640px){.book-head{flex-direction:row;align-items:flex-start;text-align:left}"
    ".book-head .art{width:12rem}.book-head .head-acts{justify-content:flex-start}}"
    ".rail{display:flex;gap:0.85rem;overflow-x:auto;scroll-snap-type:x mandatory;"
    "padding:0.15rem 0.1rem 0.6rem;-webkit-overflow-scrolling:touch}"
    ".rail .tile{flex:0 0 9.5rem;scroll-snap-align:start}"
    ".rail .art{margin:0 0 0.35rem}"
    ".meter{display:block;height:4px;margin:0.3rem 0 0.35rem;border-radius:2px;background:var(--border)}"
    ".meter i{display:block;height:100%;border-radius:2px;background:var(--accent)}"
    ".rail .tile>a{display:block;color:inherit;text-decoration:none}"
    ".book-modal .art{width:8rem;margin:0 auto 0.75rem}"
    ".book-modal p{margin:0 0 0.35rem}"
    ".pick form{margin:0.75rem 0}"
    ".pick select{width:100%}"
    ".pick .btn,.confirm-acts .btn,.confirm-acts button{width:100%}"
    ".confirm{display:none}"
    ".q{display:none}"
    ".modal:has(:target){display:flex}"
    ".modal:has(.confirm:target) .pick{display:none}"
    ".modal:has(.confirm:target) .confirm:target{display:block}"
    ".confirm-acts{display:flex;flex-direction:column;gap:0.5rem;margin:0.75rem 0 0}"
    ".confirm-acts .cancel{background:var(--nav);color:var(--text)}"
    ".pill{display:inline-flex;align-items:center;min-height:1.5rem;padding:0 0.55rem;"
    "border-radius:999px;font-size:0.8rem;font-weight:600}"
    ".pill.done{background:var(--ok-bg);color:var(--ok-fg)}"
    ".pill.failed{background:var(--err-bg);color:var(--err-fg)}"
    ".pill.running{background:var(--note-bg);color:var(--note-fg)}"
    ".pill.queued{background:var(--nav);color:var(--muted)}"
    ".modal{display:none;position:fixed;inset:0;z-index:40;align-items:center;"
    "justify-content:center;padding:1rem}"
    ".modal:target,.modal.open{display:flex}"
    ".modal .back{position:absolute;inset:0;background:rgba(0,0,0,0.45)}"
    ".modal .panel{position:relative;z-index:1;width:100%;max-width:28rem;max-height:90vh;"
    "overflow:auto;background:var(--surface);border:1px solid var(--border);"
    "border-radius:0.75rem;padding:1rem;box-shadow:0 12px 32px rgba(0,0,0,0.25)}"
    ".modal-head{display:flex;align-items:center;justify-content:space-between;gap:0.75rem;margin:0 0 0.75rem}"
    ".modal-head h2{margin:0}"
    ".modal .close{display:inline-flex;align-items:center;min-height:44px;padding:0 0.75rem;"
    "text-decoration:none;color:var(--muted);border:1px solid var(--border);border-radius:0.5rem}"
    ".readers{display:grid;grid-template-columns:repeat(auto-fill,minmax(16rem,1fr));gap:1rem}"
    ".readers .card{margin:0}"
    ".readers a.tile .card{height:100%}"
    "strong{font-weight:700}"
    "main:has(>p>b) .modal.need{display:block;position:static;padding:0;background:none}"
    "main:has(>p>b) .modal.need .back,main:has(>p>b) .modal.need .close{display:none}"
    "main:has(>p>b) .modal.need .panel{max-width:none;box-shadow:none}"
    ":focus{outline:2px solid var(--accent);outline-offset:2px}"
    "@media (min-width:640px){.shelf{grid-template-columns:repeat(3,minmax(0,1fr))}}"
    "@media (min-width:900px){.shelf{grid-template-columns:repeat(4,minmax(0,1fr))}}"
    "@media (min-width:1100px){.shelf{grid-template-columns:repeat(5,minmax(0,1fr))}}"
    "@media (max-width:767px){"
    ".desk{display:none}"
    ".bar{justify-content:space-between}"
    ".bar-title{display:block;font-size:1.15rem;font-weight:600}"
    ".burger{display:inline-flex;flex-direction:column}"
    "main{padding:0.75rem}"
    "body:has(.bar) main>h1{display:none}"
    ".shade{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.4);z-index:20}"
    ".drawer{display:flex;flex-direction:column;position:fixed;top:0;right:0;bottom:0;"
    "width:78%;max-width:260px;background:var(--surface);border-left:1px solid var(--border);"
    "padding:0.75rem;overflow:auto;z-index:30;transform:translateX(100%);"
    "transition:transform .25s ease;box-shadow:-8px 0 30px rgba(0,0,0,0.18)}"
    ".drawer a{display:flex;width:100%}"
    ".drawer .themes{margin:0.5rem 0;display:flex;flex-wrap:wrap}"
    "#menu:checked~.shade{display:block}"
    "#menu:checked~.drawer{transform:none}"
    "#menu:focus+.bar .burger{outline:2px solid var(--accent);outline-offset:2px}"
    "}"
    "@media (max-width:639px){"
    "table,thead,tbody,tr,th,td{display:block;width:100%}"
    "thead,tr:has(>th){display:none}"
    "tr{background:var(--surface);border:1px solid var(--border);border-radius:0.75rem;"
    "padding:0.75rem;margin:0 0 0.75rem}"
    "td,th{border:0;padding:0.2rem 0}"
    "td:first-child{font-weight:600;font-size:1.05rem}"
    "td:last-child{display:flex;flex-wrap:wrap;align-items:center;gap:0.4rem;margin-top:0.4rem}"
    "td form{margin:0}"
    "td select{flex:1;min-width:0}"
    "}"
)


def _card(inner):
    return '<div class="card">%s</div>' % inner


def _banner(message, kind="error"):
    if not message:
        return ""
    return '<p class="banner %s">%s</p>' % (html.escape(kind), html.escape(message))


def theme_of(value):
    if value in ("light", "dark", "auto"):
        return value
    return "auto"


def theme_back(path):
    if not isinstance(path, str) or not path.startswith("/ui/"):
        return "/ui"
    if path == "/ui/theme" or path.startswith("/ui/theme/") or ".." in path:
        return "/ui"
    for bad in ("\r", "\n", "\\"):
        if bad in path:
            return "/ui"
    return path


def theme_cookie(value):
    return "%s=%s; Path=/ui; HttpOnly; Secure; SameSite=Lax; Max-Age=%d" % (
        THEME, theme_of(value), THEME_MAX_AGE)


def _html_open(theme):
    theme = theme_of(theme)
    if theme in ("light", "dark"):
        return "<!DOCTYPE html><html class=\"%s\">" % theme
    return "<!DOCTYPE html><html>"


def _theme_switch(theme, here):
    theme = theme_of(theme)
    back = quote(theme_back(here), safe="/")
    bits = []
    for name, label in (("light", "Light"), ("dark", "Dark"), ("auto", "Auto")):
        kind = "active" if name == theme else "link"
        href = "/ui/theme?set=%s&back=%s" % (name, back)
        bits.append('<a class="%s" href="%s">%s</a>' % (
            kind, html.escape(href), html.escape(label)))
    return '<span class="themes">%s</span>' % "".join(bits)


def _nav_links(active):
    links = (
        ("books", "Books", "/ui/books"),
        ("profiles", "Profiles", "/ui/profiles"),
        ("upload", "Upload", "/ui/upload"),
        ("jobs", "Jobs", "/ui/jobs"),
        ("devices", "Devices", "/ui/devices"),
        ("firmware", "Firmware", "/ui/firmware"),
        ("settings", "Settings", "/ui/settings"),
    )
    nav = []
    for key, label, href in links:
        kind = "active" if key == active else "link"
        nav.append('<a class="%s" href="%s">%s</a>' % (
            html.escape(kind), html.escape(href), html.escape(label)))
    return "".join(nav)


def _modal(ident, heading, inner, opened=False, need=False):
    kind = "modal"
    if opened:
        kind += " open"
    if need:
        kind += " need"
    return (
        '<div id="%s" class="%s">'
        '<a class="back" href="#_" aria-label="%s"></a>'
        '<div class="panel"><div class="modal-head"><h2>%s</h2>'
        '<a class="close" href="#_">%s</a></div>%s</div></div>'
    ) % (
        html.escape(ident), kind, html.escape("Close"),
        html.escape(heading), html.escape("Close"), inner)


def _face(gateway, name):
    tag = _picture_tag(gateway, name, 120)
    if tag:
        return '<span class="face">%s</span>' % tag
    letter = name[:1].upper() if name else "?"
    return '<span class="face"><span class="ph">%s</span></span>' % html.escape(letter)


def _cover_art(gateway, title):
    if jobs.cover_path(gateway.data_dir, title):
        img = '<img src="/ui/cover/%s" alt="">' % html.escape(quote(title))
        return '<span class="art">%s</span>' % img
    return '<span class="art"><span class="ph">%s</span></span>' % html.escape(title)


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
    if not re.fullmatch(r"[0-9]{1,12}", exp_text) or not mac.isascii():
        return False
    exp = int(exp_text)
    if exp <= int(now):
        return False
    return hmac.compare_digest(_mac(secret, exp), mac)


def csrf_token(data_dir, cookie):
    secret = _secret(data_dir)
    if secret is None or not cookie:
        return ""
    return hmac.new(secret, b"csrf:" + cookie.encode("utf-8", "replace"), hashlib.sha256).hexdigest()


def csrf_ok(data_dir, cookie, token):
    good = csrf_token(data_dir, cookie)
    return bool(good) and isinstance(token, str) and token.isascii() and hmac.compare_digest(good, token)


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


def _display_zone(data_dir):
    name = store.display_timezone(data_dir) if data_dir else "UTC"
    try:
        return zoneinfo.ZoneInfo(name)
    except Exception:
        return zoneinfo.ZoneInfo("UTC")


def _utc(stamp, data_dir=None):
    try:
        stamp = int(stamp)
    except (TypeError, ValueError):
        stamp = 0
    zone = _display_zone(data_dir)
    try:
        when = datetime.fromtimestamp(stamp, zone)
    except (OverflowError, OSError, ValueError):
        when = datetime.fromtimestamp(0, zoneinfo.ZoneInfo("UTC"))
    label = when.tzname() or "UTC"
    return "%04d-%02d-%02d %02d:%02d:%02d %s" % (
        when.year, when.month, when.day, when.hour, when.minute, when.second, label)


def page(title, active, body, refresh=0, theme="auto", here="/ui/books"):
    links = _nav_links(active)
    tail = _theme_switch(theme, here) + '<a href="/ui/logout">%s</a>' % html.escape("Log out")
    fresh = '<meta http-equiv="refresh" content="%d">' % int(refresh) if refresh else ""
    return (
        _html_open(theme) + "<head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        + fresh
        + "<title>" + html.escape(title) + "</title><style>" + _STYLE
        + "</style></head><body>"
        + "<input type=\"checkbox\" id=\"menu\">"
        + "<header class=\"bar\"><strong class=\"bar-title\">" + html.escape(title)
        + "</strong><label class=\"burger\" for=\"menu\"><span class=\"sr\">"
        + html.escape("Menu") + "</span><i></i><i></i><i></i></label>"
        + "<nav class=\"desk\">" + links + tail + "</nav></header>"
        + "<label class=\"shade\" for=\"menu\"></label>"
        + "<nav class=\"drawer\">" + links + tail + "</nav>"
        + "<main><h1>" + html.escape(title) + "</h1>" + body
        + "</main></body></html>"
    )


def login_page(error="", theme="auto", here="/ui/login"):
    note = _banner(error)
    return (
        _html_open(theme) + "<head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>" + html.escape("Log in") + "</title><style>" + _STYLE
        + "</style></head><body><nav class=\"login\">" + _theme_switch(theme, here) + "</nav>"
        + "<main><h1>" + html.escape("Log in") + "</h1>"
        + note + "<div class=\"card\">"
        "<form method=\"post\" action=\"/ui/login\">"
        "<label>" + html.escape("Password")
        + " <input type=\"password\" name=\"password\"></label> "
        "<button type=\"submit\">" + html.escape("Log in")
        + "</button></form></div></main></body></html>"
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


def size_text(nbytes):
    """Bytes as MB, or GB from 1 GB up, one decimal."""
    if not isinstance(nbytes, int) or isinstance(nbytes, bool) or nbytes < 0:
        nbytes = 0
    if nbytes >= 1024 * 1024 * 1024:
        return "%.1f GB" % (nbytes / (1024 * 1024 * 1024))
    return "%.1f MB" % (nbytes / (1024 * 1024))


def books_body(gateway):
    order = []
    grouped = {}
    for name in gateway.book_names():
        found = _BOOK.match(name)
        title = found.group(1) if found else name
        size = found.group(2) if found else ""
        path = gateway.book_path(name)
        kb = ""
        if path:
            try:
                kb = size_text(os.path.getsize(path))
            except OSError:
                kb = ""
        if title not in grouped:
            grouped[title] = []
            order.append(title)
        bits = []
        if size:
            bits.append("%s px" % size)
        if kb:
            bits.append(kb)
        grouped[title].append(" · ".join(bits) if bits else "")
    tiles = []
    for title in order:
        meta = ", ".join(item for item in grouped[title] if item)
        tiles.append(
            '<a class="tile" href="/ui/book/%s">%s<span class="ttl">%s</span>'
            '<span class="muted">%s</span></a>' % (
                html.escape(quote(title)), _cover_art(gateway, title),
                html.escape(title), html.escape(meta)))
    if not tiles:
        return _card("<p class=\"none\">%s</p>" % html.escape("None."))
    return "<div class=\"shelf\">%s</div>" % "".join(tiles)


def _picture_tag(gateway, name, width):
    """Address includes the file time so a replaced picture is not the cached one."""
    path = store.profile_picture(gateway.data_dir, name)
    if not path:
        return ""
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        stamp = 0
    src = "/ui/profile-picture/%s?v=%d" % (quote(name), stamp)
    return '<img src="%s" alt="" width="%d">' % (html.escape(src), width)


def profiles_body(gateway, token, message=""):
    note = _banner(message)
    stored = store._read_json(store.progress_path(gateway.data_dir))
    profiles = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    cards = []
    for name in store.profile_names(gateway.data_dir):
        books_here = profiles.get(name)
        count = len(books_here) if isinstance(books_here, dict) else 0
        cards.append(
            '<a href="/ui/profile/%s">%s<span class="ttl">%s</span>'
            '<span class="muted">%s</span></a>' % (
                html.escape(quote(name)), _face(gateway, name),
                html.escape(name), html.escape(str(count))))
    form = (
        '<form method="post" action="/ui/profile?t=%s" enctype="multipart/form-data">'
        "<p><label>%s <input name=\"name\" maxlength=\"32\" required></label></p>"
        "<p><label>%s <input type=\"file\" name=\"picture\"></label></p>"
        "<p><button type=\"submit\">%s</button></p></form>"
    ) % (
        html.escape(token),
        html.escape("Name"),
        html.escape("Picture, optional (png or jpg, up to 2 MB)"),
        html.escape("Create"),
    )
    grid = '<div class="who">%s</div>' % "".join(cards) if cards else (
        "<p class=\"none\">%s</p>" % html.escape("None."))
    return "%s%s<p><a class=\"btn\" href=\"#new-profile\">%s</a></p>%s" % (
        note, grid, html.escape("New profile"),
        _modal("new-profile", "New profile", form, bool(message)))


def profile_body(gateway, token, name):
    """One profile: picture, books still being read, then books finished."""
    names = store.profile_names(gateway.data_dir)
    if name not in names:
        return None
    stored = store._read_json(store.progress_path(gateway.data_dir))
    profiles = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    here = profiles.get(name)
    if not isinstance(here, dict):
        here = {}
    known = {}
    for filename in gateway.book_names():
        path = gateway.book_path(filename)
        if not path:
            continue
        try:
            with open(path, "rb") as handle:
                head = handle.read(72)
        except OSError:
            continue
        if len(head) < 72 or not head.startswith(b"EPBK"):
            continue
        found = _BOOK.match(filename)
        title = found.group(1) if found else filename
        known[head[52:68].hex()] = (title, path, struct.unpack_from("<I", head, 20)[0])
    others = [item for item in names if item != name]
    options = "".join(
        '<option class="o%d" value="%s">%s</option>' % (
            index, html.escape(item), html.escape(item))
        for index, item in enumerate(others))
    asks = "".join(
        ".modal:has(option.o%d:checked) .q%d{display:block}" % (index, index)
        for index in range(len(others)))
    modals = []

    def book_modal(book, title, art, page_text, when_text, show_move):
        move = ""
        confirm_move = ""
        if show_move and others:
            asks_html = "".join(
                '<p class="q q%d">%s</p>' % (
                    index, html.escape("Move %s to %s?" % (title, item)))
                for index, item in enumerate(others))
            move = (
                '<form class="mv" id="mv-%s" method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
                '<input type="hidden" name="action" value="move">'
                '<input type="hidden" name="name" value="%s">'
                '<input type="hidden" name="book" value="%s">'
                '<label>%s <select name="to">%s</select></label>'
                '<p><a class="btn" href="#c-%s-m">%s</a></p></form>'
            ) % (
                html.escape(book), html.escape(token), html.escape(name), html.escape(book),
                html.escape("Move to"), options, html.escape(book), html.escape("Move"))
            confirm_move = (
                '<div class="confirm" id="c-%s-m">%s'
                '<div class="confirm-acts">'
                '<button type="submit" form="mv-%s">%s</button>'
                '<a class="btn cancel" href="#b-%s">%s</a>'
                '</div></div>'
            ) % (
                html.escape(book), asks_html, html.escape(book),
                html.escape("Confirm"), html.escape(book), html.escape("Cancel"))
        remove = (
            '<p><a class="btn danger" href="#c-%s-r">%s</a></p>'
        ) % (html.escape(book), html.escape("Remove from this profile"))
        confirm_remove = (
            '<div class="confirm" id="c-%s-r">'
            '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
            '<input type="hidden" name="action" value="remove">'
            '<input type="hidden" name="name" value="%s">'
            '<input type="hidden" name="book" value="%s">'
            '<p>%s</p>'
            '<div class="confirm-acts">'
            '<button class="danger" type="submit">%s</button>'
            '<a class="btn cancel" href="#b-%s">%s</a>'
            '</div></form></div>'
        ) % (
            html.escape(book), html.escape(token), html.escape(name), html.escape(book),
            html.escape("Remove %s from %s? Its page position on this profile is cleared." % (title, name)),
            html.escape("Confirm"), html.escape(book), html.escape("Cancel"))
        return (
            '<div class="modal" id="b-%s">'
            '<a class="back" href="#_" aria-label="%s"></a>'
            '<div class="panel"><div class="modal-head"><h2>%s</h2>'
            '<a class="close" href="#_">%s</a></div>'
            '<div class="book-modal">%s<p class="muted">%s</p><p class="muted">%s</p></div>'
            '<div class="pick">%s%s</div>%s%s</div></div>'
        ) % (
            html.escape(book), html.escape("Close"), html.escape(title), html.escape("Close"),
            art, html.escape(page_text), html.escape(when_text),
            move, remove, confirm_move, confirm_remove)

    progress = []
    finished = []
    for key, entry in here.items():
        page = entry.get("page") if isinstance(entry, dict) else None
        when = entry.get("last_read", 0) if isinstance(entry, dict) else 0
        if isinstance(when, bool) or not isinstance(when, int) or when <= 0:
            when = 0
        info = known.get(key) if isinstance(key, str) else None
        if info is None:
            label = "Unknown book " + key[:8] if isinstance(key, str) else "Unknown book"
            title = label
            title_html = html.escape(label)
            art = '<span class="art"><span class="ph">%s</span></span>' % html.escape(label)
            count = None
            show_move = False
        else:
            title, _path, count = info
            title_html = html.escape(title)
            art = _cover_art(gateway, title)
            show_move = True
        page_ok = not isinstance(page, bool) and isinstance(page, int)
        if page_ok and count is not None:
            page_text = "page %d of %d" % (page + 1, count)
            width = 0
            if count > 0:
                width = int(round(100.0 * (page + 1) / count))
                if width < 0:
                    width = 0
                if width > 100:
                    width = 100
            meter = '<span class="meter"><i style="width:%d%%"></i></span>' % width
        else:
            page_text = "-"
            meter = '<span class="meter"><i style="width:0%"></i></span>'
        when_text = _utc(when, gateway.data_dir) if when else "-"
        cover = art
        if isinstance(key, str) and store._hex_key(key):
            cover = '<a href="#b-%s">%s</a>' % (html.escape(key), art)
            modals.append(book_modal(key, title, art, page_text, when_text, show_move))
        row = (
            '<div class="tile">%s%s<span class="ttl">%s</span>'
            '<span class="muted">%s</span></div>'
        ) % (cover, meter, title_html, html.escape(page_text))
        done = info is not None and page_ok and page >= count - 1
        (finished if done else progress).append((when, row))
    progress.sort(key=lambda item: item[0], reverse=True)
    finished.sort(key=lambda item: item[0], reverse=True)

    def rail(rows):
        if not rows:
            return "<p class=\"none\">%s</p>" % html.escape("None.")
        return '<div class="rail">%s</div>' % "".join(item[1] for item in rows)

    edit = (
        '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
        '<input type="hidden" name="action" value="edit">'
        '<input type="hidden" name="name" value="%s">'
        "<p><label>%s <input name=\"new\" maxlength=\"32\" required value=\"%s\"></label></p>"
        "<p><label>%s <input type=\"file\" name=\"picture\"></label></p>"
        "<p><label><input type=\"checkbox\" name=\"clear\" value=\"1\"> %s</label></p>"
        "<p><button type=\"submit\">%s</button></p></form>"
    ) % (
        html.escape(token),
        html.escape(name),
        html.escape("Name"),
        html.escape(name),
        html.escape("Picture, optional (png or jpg, up to 2 MB)"),
        html.escape("Remove picture"),
        html.escape("Save"),
    )
    delete = ""
    delete_btn = ""
    if others:
        delete = (
            '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
            '<input type="hidden" name="action" value="delete">'
            '<input type="hidden" name="name" value="%s">'
            '<p><label><input type="checkbox" name="sure" value="1"> %s</label></p>'
            '<p><button class="danger" type="submit">%s</button></p></form>'
        ) % (
            html.escape(token), html.escape(name),
            html.escape("Delete this profile and its reading progress"),
            html.escape("Delete"))
        delete_btn = '<a class="btn danger" href="#delete">%s</a>' % html.escape("Delete")
    head = (
        '<div class="profile-head">%s<div><h1>%s</h1><div class="head-acts">'
        '<a class="btn" href="#edit">%s</a>%s</div></div></div>'
    ) % (_face(gateway, name), html.escape(name), html.escape("Edit"), delete_btn)
    parts = [
        head,
        _modal("edit", "Edit", edit, need=True),
        _card("<h2>%s</h2>%s" % (html.escape("In progress"), rail(progress))),
        _card("<h2>%s</h2>%s" % (html.escape("Finished"), rail(finished))),
    ]
    if delete:
        parts.append(_modal("delete", "Delete", delete, need=True))
    if asks:
        parts.append("<style>%s</style>" % asks)
    parts.extend(modals)
    return "".join(parts)


def check_profile(form):
    """Returns (fields, "") or (None, reason)."""
    if form is None:
        return None, "Bad form."
    name = form.get("name", ("", b""))[1].decode("utf-8", "replace").strip()
    if not store._stem(name):
        return None, "Name must be 1 to 32 characters with no dots or slashes."
    picture = None
    kind = None
    if "picture" in form and form["picture"][1]:
        picture = form["picture"][1]
        kind = jobs.cover_ext(picture)
        if kind is None:
            return None, "The picture must be a png or jpg of 2 MB or less."
    return {"name": name, "picture": picture, "kind": kind}, ""


def check_profile_action(form):
    """Returns (fields, "") or (None, reason)."""
    if form is None:
        return None, "Bad form."
    action = form.get("action", ("", b""))[1].decode("utf-8", "replace").strip()
    name = form.get("name", ("", b""))[1].decode("utf-8", "replace").strip()
    if action not in ("move", "delete", "edit", "remove"):
        return None, "Bad form."
    if not store._stem(name):
        return None, "Name must be 1 to 32 characters with no dots or slashes."
    if action == "edit":
        new = form.get("new", ("", b""))[1].decode("utf-8", "replace").strip()
        if not store._stem(new):
            return None, "Name must be 1 to 32 characters with no dots or slashes."
        clear = form.get("clear", ("", b""))[1].decode("utf-8", "replace").strip() == "1"
        picture = None
        kind = None
        if not clear and "picture" in form and form["picture"][1]:
            picture = form["picture"][1]
            kind = jobs.cover_ext(picture)
            if kind is None:
                return None, "The picture must be a png or jpg of 2 MB or less."
        return {
            "action": "edit",
            "name": name,
            "new": new,
            "picture": picture,
            "kind": kind,
            "clear": clear,
        }, ""
    if action == "delete":
        sure = form.get("sure", ("", b""))[1].decode("utf-8", "replace").strip()
        if sure != "1":
            return None, "Tick the box to delete."
        return {"action": "delete", "name": name}, ""
    if action == "remove":
        book = form.get("book", ("", b""))[1].decode("utf-8", "replace").strip()
        if not store._hex_key(book):
            return None, "That book is not on this profile."
        return {"action": "remove", "name": name, "book": book}, ""
    book = form.get("book", ("", b""))[1].decode("utf-8", "replace").strip()
    dest = form.get("to", ("", b""))[1].decode("utf-8", "replace").strip()
    if not store._hex_key(book):
        return None, "That book is not on this profile."
    if not store._stem(dest):
        return None, "Name must be 1 to 32 characters with no dots or slashes."
    return {"action": "move", "name": name, "book": book, "to": dest}, ""


def _reader_when(seen, data_dir=None):
    if isinstance(seen, bool) or not isinstance(seen, int) or seen <= 0:
        return "-"
    return _utc(seen, data_dir)


def _reader_firmware(version):
    if isinstance(version, bool) or not isinstance(version, int) or version <= 0:
        return "Unknown"
    return str(version)


def _reader_books(card):
    files = card.get("files") if isinstance(card, dict) else None
    if not isinstance(files, list):
        return []
    return [item for item in files if isinstance(item, dict)]


def _reader_facts(row, data_dir=None):
    card = row.get("card") if isinstance(row.get("card"), dict) else {}
    free = card.get("free")
    total = card.get("total")
    if isinstance(free, bool) or not isinstance(free, int) or free < 0:
        free = 0
    if isinstance(total, bool) or not isinstance(total, int) or total < 0:
        total = 0
    books = _reader_books(card)
    count = len(books)
    word = "book" if count == 1 else "books"
    return (
        '<p class="muted">%s %s</p>'
        '<p class="muted">%s %s</p>'
        '<p class="muted">%s</p>'
        '<p class="muted">%s</p>' % (
            html.escape("Last sync"), html.escape(_reader_when(row.get("seen"), data_dir)),
            html.escape("Firmware"), html.escape(_reader_firmware(row.get("version"))),
            html.escape("%s free of %s" % (size_text(free), size_text(total))),
            html.escape("%d %s" % (count, word))),
        books,
    )


def _book_title(name):
    found = _BOOK.match(name) if isinstance(name, str) else None
    if found:
        return found.group(1)
    return name if isinstance(name, str) else ""


def devices_body(gateway, message=""):
    rows = store.reader_rows(gateway.data_dir)
    note = _banner(message)
    if not rows:
        return note + _card(_banner("No reader has posted yet.", "note"))
    tiles = []
    for row in rows:
        facts, _books = _reader_facts(row, gateway.data_dir)
        tiles.append(
            '<a class="tile" href="/ui/device/%s"><div class="card tight">'
            '<p><strong>%s</strong></p>%s</div></a>' % (
                html.escape(quote(row["id"])),
                html.escape(row["name"]),
                facts))
    return note + '<div class="readers">%s</div>' % "".join(tiles)


def device_body(gateway, token, ident, message=""):
    row = store.reader_row(gateway.data_dir, ident)
    if row is None:
        return None
    facts, books = _reader_facts(row, gateway.data_dir)
    lines = [
        _banner(message),
        '<p><a href="/ui/devices">%s</a></p>' % html.escape("Devices"),
        '<div class="card tight"><p><strong>%s</strong></p>%s</div>' % (
            html.escape(row["name"]), facts),
    ]
    if not books:
        lines.append(_card("<p class=\"none\">%s</p>" % html.escape("None.")))
    for item in books:
        name = item.get("name") if isinstance(item.get("name"), str) else ""
        size = item.get("size")
        if isinstance(size, bool) or not isinstance(size, int):
            size = 0
        lines.append(
            '<div class="card tight"><p><strong>%s</strong></p>'
            '<p class="muted">%s</p></div>' % (
                html.escape(_book_title(name)), html.escape(size_text(size))))
    form = (
        '<form method="post" action="/ui/device-action?t=%s" enctype="multipart/form-data">'
        '<input type="hidden" name="action" value="rename">'
        '<input type="hidden" name="id" value="%s">'
        '<p><label>%s <input name="name" maxlength="32" required value="%s"></label></p>'
        '<p><button type="submit">%s</button></p></form>'
    ) % (
        html.escape(token),
        html.escape(row["id"]),
        html.escape("Name"),
        html.escape(row["name"]),
        html.escape("Save"),
    )
    lines.append(_card("<h2>%s</h2>%s" % (html.escape("Rename"), form)))
    forget = (
        '<div class="modal" id="forget">'
        '<a class="back" href="#_" aria-label="%s"></a>'
        '<div class="panel"><div class="modal-head"><h2>%s</h2>'
        '<a class="close" href="#_">%s</a></div>'
        '<div class="pick"><p><a class="btn danger" href="#c-forget">%s</a></p></div>'
        '<div class="confirm" id="c-forget">'
        '<form method="post" action="/ui/device-action?t=%s" enctype="multipart/form-data">'
        '<input type="hidden" name="action" value="forget">'
        '<input type="hidden" name="id" value="%s">'
        '<p>%s</p>'
        '<div class="confirm-acts">'
        '<button class="danger" type="submit">%s</button>'
        '<a class="btn cancel" href="#forget">%s</a>'
        '</div></form></div></div></div>'
    ) % (
        html.escape("Close"),
        html.escape(row["name"]),
        html.escape("Close"),
        html.escape("Forget this reader"),
        html.escape(token),
        html.escape(row["id"]),
        html.escape("Forget %s? It comes back the next time this reader syncs." % row["name"]),
        html.escape("Confirm"),
        html.escape("Cancel"),
    )
    lines.append(
        '<p><a class="btn danger" href="#forget">%s</a></p>%s' % (
            html.escape("Forget this reader"), forget))
    return "".join(lines)


def check_device_action(form):
    """Returns (fields, "") or (None, reason)."""
    if form is None:
        return None, "Bad form."
    action = form.get("action", ("", b""))[1].decode("utf-8", "replace").strip() or "rename"
    ident = form.get("id", ("", b""))[1].decode("utf-8", "replace").strip()
    if ident != "older" and not store._reader_id(ident):
        return None, "That reader is not known."
    if action == "forget":
        return {"action": "forget", "id": ident}, ""
    if action != "rename":
        return None, "Bad form."
    name = form.get("name", ("", b""))[1].decode("utf-8", "replace").strip()
    if not store.reader_name_ok(name):
        return None, "Name must be 1 to 32 characters."
    return {"action": "rename", "id": ident, "name": name}, ""


def firmware_body(gateway):
    try:
        data = json.loads(gateway.manifest())
        if not isinstance(data, dict):
            raise ValueError("manifest")
        when = os.path.getmtime(os.path.join(gateway.publish_dir, "manifest.json"))
    except (OSError, ValueError):
        return _card(_banner("Nothing published.", "note"))
    files = data.get("files")
    count = len(files) if isinstance(files, list) else 0
    version = data.get("version")
    channel = data.get("channel")
    return _card("<p>%s</p><p>%s</p><p>%s</p><p>%s</p>" % (
        html.escape("Version %s" % version),
        html.escape("Channel %s" % channel),
        html.escape("%d files" % count),
        html.escape(_utc(when, gateway.data_dir)),
    ))


def _timezone_choices():
    try:
        names = sorted(zoneinfo.available_timezones())
    except Exception:
        names = []
    if "UTC" not in names:
        names = ["UTC"] + names
    return names


def settings_body(gateway, token, message=""):
    current = store.display_timezone(gateway.data_dir)
    options = []
    for name in _timezone_choices():
        selected = " selected" if name == current else ""
        options.append(
            '<option value="%s"%s>%s</option>' % (
                html.escape(name), selected, html.escape(name)))
    form = (
        '<form method="post" action="/ui/settings-action?t=%s" enctype="multipart/form-data">'
        '<p><label>%s <select name="timezone">%s</select></label></p>'
        '<p><button type="submit">%s</button></p></form>'
    ) % (
        html.escape(token),
        html.escape("Timezone"),
        "".join(options),
        html.escape("Save"),
    )
    return "%s%s" % (
        _banner(message),
        _card(
            "<h2>%s</h2><p>%s</p>%s" % (
                html.escape("Timezone"),
                html.escape("Current display timezone: %s" % current),
                form)))


def check_settings_action(form):
    """Returns (fields, "") or (None, reason)."""
    if form is None:
        return None, "Bad form."
    name = form.get("timezone", ("", b""))[1].decode("utf-8", "replace").strip()
    try:
        zones = zoneinfo.available_timezones()
    except Exception:
        zones = set()
    if name not in zones:
        return None, "That timezone is not available."
    return {"timezone": name}, ""


def parse_form(ctype, body):
    """multipart/form-data into {name: (filename, bytes)}, or None when it does not parse."""
    if not str(ctype).lower().startswith("multipart/form-data"):
        return None
    try:
        head = b"Content-Type: " + str(ctype).encode("latin-1") + b"\r\n\r\n"
        msg = BytesParser(policy=policy.HTTP).parsebytes(head + body)
        if not msg.is_multipart():
            return None
        found = {}
        for part in msg.iter_parts():
            name = part.get_param("name", header="content-disposition")
            if isinstance(name, str):
                found[name] = (part.get_filename() or "", part.get_payload(decode=True) or b"")
        return found
    except Exception:
        return None


def check_upload(form):
    """Returns (fields, "") or (None, reason). fields feed Jobs.submit."""
    if form is None or "book" not in form:
        return None, "Choose a book file."
    filename, data = form["book"]
    ext = jobs.book_ext(filename, data)
    if ext is None:
        return None, "The book must be a real .epub, .pdf or .txt file."
    typed = form.get("title", ("", b""))[1].decode("utf-8", "replace")
    stem = filename.rsplit(".", 1)[0] if "." in filename else filename
    title = jobs.clean_title(typed, stem)
    if title is None:
        return None, "The title has no usable letters or digits."
    try:
        size = int(form.get("size", ("", b""))[1].decode("ascii", "replace").strip())
    except ValueError:
        size = 0
    if size not in jobs.SIZES:
        return None, "Size must be %d to %d." % (jobs.SIZES[0], jobs.SIZES[-1])
    cover = None
    kind = None
    if "cover" in form and form["cover"][1]:
        cover = form["cover"][1]
        kind = jobs.cover_ext(cover)
        if kind is None:
            return None, "The cover must be a png or jpg of 2 MB or less."
    return {"title": title, "size": size, "ext": ext, "data": data, "cover": cover, "cover_kind": kind}, ""


def upload_body(gateway, token, message="", limit_mb=32):
    if not books.renderer_ready():
        return _card(_banner("The renderer is not installed in this gateway."))
    folder = os.path.join(gateway.publish_dir, "books")
    if not os.path.isdir(folder):
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            pass
    if not os.access(folder, os.W_OK | os.X_OK):
        return _card(_banner("The books folder is not writable by the gateway."))
    note = _banner(message)
    options = "".join(
        '<option value="%d"%s>%d</option>' % (n, " selected" if n == 17 else "", n)
        for n in jobs.SIZES)
    form = (
        "<form method=\"post\" action=\"/ui/upload?t=%s\" enctype=\"multipart/form-data\">"
        "<p><label>Book (epub, pdf with text, or txt; up to %d MB) <input type=\"file\" name=\"book\" required></label></p>"
        "<p><label>Title <input name=\"title\" maxlength=\"80\"></label></p>"
        "<p><label>Text size px <select name=\"size\">%s</select></label></p>"
        "<p><label>Cover, optional (png or jpg, up to 2 MB) <input type=\"file\" name=\"cover\"></label></p>"
        "<p><button type=\"submit\">Convert</button></p></form>"
    ) % (html.escape(token), limit_mb, options)
    return "%s<p><a class=\"btn\" href=\"#upload\">%s</a></p>%s" % (
        note, html.escape("Upload a book"),
        _modal("upload", "Upload", form, bool(message)))


def jobs_body(rows, data_dir=None):
    if not rows:
        return _card(_banner("No uploads yet.", "note"))
    out = []
    for job in rows[:50]:
        when = job.get("finished") or job.get("started") or job.get("created") or 0
        state = str(job.get("state", ""))
        kind = state if state in ("queued", "running", "done", "failed") else "queued"
        error = str(job.get("error", ""))
        bits = [
            '<div class="card tight"><p><strong>%s</strong> <span class="pill %s">%s</span></p>'
            % (html.escape(str(job.get("title", ""))), html.escape(kind), html.escape(state)),
            '<p class="muted">%s %s</p>' % (
                html.escape("Text size px"), html.escape(str(job.get("size", "")))),
        ]
        if error:
            bits.append('<p class="muted">%s</p>' % html.escape(error))
        bits.append('<p class="muted">%s</p></div>' % html.escape(_utc(when, data_dir)))
        out.append("".join(bits))
    return "".join(out)


def _book_form(token, title, action, inner):
    return (
        '<form method="post" action="/ui/book?t=%s" enctype="multipart/form-data">'
        '<input type="hidden" name="action" value="%s"><input type="hidden" name="title" value="%s">%s</form>'
    ) % (html.escape(token), action, html.escape(title), inner)


def _book_head_info(path):
    """Full book id and page count, or empty values when the file is not a book."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(72)
    except OSError:
        return "", None
    if len(head) < 72 or not head.startswith(b"EPBK"):
        return "", None
    return head[52:68].hex(), struct.unpack_from("<I", head, 20)[0]


def book_body(gateway, token, title, message=""):
    """The page for one title, or None when no size of it exists."""
    folder = os.path.join(gateway.publish_dir, "books")
    files = books.title_files(folder, title)
    if not files:
        return None
    note = _banner(message)
    sizes = []
    file_sizes = []
    pages = []
    ids = []
    deletes = []
    for size, name in files:
        path = os.path.join(folder, name)
        sizes.append("%d px" % size)
        try:
            file_sizes.append(size_text(os.path.getsize(path)))
        except OSError:
            file_sizes.append("")
        ident, count = _book_head_info(path)
        pages.append(str(count) if count is not None else "-")
        if ident and ident not in ids:
            ids.append(ident)
        gone = _book_form(token, title, "delete", (
            '<input type="hidden" name="name" value="%s">'
            '<label><input type="checkbox" name="sure" value="1" required> Delete</label> '
            '<button class="danger" type="submit">Delete</button>') % html.escape(name))
        deletes.append((size, gone))
    facts = (
        '<div class="book-facts">'
        '<p class="muted">%s</p><p class="muted">%s</p>'
        '<p class="muted">%s</p><p class="muted">%s</p></div>'
    ) % (
        html.escape("Text sizes: %s" % ", ".join(sizes)),
        html.escape("File size: %s" % ", ".join(item for item in file_sizes if item)),
        html.escape("Page count: %s" % ", ".join(pages)),
        html.escape("Id: %s" % ", ".join(ids or ["-"])),
    )
    head = (
        '<div class="book-head">%s<div><h1>%s</h1>%s'
        '<div class="head-acts">'
        '<a class="btn" href="#rename">%s</a>'
        '<a class="btn" href="#cover">%s</a>'
        '<a class="btn" href="#size">%s</a>'
        '<a class="btn danger" href="#delete">%s</a>'
        '</div></div></div>'
    ) % (
        _cover_art(gateway, title), html.escape(title), facts,
        html.escape("Rename"), html.escape("Change cover"),
        html.escape("Add text size"), html.escape("Delete"),
    )
    known = {}
    for filename in gateway.book_names():
        path = gateway.book_path(filename)
        if not path:
            continue
        ident, count = _book_head_info(path)
        if ident:
            known[ident] = count
    stored = store._read_json(store.progress_path(gateway.data_dir))
    profiles = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    reading = []
    finished = []
    for pname in store.profile_names(gateway.data_dir):
        here = profiles.get(pname)
        if not isinstance(here, dict):
            continue
        for ident, entry in here.items():
            if not isinstance(ident, str) or ident not in ids:
                continue
            count = known.get(ident)
            page = entry.get("page") if isinstance(entry, dict) else None
            when = entry.get("last_read", 0) if isinstance(entry, dict) else 0
            if isinstance(when, bool) or not isinstance(when, int) or when <= 0:
                when = 0
            page_ok = not isinstance(page, bool) and isinstance(page, int)
            done = count is not None and page_ok and page >= count - 1
            extra = ""
            if not done:
                if page_ok and count is not None:
                    page_text = "page %d of %d" % (page + 1, count)
                    width = 0
                    if count > 0:
                        width = int(round(100.0 * (page + 1) / count))
                        if width < 0:
                            width = 0
                        if width > 100:
                            width = 100
                else:
                    page_text = "-"
                    width = 0
                extra = (
                    '<span class="meter"><i style="width:%d%%"></i></span>'
                    '<span class="muted">%s</span><span class="muted">%s</span>'
                ) % (width, html.escape(page_text), html.escape(_utc(when, gateway.data_dir) if when else "-"))
            tile = (
                '<a href="/ui/profile/%s">%s<span class="ttl">%s</span>%s</a>'
            ) % (
                html.escape(quote(pname)), _face(gateway, pname),
                html.escape(pname), extra)
            (finished if done else reading).append(tile)
    if not reading and not finished:
        readers = "<p class=\"none\">%s</p>" % html.escape("Nobody has opened this book yet.")
        rows = readers
    else:
        def who(tiles):
            if not tiles:
                return "<p class=\"none\">%s</p>" % html.escape("None.")
            return '<div class="who">%s</div>' % "".join(tiles)
        rows = (
            _card("<h2>%s</h2>%s" % (html.escape("Reading"), who(reading)))
            + _card("<h2>%s</h2>%s" % (html.escape("Finished"), who(finished)))
        )
    rename = _book_form(token, title, "rename", (
        '<p><label>New title <input name="new" maxlength="80" required></label> '
        '<button type="submit">Rename</button></p>'))
    cover = _book_form(token, title, "cover", (
        '<p><label>Cover (png or jpg, up to 2 MB) <input type="file" name="cover" required></label> '
        '<button type="submit">Set cover</button></p>'))
    if jobs.source_path(gateway.data_dir, title):
        have = set(size for size, _name in files)
        options = "".join('<option value="%d">%d</option>' % (n, n) for n in jobs.SIZES if n not in have)
        again = _book_form(token, title, "size", (
            '<p><label>Add text size px <select name="size">%s</select></label> '
            '<button type="submit">Convert</button></p>') % options)
    else:
        again = "<p class=\"muted\">%s</p>" % html.escape("The original file was not kept, so another text size needs a new upload.")
    pick = []
    confirms = []
    for size, gone in deletes:
        pick.append(
            '<p><a class="btn danger" href="#c-del-%d">%s</a></p>' % (
                size, html.escape("Delete %d px" % size)))
        confirms.append(
            '<div class="confirm" id="c-del-%d"><p>%s</p>%s'
            '<div class="confirm-acts">'
            '<a class="btn cancel" href="#delete">%s</a>'
            '</div></div>' % (
                size, html.escape("Delete %s at %d px?" % (title, size)),
                gone, html.escape("Cancel")))
    delete = (
        '<div class="modal" id="delete">'
        '<a class="back" href="#_" aria-label="%s"></a>'
        '<div class="panel"><div class="modal-head"><h2>%s</h2>'
        '<a class="close" href="#_">%s</a></div>'
        '<div class="pick">%s</div>%s</div></div>'
    ) % (
        html.escape("Close"), html.escape("Delete"), html.escape("Close"),
        "".join(pick), "".join(confirms))
    return "".join((
        note, head, rows,
        _modal("rename", "Rename", rename),
        _modal("cover", "Change cover", cover),
        _modal("size", "Add text size", again),
        delete,
    ))


def check_book(form):
    """Returns (fields, "") or (None, reason). fields name the change to make."""
    if form is None:
        return None, "Bad form."

    def text(name):
        return form.get(name, ("", b""))[1].decode("utf-8", "replace").strip()

    action = text("action")
    title = text("title")
    if action not in ("delete", "rename", "cover", "size") or jobs.clean_title(title) != title:
        return None, "Bad request."
    fields = {"action": action, "title": title}
    if action == "delete":
        name = text("name")
        parts = books.split_name(name)
        if parts is None or parts[0] != title or text("sure") != "1":
            return None, "Tick the box to delete."
        fields["name"] = name
    elif action == "rename":
        new = jobs.clean_title(text("new"))
        if new is None:
            return None, "The new title has no usable letters or digits."
        fields["new"] = new
    elif action == "cover":
        data = form.get("cover", ("", b""))[1]
        if jobs.cover_ext(data) is None:
            return None, "The cover must be a png or jpg of 2 MB or less."
        fields["cover"] = data
    else:
        try:
            size = int(text("size"))
        except ValueError:
            size = 0
        if size not in jobs.SIZES:
            return None, "Text size must be %d to %d." % (jobs.SIZES[0], jobs.SIZES[-1])
        fields["size"] = size
    return fields, ""
