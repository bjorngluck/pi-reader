# HTTPS gateway. The certificate is loaded from files that external automation
# drops in. There is no ACME client here. The context is rebuilt when those
# files change, and also on SIGHUP. HMAC is required on top of TLS.

import hashlib
import hmac
import html
import json
import logging
import os
import signal
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote

import gateway.books as books
import gateway.jobs as jobmod
import gateway.library as library
import gateway.sign as sign
import gateway.store as store
import gateway.web as web

log = logging.getLogger("gateway")

OPEN = {"/health"}
UPLOAD_MAX = 32 * 1024 * 1024
LOGIN_MAX = 4096
BOOK_POST_MAX = 3 * 1024 * 1024


def _safe(root, rel):
    rel = rel.replace("\\", "/").lstrip("/")
    if not rel or rel.startswith("../") or "/../" in "/%s/" % rel or rel == "..":
        return None
    full = os.path.normpath(os.path.join(root, rel))
    root_norm = os.path.normpath(root)
    if full != root_norm and not full.startswith(root_norm + os.sep):
        return None
    return full


class Gateway:
    def __init__(self, publish_dir, data_dir, now=None):
        self.publish_dir = publish_dir
        self.data_dir = data_dir
        self._now = now or __import__("time").time
        os.makedirs(self.data_dir, exist_ok=True)
        try:
            store.prepare_logs(self.data_dir)
        except OSError as exc:
            log.error(
                "%s is not writable (%s). On the host: "
                "mkdir -p gateway/deploy/local/logs && "
                "chown 10001:10001 gateway/deploy/local/logs",
                store.logs_dir(self.data_dir),
                exc,
            )
        self.books_dir = os.path.join(publish_dir, "books")
        self._jobs = None
        self._jobs_lock = threading.Lock()
        self.upload_lock = threading.Lock()

    def jobs(self):
        with self._jobs_lock:
            if self._jobs is None:
                self._jobs = jobmod.Jobs(self.data_dir, os.path.join(self.publish_dir, "books"))
            return self._jobs

    def now(self):
        return int(self._now())

    def manifest(self):
        path = os.path.join(self.publish_dir, "manifest.json")
        with open(path, "rb") as handle:
            return handle.read()

    def accepts_code(self, header):
        """True when the header is the user code. The code is not logged."""
        saved = store.user_code(self.data_dir)
        if not saved or not header:
            return False
        got = header.strip().encode("utf-8")
        return hmac.compare_digest(
            hashlib.sha256(got).digest(), hashlib.sha256(saved).digest())

    def book_names(self):
        folder = os.path.join(self.publish_dir, "books")
        try:
            names = os.listdir(folder)
        except OSError:
            return []
        found = []
        for name in names:
            if name.endswith(".epbk") and os.path.isfile(os.path.join(folder, name)):
                found.append(name)
        found.sort()
        return found

    def library(self):
        """Name, byte size and cover id of every book. The reader uses this to see what changed."""
        found = []
        for name in self.book_names():
            path = self.book_path(name)
            try:
                size = os.path.getsize(path)
            except (OSError, TypeError):
                continue
            found.append({"name": name, "size": size, "cover": books.cover_hash(path)})
        return found

    def book_path(self, name):
        if "/" in name or "\\" in name or not name.endswith(".epbk"):
            return None
        path = _safe(os.path.join(self.publish_dir, "books"), name)
        if path is None or not os.path.isfile(path):
            return None
        return path

    def book(self, name):
        path = self.book_path(name)
        if path is None:
            return None
        with open(path, "rb") as handle:
            return handle.read()

    def file(self, rel):
        path = _safe(os.path.join(self.publish_dir, "files"), rel)
        if path is None or not os.path.isfile(path):
            return None
        with open(path, "rb") as handle:
            return handle.read()

    def key_for(self, device_id):
        del device_id
        return store.user_code(self.data_dir)

    def authorized(self, device_id, method, path, body, signature):
        key = self.key_for(device_id)
        if key is None:
            return False
        return sign.verify_request(key, method, path, body, signature)


