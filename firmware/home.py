# Labels for the top list. The book loop stays free of the radio.

TOP = ("Continue reading", "Settings", "Books")
REFRESH_MIN = 1
REFRESH_MAX = 99
IDLE_MIN_MIN = 1
IDLE_MIN_MAX = 30


def settings_rows(saved):
    state = "saved" if saved else "not set"
    return (
        "Check for updates",
        "Sync books",
        "Storage",
        "Refresh",
        "Sleep",
        "Upload log",
        "Wi-Fi, " + state,
    )


def later_line():
    return "Not on this reader yet"


_tried = None
_busy = False
_again = False
_saved = None
_saved_read = False


def sending():
    """True while the daily post owns the radio. The corner reads this."""
    return bool(_busy)


def _wait_quiet():
    """Another radio step waits until the daily post has turned the station off."""
    import time
    while _busy:
        time.sleep(0.05)


def _today():
    try:
        import time
        if time.gmtime()[0] < 2024:
            return None
        return int(time.time()) // 86400
    except Exception:
        return None


def cover_shut():
    """A closed cover may try the daily post on this close."""
    global _tried, _again
    if _busy:
        _again = True
        return
    _tried = None


def day_due(root="/sd"):
    """True once for this unix day, until a close stores it."""
    global _saved, _saved_read
    import update
    if _busy:
        return False
    today = _today()
    if not _saved_read:
        _saved = update.saved_day(root)
        _saved_read = True
    saved = _saved
    if today is None:
        return _tried != "unset"
    if saved == today or _tried == today:
        return False
    return True


