# One line at a time on the card. A failure here must not stop reading.

CAP = 1024 * 1024
_FILE = "/sd/log.txt"
_OLD = "/sd/log.old"


def event(name, detail=""):
    """Append one line. Any card error is ignored."""
    try:
        _append(name, detail)
    except Exception:
        return


def started():
    """Boot, after the first draw. Version and reset cause."""
    version = "0"
    cause = "?"
    try:
        import version as bundled
        version = str(bundled.VERSION)
    except Exception:
        version = "0"
    try:
        import machine
        cause = _cause(machine)
    except Exception:
        cause = "?"
    event("boot", "version %s cause %s" % (version, cause))


def button(name):
    event("button", str(name))


def turned(book, src, dst, kind):
    event("page", "%s %s %s %s" % (book, src, dst, kind))


def shut():
    event("cover", "close")


def opened():
    event("cover", "open")


def slept():
    event("sleep")


def woke():
    event("wake")


def failed(exc):
    """Uncaught error, one line, before the caller stops the reader.

    Type and message are kept even when the traceback cannot be formatted.
    """
    try:
        name = type(exc).__name__
    except Exception:
        name = "Exception"
    try:
        message = str(exc)
    except Exception:
        message = ""
    head = name if not message else "%s %s" % (name, message)
    trace = ""
    try:
        trace = _flat(exc)
    except Exception:
        trace = ""
    if trace:
        event("exception", "%s %s" % (head, trace))
    else:
        event("exception", head)


def draw_failed(kind, exc, waited):
    """One line after a draw raises. kind is partial or full."""
    try:
        error = "%s %s" % (type(exc).__name__, exc)
    except Exception:
        error = "error"
    event("draw", "%s %s %s" % (kind, error, waited))


def _cause(machine):
    value = machine.reset_cause()
    for name in ("PWRON_RESET", "HARD_RESET", "WDT_RESET", "DEEPSLEEP_RESET", "SOFT_RESET"):
        if getattr(machine, name, None) == value:
            return name
    return str(value)


def _flat(exc):
    """Traceback as one line. Empty when that formatting fails."""
    import io
    import sys
    out = io.StringIO()
    write = getattr(sys, "print_exception", None)
    if write is not None:
        try:
            write(exc, out)
        except Exception:
            pass
        return " ".join(out.getvalue().split())
    import traceback
    try:
        traceback.print_exception(
            type(exc), exc, getattr(exc, "__traceback__", None), file=out)
    except Exception:
        pass
    return " ".join(out.getvalue().split())


def _append(name, detail):
    import time
    ticks = time.ticks_ms()
    wall = "-"
    try:
        parts = time.gmtime()
        if parts[0] >= 2024:
            wall = "%04d-%02d-%02d %02d:%02d:%02d" % parts[:6]
    except Exception:
        wall = "-"
    text = str(detail).replace("\r", " ").replace("\n", " ").strip()
    if len(text) > 240:
        text = text[:240]
    if text:
        line = "%s %s %s %s\n" % (ticks, wall, name, text)
    else:
        line = "%s %s %s\n" % (ticks, wall, name)
    _roll()
    handle = open(_FILE, "a")
    try:
        handle.write(line)
    finally:
        handle.close()


def _roll():
    """At 1 MB, keep the full file as log.old and start again."""
    import os
    try:
        size = os.stat(_FILE)[6]
    except OSError:
        return
    if size < CAP:
        return
    try:
        os.remove(_OLD)
    except OSError:
        pass
    try:
        os.rename(_FILE, _OLD)
    except OSError:
        return


_card_busy = False


def card_once(card, method, block_num, buf):
    # One try. On OSError, re-init and mount again, then one more try.
    import sdcard
    lock = sdcard._bus_lock()
    failed = None
    try:
        return method(block_num, buf)
    except OSError as exc:
        if _card_busy:
            raise
        failed = exc
    finally:
        if lock is not None:
            lock.release()
    if not _card_recover(card):
        raise failed
    lock = sdcard._bus_lock()
    try:
        return method(block_num, buf)
    finally:
        if lock is not None:
            lock.release()


def _card_recover(card):
    # Peripheral clock back to 48 MHz, then the card, then the mount.
    # One log line only when the card accepts it.
    global _card_busy
    if _card_busy or card is None:
        return False
    _card_busy = True
    ok = False
    rate = getattr(card, "baud", 1320000)
    try:
        try:
            import machine
            machine.freq(machine.freq(), 48000000)
        except Exception:
            pass
        try:
            card.init_card(rate)
        except Exception:
            card.baud = rate
            return False
        import os
        try:
            os.umount("/sd")
        except OSError:
            pass
        try:
            os.mount(card, "/sd")
            ok = True
        except OSError:
            try:
                os.listdir("/sd")
                ok = True
            except OSError:
                ok = False
        if ok:
            try:
                event("sd", "retry")
            except Exception:
                pass
        return ok
    except Exception:
        return False
    finally:
        _card_busy = False