def make_handler(gateway):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            log.info("%s - %s", self.address_string(), fmt % args)

        def _send(self, status, body, content_type, headers=()):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            for key, value in headers:
                self.send_header(key, value)
            self.end_headers()
            if data:
                self.wfile.write(data)

        def _ui_on(self):
            if web.enabled(gateway.data_dir) and web.is_lan(self.client_address[0]):
                return True
            self._send(404, b"", "text/plain")
            return False

        def _ui_send(self, page, headers=(), status=200):
            extra = (
                ("Cache-Control", "no-store"),
                ("X-Content-Type-Options", "nosniff"),
                ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'"),
            ) + tuple(headers)
            self._send(status, page, "text/html; charset=utf-8", extra)

        def _drain(self, length):
            """Read and drop a body we are refusing, so the browser can read the answer."""
            left = min(length, 2 * UPLOAD_MAX)
            while left > 0:
                chunk = self.rfile.read(min(left, 65536))
                if not chunk:
                    break
                left -= len(chunk)

        def _ui_go(self, location, headers=()):
            self._send(303, b"", "text/plain", (("Location", location),) + tuple(headers))

        def _ui_cookie(self):
            return self._one_cookie(web.COOKIE)

        def _one_cookie(self, name):
            raw = self.headers.get("Cookie", "")
            prefix = name + "="
            for part in raw.split(";"):
                part = part.strip()
                if part.startswith(prefix):
                    return part[len(prefix):]
            return ""

        def _ui_theme(self):
            return web.theme_of(self._one_cookie(web.THEME))

        def _ui_page(self, title, active, body, refresh=0, status=200):
            self._ui_send(
                web.page(title, active, body, refresh, self._ui_theme(), self._path()),
                status=status)

        def _ui_login_html(self, error=""):
            self._ui_send(web.login_page(error, self._ui_theme(), self._path()))

        def _ui_get(self, path):
            if not self._ui_on():
                return
            if path == "/ui/theme":
                query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
                choice = (query.get("set") or [""])[0]
                back = web.theme_back((query.get("back") or [""])[0])
                headers = ()
                if choice in ("light", "dark", "auto"):
                    headers = (("Set-Cookie", web.theme_cookie(choice)),)
                self._ui_go(quote(back, safe="/"), headers)
                return
            if path == "/ui/login":
                self._ui_login_html()
                return
            if path == "/ui/logout":
                dead = "%s=; Path=/ui; HttpOnly; Secure; SameSite=Strict; Max-Age=0" % web.COOKIE
                self._ui_go("/ui/login", (("Set-Cookie", dead),))
                return
            if not web.valid_cookie(gateway.data_dir, self._ui_cookie(), gateway.now()):
                self._ui_go("/ui/login")
                return
            if path in ("/ui", "/ui/", "/ui/books"):
                self._ui_page("Books", "books", web.books_body(gateway))
                return
            if path == "/ui/upload":
                token = web.csrf_token(gateway.data_dir, self._ui_cookie())
                self._ui_page("Upload", "upload", web.upload_body(gateway, token))
                return
            if path == "/ui/profiles":
                token = web.csrf_token(gateway.data_dir, self._ui_cookie())
                self._ui_page("Profiles", "profiles", web.profiles_body(gateway, token))
                return
            if path.startswith("/ui/profile-picture/"):
                found = store.profile_picture(gateway.data_dir, path[len("/ui/profile-picture/"):])
                if found is None:
                    self._send(404, b"", "text/plain")
                    return
                try:
                    with open(found, "rb") as handle:
                        data = handle.read()
                except OSError:
                    self._send(404, b"", "text/plain")
                    return
                kind = "image/png" if found.endswith(".png") else "image/jpeg"
                self._send(200, data, kind, (
                    ("Cache-Control", "private, max-age=300"),
                    ("X-Content-Type-Options", "nosniff"),
                ))
                return
            if path.startswith("/ui/profile/"):
                name = path[len("/ui/profile/"):]
                token = web.csrf_token(gateway.data_dir, self._ui_cookie())
                body = web.profile_body(gateway, token, name)
                if body is None:
                    self._send(404, b"", "text/plain")
                    return
                self._ui_page(name, "profiles", body)
                return
            if path.startswith("/ui/book/"):
                title = path[len("/ui/book/"):]
                token = web.csrf_token(gateway.data_dir, self._ui_cookie())
                body = web.book_body(gateway, token, title)
                if body is None:
                    self._send(404, b"", "text/plain")
                    return
                self._ui_page(title, "books", body)
                return
            if path == "/ui/jobs":
                queue = gateway.jobs()
                self._ui_page(
                    "Jobs", "jobs", web.jobs_body(queue.list(), gateway.data_dir),
                    refresh=5 if queue.active() else 0)
                return
            if path.startswith("/ui/cover/"):
                found = jobmod.cover_path(gateway.data_dir, path[len("/ui/cover/"):])
                if found is None:
                    self._send(404, b"", "text/plain")
                    return
                try:
                    with open(found, "rb") as handle:
                        data = handle.read()
                except OSError:
                    self._send(404, b"", "text/plain")
                    return
                kind = "image/png" if found.endswith(".png") else "image/jpeg"
                self._send(200, data, kind, (
                    ("Cache-Control", "private, max-age=300"),
                    ("X-Content-Type-Options", "nosniff"),
                ))
                return
            if path == "/ui/devices":
                self._ui_page("Devices", "devices", web.devices_body(gateway))
                return
            if path.startswith("/ui/device/"):
                ident = path[len("/ui/device/"):]
                token = web.csrf_token(gateway.data_dir, self._ui_cookie())
                body = web.device_body(gateway, token, ident)
                if body is None:
                    self._send(404, b"", "text/plain")
                    return
                row = store.reader_row(gateway.data_dir, ident)
                title = row["name"] if row else "Devices"
                self._ui_page(title, "devices", body)
                return
            if path == "/ui/firmware":
                self._ui_page("Firmware", "firmware", web.firmware_body(gateway))
                return
            if path == "/ui/settings":
                token = web.csrf_token(gateway.data_dir, self._ui_cookie())
                self._ui_page("Settings", "settings", web.settings_body(gateway, token))
                return
            self._send(404, b"", "text/plain")

        def _ui_login(self, body):
            if not self._ui_on():
                return
            addr = self.client_address[0]
            now = gateway.now()
            if web.throttled(addr, now):
                self._send(429, b"", "text/plain")
                return
            try:
                text = body.decode("utf-8") if body else ""
            except UnicodeError:
                text = ""
            fields = parse_qs(text, keep_blank_values=True)
            pw = fields.get("password", [""])[0]
            if not web.check_password(gateway.data_dir, pw):
                web.note_fail(addr, now)
                self._ui_login_html("Wrong password")
                return
            token = web.make_cookie(gateway.data_dir, now)
            cookie = (
                "%s=%s; Path=/ui; HttpOnly; Secure; SameSite=Strict; Max-Age=28800"
                % (web.COOKIE, token)
            )
            self._ui_go("/ui/books", (("Set-Cookie", cookie),))

        def _ui_post(self, path, length):
            if path == "/ui/login":
                if length > LOGIN_MAX:
                    self._send(413, b"", "text/plain")
                    return
                self._ui_login(self.rfile.read(length) if length else b"")
                return
            if path == "/ui/upload":
                self._ui_upload(length)
                return
            if path == "/ui/book":
                self._ui_book(length)
                return
            if path == "/ui/profile":
                self._ui_profile(length)
                return
            if path == "/ui/profile-action":
                self._ui_profile_action(length)
                return
            if path == "/ui/device-action":
                self._ui_device_action(length)
                return
            if path == "/ui/settings-action":
                self._ui_settings_action(length)
                return
            self._send(404, b"", "text/plain")

        def _ui_book(self, length):
            if not self._ui_on():
                return
            cookie = self._ui_cookie()
            if not web.valid_cookie(gateway.data_dir, cookie, gateway.now()):
                self._drain(length)
                self._ui_go("/ui/login")
                return
            query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if not web.csrf_ok(gateway.data_dir, cookie, (query.get("t") or [""])[0]):
                self._drain(length)
                self._send(403, b"", "text/plain")
                return
            if length <= 0:
                self._send(411, b"", "text/plain")
                return
            if length > BOOK_POST_MAX:
                self._drain(length)
                self._send(413, b"", "text/plain")
                return
            if not gateway.upload_lock.acquire(False):
                self._drain(length)
                self._send(503, b"", "text/plain")
                return

            def again(message, status=400):
                self._ui_page(
                    "Books", "books", "<p><b>%s</b></p>" % html.escape(message) + web.books_body(gateway),
                    status=status)

            try:
                body = self.rfile.read(length)
                fields, why = web.check_book(web.parse_form(self.headers.get("Content-Type", ""), body))
                del body
                if fields is None:
                    again(why)
                    return
                title = fields["title"]
                queue = gateway.jobs()
                if queue.busy(title):
                    again("A job for this title is still running.", 409)
                    return
                where = "/ui/book/" + quote(title)
                try:
                    if fields["action"] == "delete":
                        library.delete(gateway.data_dir, gateway.books_dir, fields["name"])
                        where = "/ui/books"
                    elif fields["action"] == "rename":
                        new = library.rename(gateway.data_dir, gateway.books_dir, title, fields["new"])
                        where = "/ui/book/" + quote(new)
                    elif fields["action"] == "cover":
                        library.set_cover(gateway.data_dir, gateway.books_dir, title, fields["cover"])
                    else:
                        if not books.renderer_ready():
                            again("The renderer is not installed in this gateway.", 503)
                            return
                        job, why = queue.resize(title, fields["size"])
                        if job is None:
                            again(why, 409)
                            return
                        where = "/ui/jobs"
                except (ValueError, RuntimeError) as exc:
                    again(str(exc)[:200], 400)
                    return
                except OSError as exc:
                    log.info("book change failed: %s", type(exc).__name__)
                    again("The change failed.", 500)
                    return
            finally:
                gateway.upload_lock.release()
            self._ui_go(where)

        def _ui_profile(self, length):
            if not self._ui_on():
                return
            cookie = self._ui_cookie()
            if not web.valid_cookie(gateway.data_dir, cookie, gateway.now()):
                self._drain(length)
                self._ui_go("/ui/login")
                return
            query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if not web.csrf_ok(gateway.data_dir, cookie, (query.get("t") or [""])[0]):
                self._drain(length)
                self._send(403, b"", "text/plain")
                return
            if length <= 0:
                self._send(411, b"", "text/plain")
                return
            if length > BOOK_POST_MAX:
                self._drain(length)
                self._send(413, b"", "text/plain")
                return
            if not gateway.upload_lock.acquire(False):
                self._drain(length)
                self._send(503, b"", "text/plain")
                return
            token = web.csrf_token(gateway.data_dir, cookie)

            def again(message, status=400):
                self._ui_page(
                    "Profiles", "profiles", web.profiles_body(gateway, token, message),
                    status=status)

            try:
                body = self.rfile.read(length)
                fields, why = web.check_profile(web.parse_form(self.headers.get("Content-Type", ""), body))
                del body
                if fields is None:
                    again(why)
                    return
                try:
                    store.add_profile(gateway.data_dir, fields["name"])
                    if fields["picture"] is not None:
                        store.save_profile_picture(
                            gateway.data_dir, fields["name"], fields["picture"], fields["kind"])
                except ValueError as exc:
                    again(str(exc)[:200])
                    return
                except OSError as exc:
                    log.info("profile change failed: %s", type(exc).__name__)
                    again("The change failed.", 500)
                    return
            finally:
                gateway.upload_lock.release()
            self._ui_go("/ui/profiles")

        def _ui_profile_action(self, length):
            if not self._ui_on():
                return
            cookie = self._ui_cookie()
            if not web.valid_cookie(gateway.data_dir, cookie, gateway.now()):
                self._drain(length)
                self._ui_go("/ui/login")
                return
            query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if not web.csrf_ok(gateway.data_dir, cookie, (query.get("t") or [""])[0]):
                self._drain(length)
                self._send(403, b"", "text/plain")
                return
            if length <= 0:
                self._send(411, b"", "text/plain")
                return
            if length > BOOK_POST_MAX:
                self._drain(length)
                self._send(413, b"", "text/plain")
                return
            if not gateway.upload_lock.acquire(False):
                self._drain(length)
                self._send(503, b"", "text/plain")
                return
            token = web.csrf_token(gateway.data_dir, cookie)

            def show(message, name, status=400):
                body = web.profile_body(gateway, token, name) if name else None
                if body is None:
                    self._ui_page(
                        "Profiles", "profiles", web.profiles_body(gateway, token, message),
                        status=status)
                    return
                note = "<p><b>%s</b></p>" % html.escape(message)
                self._ui_page(name, "profiles", note + body, status=status)

            where = None
            try:
                body = self.rfile.read(length)
                form = web.parse_form(self.headers.get("Content-Type", ""), body)
                fields, why = web.check_profile_action(form)
                del body
                if fields is None:
                    guessed = ""
                    if form and "name" in form:
                        guessed = form["name"][1].decode("utf-8", "replace").strip()
                    show(why, guessed)
                    return
                try:
                    shown = fields["name"]
                    if fields["action"] == "delete":
                        store.delete_profile(gateway.data_dir, fields["name"])
                        where = "/ui/profiles"
                    elif fields["action"] == "edit":
                        if fields["name"] not in store.profile_names(gateway.data_dir):
                            raise ValueError("That profile does not exist.")
                        if fields["new"] != fields["name"]:
                            store.rename_profile(
                                gateway.data_dir, fields["name"], fields["new"])
                            shown = fields["new"]
                        if fields["clear"]:
                            store.clear_profile_picture(gateway.data_dir, fields["new"])
                        elif fields["picture"] is not None:
                            store.save_profile_picture(
                                gateway.data_dir, fields["new"],
                                fields["picture"], fields["kind"])
                        where = "/ui/profile/" + quote(fields["new"])
                    elif fields["action"] == "remove":
                        store.remove_book(
                            gateway.data_dir, fields["name"], fields["book"])
                        where = "/ui/profile/" + quote(fields["name"])
                    else:
                        store.move_book(
                            gateway.data_dir, fields["name"], fields["to"], fields["book"])
                        where = "/ui/profile/" + quote(fields["name"])
                except ValueError as exc:
                    if fields["action"] == "delete":
                        show(str(exc)[:200], "")
                    elif fields["action"] == "edit":
                        show(str(exc)[:200], shown)
                    else:
                        show(str(exc)[:200], fields["name"])
                    return
                except OSError as exc:
                    log.info("profile change failed: %s", type(exc).__name__)
                    if fields["action"] == "delete":
                        show("The change failed.", "", 500)
                    elif fields["action"] == "edit":
                        show("The change failed.", shown, 500)
                    else:
                        show("The change failed.", fields["name"], 500)
                    return
            finally:
                gateway.upload_lock.release()
            self._ui_go(where)

        def _ui_device_action(self, length):
            if not self._ui_on():
                return
            cookie = self._ui_cookie()
            if not web.valid_cookie(gateway.data_dir, cookie, gateway.now()):
                self._drain(length)
                self._ui_go("/ui/login")
                return
            query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if not web.csrf_ok(gateway.data_dir, cookie, (query.get("t") or [""])[0]):
                self._drain(length)
                self._send(403, b"", "text/plain")
                return
            if length <= 0:
                self._send(411, b"", "text/plain")
                return
            if length > BOOK_POST_MAX:
                self._drain(length)
                self._send(413, b"", "text/plain")
                return
            if not gateway.upload_lock.acquire(False):
                self._drain(length)
                self._send(503, b"", "text/plain")
                return
            token = web.csrf_token(gateway.data_dir, cookie)

            def show(message, ident, status=400):
                body = web.device_body(gateway, token, ident, message) if ident else None
                if body is None:
                    self._ui_page(
                        "Devices", "devices", web.devices_body(gateway, message),
                        status=status)
                    return
                row = store.reader_row(gateway.data_dir, ident)
                title = row["name"] if row else "Devices"
                self._ui_page(title, "devices", body, status=status)

            where = "/ui/devices"
            try:
                body = self.rfile.read(length)
                form = web.parse_form(self.headers.get("Content-Type", ""), body)
                fields, why = web.check_device_action(form)
                del body
                if fields is None:
                    guessed = ""
                    if form and "id" in form:
                        guessed = form["id"][1].decode("utf-8", "replace").strip()
                    show(why, guessed)
                    return
                try:
                    if fields["action"] == "forget":
                        store.forget_reader(gateway.data_dir, fields["id"])
                    else:
                        store.rename_reader(gateway.data_dir, fields["id"], fields["name"])
                        where = "/ui/device/" + quote(fields["id"])
                except ValueError as exc:
                    show(str(exc)[:200], fields["id"])
                    return
                except OSError as exc:
                    log.info("reader change failed: %s", type(exc).__name__)
                    show("The change failed.", fields["id"], 500)
                    return
            finally:
                gateway.upload_lock.release()
            self._ui_go(where)

        def _ui_settings_action(self, length):
            if not self._ui_on():
                return
            cookie = self._ui_cookie()
            if not web.valid_cookie(gateway.data_dir, cookie, gateway.now()):
                self._drain(length)
                self._ui_go("/ui/login")
                return
            query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if not web.csrf_ok(gateway.data_dir, cookie, (query.get("t") or [""])[0]):
                self._drain(length)
                self._send(403, b"", "text/plain")
                return
            if length <= 0:
                self._send(411, b"", "text/plain")
                return
            if length > BOOK_POST_MAX:
                self._drain(length)
                self._send(413, b"", "text/plain")
                return
            if not gateway.upload_lock.acquire(False):
                self._drain(length)
                self._send(503, b"", "text/plain")
                return
            token = web.csrf_token(gateway.data_dir, cookie)
            try:
                body = self.rfile.read(length)
                form = web.parse_form(self.headers.get("Content-Type", ""), body)
                fields, why = web.check_settings_action(form)
                del body
                if fields is None:
                    self._ui_page(
                        "Settings", "settings", web.settings_body(gateway, token, why),
                        status=400)
                    return
                try:
                    store.save_timezone(gateway.data_dir, fields["timezone"])
                except OSError as exc:
                    log.info("timezone save failed: %s", type(exc).__name__)
                    self._ui_page(
                        "Settings", "settings",
                        web.settings_body(gateway, token, "The change failed."),
                        status=500)
                    return
            finally:
                gateway.upload_lock.release()
            self._ui_go("/ui/settings")

        def _ui_upload(self, length):
            if not self._ui_on():
                return
            cookie = self._ui_cookie()
            if not web.valid_cookie(gateway.data_dir, cookie, gateway.now()):
                self._drain(length)
                self._ui_go("/ui/login")
                return
            query = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if not web.csrf_ok(gateway.data_dir, cookie, (query.get("t") or [""])[0]):
                self._drain(length)
                self._send(403, b"", "text/plain")
                return
            if length <= 0:
                self._send(411, b"", "text/plain")
                return
            if length > UPLOAD_MAX:
                self._drain(length)
                self._send(413, b"", "text/plain")
                return
            if not gateway.upload_lock.acquire(False):
                self._drain(length)
                self._send(503, b"", "text/plain")
                return
            token = web.csrf_token(gateway.data_dir, cookie)

            def again(message, status=400):
                self._ui_page(
                    "Upload", "upload", web.upload_body(gateway, token, message), status=status)

            try:
                body = self.rfile.read(length)
                fields, why = web.check_upload(web.parse_form(self.headers.get("Content-Type", ""), body))
                del body
                if fields is None:
                    again(why)
                    return
                if not books.renderer_ready():
                    again("The renderer is not installed in this gateway.", 503)
                    return
                job, why = gateway.jobs().submit(**fields)
                if job is None:
                    again(why, 409)
                    return
            finally:
                gateway.upload_lock.release()
            self._ui_go("/ui/jobs")

        def _path(self):
            return unquote(self.path.split("?", 1)[0])

        def _send_file(self, path):
            size = os.path.getsize(path)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(size))
            self.end_headers()
            with open(path, "rb") as handle:
                while True:
                    chunk = handle.read(65536)
                    if not chunk:
                        break
                    self.wfile.write(chunk)

        def _guard(self, method, body):
            path = self._path()
            if path in OPEN or path.startswith("/health"):
                return True
            device = self.headers.get("X-Device", "")
            signature = self.headers.get("X-Signature", "")
            if not gateway.authorized(device, method, path, body, signature):
                self._send(401, b"", "text/plain")
                return False
            return True

        def do_GET(self):
            if hasattr(self.server, "maybe_reload"):
                self.server.maybe_reload()
            path = self._path()
            if path == "/":
                self._send(302, b"", "text/plain", (("Location", "/ui"),))
                return
            if path == "/health":
                self._send(200, b"", "text/plain")
                return
            if path == "/ui" or path.startswith("/ui/"):
                self._ui_get(path)
                return
            if path.startswith("/files/") and (path.endswith(".py") or path.endswith(".pem")):
                body = gateway.file(path[len("/files/"):])
                if body is None:
                    self._send(404, b"", "text/plain")
                    return
                self._send(200, body, "application/octet-stream")
                return
            if path == "/library":
                if not gateway.accepts_code(self.headers.get("X-Code")):
                    self._send(401, b"", "text/plain")
                    return
                self._send(200, json.dumps(gateway.library()).encode("utf-8"), "application/json")
                return
            if path == "/books" or path.startswith("/books/"):
                if not gateway.accepts_code(self.headers.get("X-Code")):
                    self._send(401, b"", "text/plain")
                    return
                if path == "/books":
                    body = json.dumps(gateway.book_names()).encode("utf-8")
                    self._send(200, body, "application/json")
                    return
                name = path[len("/books/"):]
                file_path = gateway.book_path(name)
                if file_path is None:
                    self._send(404, b"", "text/plain")
                    return
                self._send_file(file_path)
                return
            if path.startswith("/profiles/"):
                if not gateway.accepts_code(self.headers.get("X-Code")):
                    self._send(401, b"", "text/plain")
                    return
                face = store.ready_face(gateway.data_dir, path[len("/profiles/"):])
                if face is None:
                    self._send(404, b"", "text/plain")
                    return
                if face is False:
                    self._send(500, b"", "text/plain")
                    return
                self._send_file(face)
                return
            if not self._guard("GET", b""):
                return
            if path == "/manifest.json":
                try:
                    body = gateway.manifest()
                except OSError:
                    self._send(404, b"", "text/plain")
                    return
                self._send(200, body, "application/json")
                return
            prefix = "/files/"
            if path.startswith(prefix):
                body = gateway.file(path[len(prefix):])
                if body is None:
                    self._send(404, b"", "text/plain")
                    return
                self._send(200, body, "application/octet-stream")
                return
            self._send(404, b"", "text/plain")

        def do_HEAD(self):
            if self._path() == "/":
                self._send(302, b"", "text/plain", (("Location", "/ui"),))
                return
            self.send_error(501, "Unsupported method (%r)" % self.command)

        def do_POST(self):
            if hasattr(self.server, "maybe_reload"):
                self.server.maybe_reload()
            length = int(self.headers.get("Content-Length", "0") or "0")
            path = self._path()
            if path == "/ui" or path.startswith("/ui/"):
                self._ui_post(path, length)
                return
            if path == "/log":
                if length < 1 or length > store.LOG_MAX:
                    self._send(413, b"", "text/plain")
                    return
                if not gateway.accepts_code(self.headers.get("X-Code")):
                    left = length
                    while left > 0:
                        chunk = self.rfile.read(4096 if left > 4096 else left)
                        if not chunk:
                            break
                        left -= len(chunk)
                    self._send(401, b"", "text/plain")
                    return
                try:
                    store.save_log(gateway.data_dir, self.rfile, length, gateway.now())
                except Exception:
                    self._send(500, b"", "text/plain")
                    return
                self._send(200, b"ok", "text/plain")
                return
            body = self.rfile.read(length) if length else b""
            if path == "/progress":
                if length > store.PROGRESS_MAX:
                    self._send(413, b"", "text/plain")
                    return
                if not gateway.accepts_code(self.headers.get("X-Code")):
                    self._send(401, b"", "text/plain")
                    return
                try:
                    incoming = json.loads(body.decode("utf-8")) if body else {}
                except (ValueError, UnicodeError):
                    self._send(400, b"", "text/plain")
                    return
                if not isinstance(incoming, dict):
                    self._send(400, b"", "text/plain")
                    return
                profiles = store.merge_progress(
                    gateway.data_dir, incoming.get("profiles"), incoming.get("card"))
                store.note_reader(
                    gateway.data_dir, incoming.get("reader"), incoming.get("card"),
                    gateway.now())
                payload = {
                    "time": gateway.now(),
                    "profiles": profiles,
                }
                renamed = store.live_renames(gateway.data_dir)
                if renamed:
                    payload["renamed"] = renamed
                card = store.saved_card(gateway.data_dir)
                if card is not None:
                    payload["card"] = card
                payload = json.dumps(payload).encode("utf-8")
                self._send(200, payload, "application/json")
                return
            if path not in OPEN and not self._guard("POST", body):
                return
            if path != "/report":
                self._send(404, b"", "text/plain")
                return
            try:
                json.loads(body.decode("utf-8"))
            except (ValueError, UnicodeError):
                self._send(400, b"", "text/plain")
                return
            store.append_report(gateway.data_dir, body)
            self._send(200, b"{\"ok\":true}", "application/json")

    return Handler