def _finish(root):
    """One post. The panel stays on the page the book loop already drew."""
    global _saved, _saved_read
    import update
    try:
        when = update.post_card(root, None)
    except Exception:
        when = None
    if isinstance(when, bool) or not isinstance(when, int) or when < 1704067200:
        return False
    try:
        update.store_day(root, when // 86400)
    except Exception:
        return False
    _saved = when // 86400
    _saved_read = True
    return True


def _end(ok):
    global _busy, _tried, _again
    if not ok and _again:
        _tried = None
    _again = False
    _busy = False


def _worker(root):
    ok = False
    try:
        ok = _finish(root)
    finally:
        _end(ok)


def _spawn(root):
    try:
        import _thread
    except ImportError:
        return False
    try:
        size = getattr(_thread, "stack_size", None)
        if size is not None:
            try:
                size(64 * 1024)
            except Exception:
                pass
        _thread.start_new_thread(_worker, (root,))
    except Exception:
        return False
    return True


class _Halt(BaseException):
    """Leave the daily post. Exception handlers on that path must not swallow it."""


_woke = False
_stuck = False
_opened = False
_closing = False
_worker = None
_reed = None
_real_sleep = None
_real_wlan = None
_real_country = None
_real_settime = None
_real_finish = None
_real_off = None


def cover_woke():
    """True when the cover opened during the close post that just finished."""
    return bool(_woke)


def _on_worker():
    if _worker is None:
        return False
    try:
        import _thread
        return _thread.get_ident() == _worker
    except Exception:
        return False


def _reed_open():
    reed = _reed
    if reed is None:
        return False
    try:
        return reed.value() != 0
    except Exception:
        return False


def _call(fn, seconds, args=(), kwargs=None):
    """Run one blocking call until it returns, the cover opens, or seconds pass.

    A call that does not return is left behind. Nothing starts a second one.
    """
    global _stuck, _opened
    if kwargs is None:
        kwargs = {}
    if _on_worker():
        return fn(*args, **kwargs)
    if _reed_open() and not _closing:
        _opened = True
        raise _Halt()
    if _stuck:
        if _closing:
            return None
        raise _Halt()
    box = [None, None, False]

    def run():
        global _worker
        try:
            import _thread
            _worker = _thread.get_ident()
        except Exception:
            _worker = 1
        try:
            box[0] = fn(*args, **kwargs)
        except BaseException as exc:
            box[1] = exc
        if _stuck:
            off = _real_off
            if off is not None:
                try:
                    off()
                except Exception:
                    pass
        _worker = None
        box[2] = True

    try:
        import _thread
        size = getattr(_thread, "stack_size", None)
        if size is not None:
            try:
                size(64 * 1024)
            except Exception:
                pass
        _thread.start_new_thread(run, ())
    except Exception:
        _stuck = True
        if _closing:
            return None
        raise _Halt()
    import time
    limit = time.ticks_add(time.ticks_ms(), int(seconds * 1000))
    while not box[2]:
        if _reed_open():
            _opened = True
            if not _closing:
                if box[2]:
                    break
                _stuck = True
                raise _Halt()
        if time.ticks_diff(limit, time.ticks_ms()) <= 0:
            if box[2]:
                break
            _stuck = True
            if _closing:
                return None
            raise _Halt()
        time.sleep_ms(50)
    if box[1] is not None:
        raise box[1]
    return box[0]


def _sleep(seconds):
    """The same pause, in short slices, so an opening cover is seen."""
    global _opened
    import time
    left = int(float(seconds) * 1000)
    if left < 0:
        left = 0
    while left > 0:
        if _reed_open():
            _opened = True
            raise _Halt()
        step = 50 if left > 50 else left
        time.sleep_ms(step)
        left -= step


class _Link:
    """Station calls on the close post. Each one gives up."""

    def __init__(self, sta):
        self._sta = sta

    def _quiet(self):
        return _stuck and not _on_worker()

    def active(self, *args):
        if self._quiet():
            return False
        return _call(self._sta.active, 5, args)

    def isconnected(self):
        if self._quiet():
            return False
        return _call(self._sta.isconnected, 2)

    def status(self):
        if self._quiet():
            return 0
        return _call(self._sta.status, 2)

    def disconnect(self):
        if self._quiet():
            return None
        return _call(self._sta.disconnect, 5)

    def deinit(self):
        if self._quiet():
            return None
        return _call(self._sta.deinit, 5)

    def config(self, *args, **kwargs):
        if self._quiet():
            return None
        return _call(self._sta.config, 3, args, kwargs)

    def scan(self, *args, **kwargs):
        if self._quiet():
            return []
        return _call(self._sta.scan, 8, args, kwargs)

    def connect(self, *args, **kwargs):
        if self._quiet():
            return None
        return _call(self._sta.connect, 8, args, kwargs)


def _wlan(*args, **kwargs):
    return _Link(_real_wlan(*args, **kwargs))


def _country(*args):
    _call(_real_country, 3, args)


def _settime():
    _call(_real_settime, 5)


def _tls(ctx, host, port, request):
    """DNS, connect, send, and receive, each with its own limit."""
    import socket
    import time
    info = _call(socket.getaddrinfo, 5, (host, port))
    family, kind, proto, _canon, addr = info[0]
    sock = socket.socket(family, kind, proto)
    sock.settimeout(20)
    secured = None
    chunks = []
    try:
        _call(sock.connect, 20, (addr,))
        secured = _call(ctx.wrap_socket, 20, (sock,), {"server_hostname": host})
        _call(secured.write, 20, (request,))
        end = time.ticks_add(time.ticks_ms(), 20000)
        while time.ticks_diff(end, time.ticks_ms()) > 0:
            part = _call(secured.read, 20, (1024,))
            if not part:
                break
            chunks.append(part)
    finally:
        if not _stuck:
            try:
                if secured is not None:
                    secured.close()
                else:
                    sock.close()
            except Exception:
                pass
    data = b"".join(chunks)
    head, _, payload = data.partition(b"\r\n\r\n")
    line = head.split(b"\r\n", 1)[0]
    return int(line.split(b" ")[1]), payload


def _off():
    """Turn the station off. A cover opening does not abandon this step."""
    global _closing
    _closing = True
    try:
        if _real_off is not None:
            _real_off()
    finally:
        _closing = False


def _install(reed):
    global _reed, _stuck, _opened, _closing
    global _real_sleep, _real_wlan, _real_country, _real_settime, _real_finish, _real_off
    _reed = reed
    _stuck = False
    _opened = False
    _closing = False
    _real_sleep = None
    _real_wlan = None
    _real_country = None
    _real_settime = None
    _real_finish = None
    _real_off = None
    import time
    _real_sleep = time.sleep
    time.sleep = _sleep
    try:
        import network
        _real_wlan = network.WLAN
        network.WLAN = _wlan
        country = getattr(network, "country", None)
        if country is not None:
            _real_country = country
            network.country = _country
    except Exception:
        pass
    try:
        import ntptime
        _real_settime = ntptime.settime
        ntptime.settime = _settime
    except Exception:
        pass
    try:
        import tlsclient
        _real_finish = tlsclient._finish
        tlsclient._finish = _tls
    except Exception:
        pass
    try:
        import setup_ap
        _real_off = setup_ap.radio_off
        setup_ap.radio_off = _off
    except Exception:
        pass


def _remove():
    global _reed
    try:
        import time
        if _real_sleep is not None:
            time.sleep = _real_sleep
    except Exception:
        pass
    try:
        import network
        if _real_wlan is not None:
            network.WLAN = _real_wlan
        if _real_country is not None:
            network.country = _real_country
    except Exception:
        pass
    try:
        import ntptime
        if _real_settime is not None:
            ntptime.settime = _real_settime
    except Exception:
        pass
    try:
        import tlsclient
        if _real_finish is not None:
            tlsclient._finish = _real_finish
    except Exception:
        pass
    try:
        import setup_ap
        if _real_off is not None:
            setup_ap.radio_off = _real_off
    except Exception:
        pass
    _reed = None


def _guard(root, reed):
    """One close post. Every wait ends, then the station is turned off."""
    global _woke
    _woke = False
    if _worker is not None:
        # The last post left a call that has not returned. Do not start another.
        try:
            _woke = reed.value() != 0
        except Exception:
            pass
        return False
    try:
        _install(reed)
        try:
            ok = _finish(root)
        except _Halt:
            ok = False
        return ok
    finally:
        if _opened or _reed_open():
            _woke = True
        _remove()


def post_day(root="/sd", panel=None, wait=False, reed=None):
    """Post the place and the card.

    wait=True runs the post on this caller and returns whether the day was
    stored. A reed runs it before sleep: each wait gives up, the station
    goes off, and an opening cover is remembered by cover_woke.
    """
    global _tried, _busy, _woke
    del panel
    _woke = False
    if _busy:
        return False
    today = _today()
    _tried = today if today is not None else "unset"
    _busy = True
    if wait:
        ok = False
        try:
            if reed is None:
                ok = _finish(root)
            else:
                ok = _guard(root, reed)
            return ok
        finally:
            _end(ok)
    if _spawn(root):
        return True
    _end(False)
    return False


COVER_TAIL = 6356


def _holds(root):
    """({name: (bytes, cover id)}, "") from the gateway, or (None, reason). A reason means Wi-Fi is down.

    None with no reason means the list was not usable, and nothing on the card is touched.
    """
    import json
    import setup_ap
    import tlsclient
    import update
    reason = update._wait_joined(root, setup_ap)
    if reason:
        return None, reason
    gateway = update._gateway(root)
    code = update._secret(root)
    if not gateway.startswith("https://") or code is None or not update._set_clock():
        return None, ""
    try:
        status, body = tlsclient.tls_get(gateway, "/library", {"X-Code": code.decode("utf-8")})
        rows = json.loads(body.decode("utf-8")) if status == 200 and body else None
    except (OSError, ValueError, UnicodeError):
        return None, ""
    if not isinstance(rows, list) or not rows:
        return None, ""
    held = {}
    for row in rows:
        if not isinstance(row, dict):
            return None, ""
        name = row.get("name")
        size = row.get("size")
        cover = row.get("cover")
        if not isinstance(name, str) or not update._wanted(name) or not isinstance(cover, str):
            return None, ""
        if isinstance(size, bool) or not isinstance(size, int):
            return None, ""
        held[name] = (size, cover)
    return held, ""


def _cover_id(path, size):
    """16 hex digits of the last 6356 bytes of a book, the same id the gateway gives its cover."""
    import binascii
    import hashlib
    if size < COVER_TAIL:
        return ""
    handle = open(path, "rb")
    try:
        handle.seek(size - COVER_TAIL)
        data = handle.read(COVER_TAIL)
    finally:
        handle.close()
    return binascii.hexlify(hashlib.sha256(data).digest()).decode()[:16]


def _settle(root):
    """Clean up after older syncs. A stray .part goes. A book left aside as .old comes back, or goes when its .epbk exists."""
    import os
    import update
    folder = update._path(root, "books")
    try:
        names = os.listdir(folder)
    except OSError:
        return
    for name in names:
        path = update._path(folder, name)
        try:
            if name.endswith(".epbk.part") or name.endswith(".epbk.part.tmp"):
                os.remove(path)
            elif name.endswith(".epbk.old"):
                keep = update._path(folder, name[:-4])
                try:
                    os.stat(keep)
                except OSError:
                    os.rename(path, keep)
                    continue
                os.remove(path)
        except OSError:
            pass


def _tidy(root, held):
    """Remove books the gateway no longer holds. Returns (removed, {changed name: gateway size}).

    Reading places live in the profiles and are not touched.
    """
    import os
    import update
    folder = update._path(root, "books")
    gone = 0
    changed = {}
    try:
        names = os.listdir(folder)
    except OSError:
        return 0, {}
    for name in names:
        if not name.endswith(".epbk"):
            continue
        head, mid, tail = name[:-5].rpartition(".s")
        if not (head and mid and tail.isdigit()):
            continue
        path = update._path(folder, name)
        want = held.get(name)
        try:
            if want is None:
                os.remove(path)
                gone += 1
                continue
            size = os.stat(path)[6]
            if size != want[0] or (want[1] != "" and _cover_id(path, size) != want[1]):
                changed[name] = want[0]
        except OSError:
            pass
    return gone, changed


class Cancelled(BaseException):
    pass


def fetch_books(root="/sd", panel=None, pressed=None):
    """Download missing books. The panel names each file and fills a bar.

    Books the gateway dropped are removed, and books it changed are fetched again.
    Home cancels; a cancelled book keeps its old copy.
    A changed book downloads aside as .part and replaces the old copy only when whole.
    """
    import setup_ap
    import update
    _wait_quiet()
    held = [panel]
    failed = [None]
    live = [False]

    def show(lines):
        import gc
        if live[0] and pressed is not None and pressed["name"] == "home":
            pressed["name"] = None
            raise Cancelled
        if not lines:
            return
        gc.collect()
        try:
            if lines[-1] == "Starting":
                gc.collect()
                setup_ap.show_lines(lines, held, reuse=None)
            elif live[0]:
                setup_ap.show_bar(lines, held)
            else:
                setup_ap.show_lines(lines, held, reuse=None)
        except Exception as exc:
            failed[0] = type(exc).__name__

    show(["Syncing"])
    known = None
    gone = 0
    redo = {}
    try:
        try:
            _settle(root)
        except Exception:
            pass
        try:
            known, reason = _holds(root)
            if reason:
                setup_ap.radio_off()
                return [reason]
            if known is not None:
                gone, redo = _tidy(root, known)
        except Exception:
            known = None
        if pressed is not None:
            pressed["name"] = None
        live[0] = True
        try:
            lines = update.pull_books(root, show, redo)
        except Cancelled:
            lines = ["Cancelled"]
        except Exception as exc:
            import gc
            gc.collect()
            lines = ["Sync failed", type(exc).__name__]
        live[0] = False
        if gone:
            note = "Removed %d" % gone
            lines = [note] if lines == ["Up to date"] else list(lines) + [note]
        if failed[0]:
            lines = list(lines) + ["Screen: " + failed[0]]
        return lines
    finally:
        import gc
        gc.collect()


def station_saved(root="/sd"):
    """True when a network is stored. The radio can still be off."""
    import setup_ap
    slash = "" if str(root).endswith("/") else "/"
    wifi = setup_ap._read_json(root + slash + "wifi.json")
    config = setup_ap._read_json(root + slash + "config.json")
    return setup_ap.wifi_credentials(wifi, config) is not None


def send_log(root="/sd", panel=None):
    """Send the card log. The radio is on only for this step, then off again."""
    import os
    import setup_ap
    import tlsclient
    import update
    del panel
    _wait_quiet()
    try:
        reason = update._wait_joined(root, setup_ap)
        if reason or not update._set_clock():
            return ["Failed"]
        gateway = update._gateway(root)
        code = update._secret(root)
        if not gateway.startswith("https://") or code is None:
            return ["Failed"]
        headers = {"X-Code": code.decode("utf-8")}
        slash = "" if str(root).endswith("/") else "/"
        sent = False
        for name in ("log.old", "log.txt"):
            path = root + slash + name
            try:
                if os.stat(path)[6] < 1:
                    continue
            except OSError:
                continue
            sent = True
            try:
                status = tlsclient.tls_post_file(gateway, "/log", path, headers)
            except Exception:
                return ["Failed"]
            if status != 200:
                return ["Failed"]
        if not sent:
            return ["Failed"]
        return ["Sent"]
    finally:
        setup_ap.radio_off()


def offer(panel=None):
    """Open the confirm screen. The setup radio starts only after house."""
    import setup_ap
    _wait_quiet()
    setup_ap.offer(panel)


def _local_version():
    try:
        import version
        return str(version.VERSION)
    except Exception:
        return "0"


def check(root="/sd", panel=None):
    """One check. A newer version is installed as a trial after house."""
    import network
    import setup_ap
    import tlsclient
    import update
    _wait_quiet()
    shared = panel is not None
    if shared:
        setup_ap._held[0] = panel

    def up():
        return network.WLAN(network.STA_IF).isconnected()

    def connect(ssid, password):
        setup_ap.start_saved(ssid, password)
        if setup_ap.wait_saved(20):
            return ""
        return "Wi-Fi is not up yet"

    def clock():
        if not update._set_clock():
            raise OSError("clock")

    def fetch(gateway, device, mac):
        return tlsclient.tls_get(gateway, update.PATH, {
            "X-Device": device,
            "X-Signature": mac,
        })

    def show(lines, kind="partial"):
        try:
            setup_ap._show(lines, kind)
        except Exception:
            pass

    def mark(_lines):
        show(["Checking"], "full")

    def quiet():
        try:
            setup_ap.radio_off()
        except Exception:
            pass

    try:
        show(["Checking"])
        try:
            verdict = update.lines(
                root, up, connect, clock, fetch,
                version=_local_version(), details=True, paint=mark)
        except Exception:
            quiet()
            return ["Check failed"]
        text = verdict[0] if isinstance(verdict, tuple) else verdict
        if not text:
            quiet()
            return ["Check failed"]
        if text[0] == "Up to date":
            line = "Current version %s" % _local_version()
            show([line])
            quiet()
            return [line]
        if text[0] != "Update found":
            show(text)
            quiet()
            return text
        found = text[1] if len(text) > 1 else ""
        question = "New version %s available, update?" % found
        show([
            question,
            "",
            "Press home to update",
            "",
            "Press menu to read",
        ])
        try:
            yes = setup_ap._wait_choice() == "setup"
        except Exception:
            yes = False
        if not yes:
            quiet()
            return [question]
        manifest = verdict[1] if isinstance(verdict, tuple) else None
        gateway = verdict[2] if isinstance(verdict, tuple) else ""

        def fetch_file(rel):
            status, body = tlsclient.tls_get(gateway, "/files/" + rel, {})
            if status != 200 or not body:
                raise OSError("file")
            return body

        show(["Updating"], "full")
        try:
            result = update.install(root, "/", manifest, fetch_file)
        except Exception:
            quiet()
            return ["Check failed"]
        if result and result[0] == "Installed":
            show(result)
            quiet()
            try:
                update.reset()
            except Exception:
                pass
            return result
        show(result or ["Check failed"])
        quiet()
        return result or ["Check failed"]
    finally:
        if shared:
            setup_ap._held[0] = None
        else:
            setup_ap._panel_off()