HOLD_MS = 600
ROW_MS = 400
NUM_MS = 250
_held = None
_held_at = 0
_hold_on = 0
_step_at = 0
_origin_title = 0
_origin_page = 0
hold_armed = 0
_view = None
_reed = None


def _shut():
    reed = _reed
    if reed is None:
        return 0
    try:
        return reed.value() == 0
    except Exception:
        return 0


def hold_press(key, now, title_i, page):
    global _held, _held_at, _hold_on, _step_at, _origin_title, _origin_page
    if _shut():
        _held = None
        return
    if key == "next" or key == "prev":
        _held = key
        _held_at = now
        _hold_on = 0
        _step_at = now
        _origin_title = title_i
        _origin_page = page
    else:
        _held = None


def hold_poll(pins, view, now, held_ms, step_ms):
    global _held, _hold_on, hold_armed
    if _shut():
        _held = None
        hold_armed = 0
        return None
    if _held is None or pins is None:
        return None
    down = 0
    for item, pin in pins:
        if item == _held and pin.value() == 0:
            down = 1
    if not down:
        _held = None
        return None
    kind = 0
    if view == "titles" or view == "page":
        kind = 1
    elif view == "shelf" or view == "settings" or view == "storage" or view == "profiles":
        kind = 2
    elif view == "refresh" or view == "sleep":
        kind = 3
    if not kind:
        return None
    fire = 0
    if (not _hold_on) and held_ms >= HOLD_MS:
        _hold_on = 1
        if kind == 1 or (kind == 2 and step_ms >= ROW_MS) or (kind == 3 and step_ms >= NUM_MS):
            fire = 1
    elif _hold_on and kind == 2 and step_ms >= ROW_MS:
        fire = 1
    elif _hold_on and kind == 3 and step_ms >= NUM_MS:
        fire = 1
    if fire:
        hold_armed = 1
        return _held
    return None


def _hold_step(i, n, key):
    if n <= 0:
        return 0
    if key == "next":
        return 0 if i >= n - 1 else i + 1
    if key == "prev":
        return n - 1 if i <= 0 else i - 1
    return i


def finish_hold(view, key, profile_i, title_i, size_i, book, page, count, titles, files, profiles, nav, now):
    global hold_armed, _step_at
    import home
    hold_armed = 0
    changed = 0
    if view == "titles" and titles:
        group = _origin_title // 4
        nxt = (group + 1) * 4 if key == "next" else (group - 1) * 4
        if key == "prev" and group <= 0:
            nxt = title_i
        elif nxt < 0 or nxt >= len(titles):
            nxt = title_i
        if nxt != title_i:
            title_i = nxt
            changed = 1
    elif view == "page" and count > 0:
        nxt = _origin_page + (10 if key == "next" else -10)
        if nxt < 0:
            nxt = 0
        if nxt >= count:
            nxt = count - 1
        if nxt != page:
            page = nxt
            nav["jump"] = 1
            changed = 1
    elif view == "shelf":
        cur = nav.get("shelf", 0)
        nxt = _hold_step(cur, len(home.TOP), key)
        if nxt != cur:
            nav["shelf"] = nxt
            changed = 1
    elif view == "settings":
        cur = nav.get("set", 0)
        nxt = _hold_step(cur, len(home.settings_rows(home.station_saved(nav.get("root", "/sd")))), key)
        if nxt != cur:
            nav["set"] = nxt
            changed = 1
    elif view == "storage":
        n = 1
        for title in titles:
            n += len(files.get(title, ()))
        cur = nav.get("store", 0)
        nxt = _hold_step(cur, n, key)
        if nxt != cur:
            nav["store"] = nxt
            changed = 1
    elif view == "profiles":
        nxt = _hold_step(profile_i, len(profiles), key)
        if nxt != profile_i:
            profile_i = nxt
            changed = 1
    elif view == "refresh":
        cur = nav.get("draft", 10)
        nxt = cur + (1 if key == "next" else -1)
        if nxt < home.REFRESH_MIN:
            nxt = home.REFRESH_MIN
        if nxt > home.REFRESH_MAX:
            nxt = home.REFRESH_MAX
        if nxt != cur:
            nav["draft"] = nxt
            changed = 1
    elif view == "sleep":
        cur = nav.get("idle_draft", 5)
        nxt = cur + (1 if key == "next" else -1)
        if nxt < home.IDLE_MIN_MIN:
            nxt = home.IDLE_MIN_MIN
        if nxt > home.IDLE_MIN_MAX:
            nxt = home.IDLE_MIN_MAX
        if nxt != cur:
            nav["idle_draft"] = nxt
            changed = 1
    if changed:
        _step_at = now
    return profile_i, title_i, size_i, view, book, page, count, changed