class TlsServer(ThreadingHTTPServer):
    """Plain accept, then wrap with the current context so a reload is visible."""

    def __init__(self, address, handler, cert_file, key_file):
        super().__init__(address, handler)
        self.cert_file = cert_file
        self.key_file = key_file
        self.ctx = None
        self._mtime = None
        self.reloads = 0
        self.reload_ssl()

    def reload_ssl(self):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(certfile=self.cert_file, keyfile=self.key_file)
        self.ctx = ctx
        self._mtime = _mtime(self.cert_file, self.key_file)
        self.reloads += 1
        log.info("tls context loaded")

    def maybe_reload(self):
        current = _mtime(self.cert_file, self.key_file)
        if current != self._mtime:
            self.reload_ssl()

    def get_request(self):
        sock, addr = super().get_request()
        self.maybe_reload()
        try:
            tls = self.ctx.wrap_socket(sock, server_side=True)
        except ssl.SSLError:
            sock.close()
            raise
        return tls, addr


def _mtime(cert_file, key_file):
    return (
        os.stat(cert_file).st_mtime_ns,
        os.stat(key_file).st_mtime_ns,
    )


def install_sighup(httpd):
    def handler(signum, frame):
        httpd.reload_ssl()
        log.info("sighup reloaded tls")

    signal.signal(signal.SIGHUP, handler)
    return handler


def serve(publish_dir, data_dir, cert_file, key_file, host="0.0.0.0", port=10443, now=None):
    gateway = Gateway(publish_dir, data_dir, now=now)
    httpd = TlsServer((host, port), make_handler(gateway), cert_file, key_file)
    httpd.gateway = gateway
    return httpd
