# Labels for the top list. The book loop stays free of the radio.

TOP = ("Continue reading", "Books", "Settings")
REFRESH_MIN = 1
REFRESH_MAX = 99


def settings_rows(saved):
    state = "saved" if saved else "not set"
    return ("Refresh", "Wi-Fi, " + state, "Storage", "Sync books", "Check for updates")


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
    """A closed cover may try the daily post again the next time it opens."""
    global _tried, _again
    if _busy:
        _again = True
        return
    _tried = None


def day_due(root="/sd"):
    """True once for this unix day, while the cover is open."""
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


def post_day(root="/sd", panel=None, wait=False):
    """Post the place and the card while the page stays up.

    The corner shows Sync until the radio is off. wait=True runs the post
    on this caller and returns whether the day was stored.
    """
    global _tried, _busy
    del panel
    if _busy:
        return False
    today = _today()
    _tried = today if today is not None else "unset"
    _busy = True
    if wait:
        ok = False
        try:
            ok = _finish(root)
            return ok
        finally:
            _end(ok)
    if _spawn(root):
        return True
    _end(False)
    return False


def fetch_books(root="/sd", panel=None):
    """Download missing books. The panel names each file and fills a bar."""
    import setup_ap
    import update
    _wait_quiet()
    held = [panel]

    def show(lines):
        try:
            setup_ap.show_lines(lines, held)
        except Exception:
            pass

    show(["Syncing"])
    try:
        return update.pull_books(root, show)
    except Exception:
        return ["Sync failed"]


def station_saved(root="/sd"):
    """True when a network is stored. The radio can still be off."""
    import setup_ap
    slash = "" if str(root).endswith("/") else "/"
    wifi = setup_ap._read_json(root + slash + "wifi.json")
    config = setup_ap._read_json(root + slash + "config.json")
    return setup_ap.wifi_credentials(wifi, config) is not None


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
