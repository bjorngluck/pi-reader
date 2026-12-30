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
from email import policy
from email.parser import BytesParser
from urllib.parse import quote

import gateway.books as books
import gateway.jobs as jobs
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


def _utc(stamp):
    parts = time.gmtime(int(stamp))
    return "%04d-%02d-%02d %02d:%02d:%02d UTC" % parts[:6]


def page(title, active, body, refresh=0):
    links = (
        ("books", "Books", "/ui/books"),
        ("profiles", "Profiles", "/ui/profiles"),
        ("upload", "Upload", "/ui/upload"),
        ("jobs", "Jobs", "/ui/jobs"),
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
    fresh = '<meta http-equiv="refresh" content="%d">' % int(refresh) if refresh else ""
    return (
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\">%s"
        "<title>%s</title><style>%s</style></head><body><nav>%s</nav><h1>%s</h1>%s"
        "</body></html>"
    ) % (fresh, html.escape(title), style, "".join(nav), html.escape(title), body)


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


def size_text(nbytes):
    """Bytes as MB, or GB from 1 GB up, one decimal."""
    if not isinstance(nbytes, int) or isinstance(nbytes, bool) or nbytes < 0:
        nbytes = 0
    if nbytes >= 1024 * 1024 * 1024:
        return "%.1f GB" % (nbytes / (1024 * 1024 * 1024))
    return "%.1f MB" % (nbytes / (1024 * 1024))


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
                kb = size_text(os.path.getsize(path))
            except OSError:
                kb = ""
            ident = _book_id(path)
        cover = ""
        if jobs.cover_path(gateway.data_dir, title):
            cover = '<img src="/ui/cover/%s" alt="" width="48">' % html.escape(quote(title))
        link = '<a href="/ui/book/%s">%s</a>' % (html.escape(quote(title)), html.escape(title))
        rows.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            cover, link, html.escape(size), html.escape(kb), html.escape(ident)))
    head = "<tr><th></th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        html.escape("Title"), html.escape("Text size px"), html.escape("File size"), html.escape("Id"))
    return "<table>%s%s</table>" % (head, "".join(rows))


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
    note = "<p><b>%s</b></p>" % html.escape(message) if message else ""
    stored = store._read_json(store.progress_path(gateway.data_dir))
    profiles = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    rows = []
    for name in store.profile_names(gateway.data_dir):
        books_here = profiles.get(name)
        count = len(books_here) if isinstance(books_here, dict) else 0
        picture = _picture_tag(gateway, name, 48)
        link = '<a href="/ui/profile/%s">%s</a>' % (html.escape(quote(name)), html.escape(name))
        rows.append("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            picture, link, html.escape(str(count))))
    head = "<tr><th></th><th>%s</th><th>%s</th></tr>" % (
        html.escape("Name"), html.escape("Books"))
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
    return "%s<table>%s%s</table>%s" % (note, head, "".join(rows), form)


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
        '<option value="%s">%s</option>' % (html.escape(item), html.escape(item))
        for item in others)

    def action_cell(book, show_move):
        parts = []
        if show_move and others:
            parts.append((
                '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
                '<input type="hidden" name="action" value="move">'
                '<input type="hidden" name="name" value="%s">'
                '<input type="hidden" name="book" value="%s">'
                '<select name="to">%s</select> '
                '<button type="submit">%s</button></form>'
            ) % (
                html.escape(token), html.escape(name), html.escape(book),
                options, html.escape("Move")))
        parts.append((
            '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
            '<input type="hidden" name="action" value="remove">'
            '<input type="hidden" name="name" value="%s">'
            '<input type="hidden" name="book" value="%s">'
            '<button type="submit">%s</button></form>'
        ) % (
            html.escape(token), html.escape(name), html.escape(book),
            html.escape("Remove")))
        return "<td>%s</td>" % " ".join(parts)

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
            title_html = html.escape(label)
            count = None
            move = action_cell(key, False) if isinstance(key, str) else "<td></td>"
        else:
            title, _path, count = info
            title_html = '<a href="/ui/book/%s">%s</a>' % (
                html.escape(quote(title)), html.escape(title))
            move = action_cell(key, True)
        page_ok = not isinstance(page, bool) and isinstance(page, int)
        if page_ok and count is not None:
            page_text = "page %d of %d" % (page + 1, count)
        else:
            page_text = "-"
        when_text = _utc(when) if when else "-"
        row = "<tr><td>%s</td><td>%s</td><td>%s</td>%s</tr>" % (
            title_html, html.escape(page_text), html.escape(when_text), move)
        done = info is not None and page_ok and page >= count - 1
        (finished if done else progress).append((when, row))
    progress.sort(key=lambda item: item[0], reverse=True)
    finished.sort(key=lambda item: item[0], reverse=True)

    def table(rows):
        if not rows:
            return "<p>%s</p>" % html.escape("None.")
        head = "<tr><th>%s</th><th>%s</th><th>%s</th><th></th></tr>" % (
            html.escape("Title"), html.escape("Page"), html.escape("Last read"))
        return "<table>%s%s</table>" % (head, "".join(item[1] for item in rows))

    tag = _picture_tag(gateway, name, 96)
    shown = "<p>%s</p>" % tag if tag else ""
    edit = (
        "<h2>%s</h2>"
        '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
        '<input type="hidden" name="action" value="edit">'
        '<input type="hidden" name="name" value="%s">'
        "<p><label>%s <input name=\"new\" maxlength=\"32\" required value=\"%s\"></label></p>"
        "<p><label>%s <input type=\"file\" name=\"picture\"></label></p>"
        "<p><label><input type=\"checkbox\" name=\"clear\" value=\"1\"> %s</label></p>"
        "<p><button type=\"submit\">%s</button></p></form>"
    ) % (
        html.escape("Edit"),
        html.escape(token),
        html.escape(name),
        html.escape("Name"),
        html.escape(name),
        html.escape("Picture, optional (png or jpg, up to 2 MB)"),
        html.escape("Remove picture"),
        html.escape("Save"),
    )
    delete = ""
    if others:
        delete = (
            '<form method="post" action="/ui/profile-action?t=%s" enctype="multipart/form-data">'
            '<input type="hidden" name="action" value="delete">'
            '<input type="hidden" name="name" value="%s">'
            '<p><label><input type="checkbox" name="sure" value="1"> %s</label></p>'
            '<p><button type="submit">%s</button></p></form>'
        ) % (
            html.escape(token), html.escape(name),
            html.escape("Delete this profile and its reading progress"),
            html.escape("Delete"))
    return "%s%s<h2>%s</h2>%s<h2>%s</h2>%s%s" % (
        shown, edit, html.escape("In progress"), table(progress),
        html.escape("Finished"), table(finished), delete)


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
        "<p>%s</p>" % html.escape("%s free of %s" % (size_text(free), size_text(total))),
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
            html.escape(name), html.escape(size_text(size)), html.escape(ident)))
    head = "<tr><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        html.escape("File"), html.escape("Size"), html.escape("Id"))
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
        return "<p>%s</p>" % html.escape("The renderer is not installed in this gateway.")
    folder = os.path.join(gateway.publish_dir, "books")
    if not os.path.isdir(folder):
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            pass
    if not os.access(folder, os.W_OK | os.X_OK):
        return "<p>%s</p>" % html.escape("The books folder is not writable by the gateway.")
    note = "<p><b>%s</b></p>" % html.escape(message) if message else ""
    options = "".join(
        '<option value="%d"%s>%d</option>' % (n, " selected" if n == 17 else "", n)
        for n in jobs.SIZES)
    return (
        "%s<form method=\"post\" action=\"/ui/upload?t=%s\" enctype=\"multipart/form-data\">"
        "<p><label>Book (epub, pdf with text, or txt; up to %d MB) <input type=\"file\" name=\"book\" required></label></p>"
        "<p><label>Title <input name=\"title\" maxlength=\"80\"></label></p>"
        "<p><label>Text size px <select name=\"size\">%s</select></label></p>"
        "<p><label>Cover, optional (png or jpg, up to 2 MB) <input type=\"file\" name=\"cover\"></label></p>"
        "<p><button type=\"submit\">Convert</button></p></form>"
    ) % (note, html.escape(token), limit_mb, options)


