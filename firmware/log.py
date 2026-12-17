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