def jobs_body(rows):
    if not rows:
        return "<p>%s</p>" % html.escape("No uploads yet.")
    out = []
    for job in rows[:50]:
        when = job.get("finished") or job.get("started") or job.get("created") or 0
        out.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            html.escape(str(job.get("title", ""))), html.escape(str(job.get("size", ""))),
            html.escape(str(job.get("state", ""))), html.escape(str(job.get("error", ""))),
            html.escape(_utc(when))))
    head = "<tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        "Title", "Text size px", "State", "Error", "Time")
    return "<table>%s%s</table>" % (head, "".join(out))


def _book_form(token, title, action, inner):
    return (
        '<form method="post" action="/ui/book?t=%s" enctype="multipart/form-data">'
        '<input type="hidden" name="action" value="%s"><input type="hidden" name="title" value="%s">%s</form>'
    ) % (html.escape(token), action, html.escape(title), inner)


def book_body(gateway, token, title, message=""):
    """The page for one title, or None when no size of it exists."""
    folder = os.path.join(gateway.publish_dir, "books")
    files = books.title_files(folder, title)
    if not files:
        return None
    note = "<p><b>%s</b></p>" % html.escape(message) if message else ""
    shown = ""
    if jobs.cover_path(gateway.data_dir, title):
        shown = '<p><img src="/ui/cover/%s" alt="" width="96"></p>' % html.escape(quote(title))
    rows = []
    for size, name in files:
        path = os.path.join(folder, name)
        on_reader = "yes" if books.cover_hash(path) else "no"
        gone = _book_form(token, title, "delete", (
            '<input type="hidden" name="name" value="%s">'
            '<label><input type="checkbox" name="sure" value="1" required> Delete</label> '
            '<button type="submit">Delete</button>') % html.escape(name))
        try:
            nbytes = size_text(os.path.getsize(path))
        except OSError:
            nbytes = ""
        rows.append("<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            size, html.escape(nbytes), on_reader, gone))
    table = "<table><tr><th>Text size px</th><th>File size</th><th>Cover on reader</th><th></th></tr>%s</table>" % "".join(rows)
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
        again = "<p>%s</p>" % html.escape("The original file was not kept, so another text size needs a new upload.")
    return note + shown + table + rename + cover + again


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
