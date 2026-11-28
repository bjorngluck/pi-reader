# Boot, /next swap and rollback, one wake, then sleep.
# App state lives in /state.json. Wakes reload it. Nothing is kept in Python
# between steps except the hardware object (pins, wake latch, panel mode).

import json
import os

import board
import book
import gauge
import input
import library
import panel
import state
import sync
import update

APP_FILES = (
    "main.py",
    "board.py",
    "state.py",
    "book.py",
    "panel.py",
    "input.py",
    "library.py",
    "gauge.py",
    "sync.py",
)

MENU = ("Continue", "Library", "Setup")


def _join(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def _exists(path):
    try:
        os.stat(path)
        return True
    except OSError:
        return False


def _isdir(path):
    try:
        return (os.stat(path)[0] & 0x4000) != 0
    except OSError:
        return False


def clamp_sleep_poll_s(value):
    """Seconds between cover checks. Default 5. Range 1 to 60."""
    try:
        seconds = int(value)
    except (TypeError, ValueError):
        return 5
    if seconds < 1:
        return 1
    if seconds > 60:
        return 60
    return seconds


def load_config(root):
    cfg = {
        "full_every": 10,
        "low_voltage": 3.3,
        "profile": "default",
        "sleep_ms": 3600000,
        "sleep_poll_s": 5,
    }
    try:
        with open(_join(root, "config.json"), "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeError):
        return cfg
    if isinstance(data, dict):
        for key in cfg:
            if key in data:
                cfg[key] = data[key]
    cfg["full_every"] = int(cfg["full_every"])
    cfg["low_voltage"] = float(cfg["low_voltage"])
    cfg["sleep_ms"] = int(cfg["sleep_ms"])
    cfg["sleep_poll_s"] = clamp_sleep_poll_s(cfg["sleep_poll_s"])
    cfg["profile"] = str(cfg["profile"])
    return cfg


def _copy_named(src, dst):
    for name in APP_FILES:
        src_path = _join(src, name)
        try:
            with open(src_path, "rb") as handle:
                data = handle.read()
        except OSError:
            continue
        try:
            os.mkdir(dst)
        except OSError:
            pass
        state.atomic_write(_join(dst, name), data)


def _consume_next(root):
    src = _join(root, "next")
    dst = _join(root, "next.done")
    if _isdir(dst):
        for name in os.listdir(dst):
            try:
                os.remove(_join(dst, name))
            except OSError:
                pass
        try:
            os.rmdir(dst)
        except OSError:
            pass
    os.rename(src, dst)


def boot_update(root, app_directory):
    """Swap /next into the app directory, or roll back if the boot flag stuck.

    trial == ""        idle
    trial == "copying" swap did not finish; restore /prev
    trial == "staged"  new files are in place; this boot is the trial
    trial == "attempt" previous trial never cleared the flag; roll back

    A finished step clears "attempt". The flag is state["trial"].
    """
    st = state.load(root)
    trial = st.get("trial") or ""
    if trial == "attempt":
        _copy_named(_join(root, "prev"), app_directory)
        st["trial"] = ""
        state.save(root, st)
        return "rollback"
    if trial == "copying":
        _copy_named(_join(root, "prev"), app_directory)
        st["trial"] = ""
        state.save(root, st)
        return "rollback"
    if trial == "staged":
        st["trial"] = "attempt"
        state.save(root, st)
        return "attempt"
    # A gateway update waits for menu or back. Do not swap it on boot.
    if update.ready(root):
        return "ok"
    if not _exists(_join(_join(root, "next"), "main.py")):
        return "ok"
    try:
        os.mkdir(_join(root, "prev"))
    except OSError:
        pass
    _copy_named(app_directory, _join(root, "prev"))
    st["trial"] = "copying"
    state.save(root, st)
    _copy_named(_join(root, "next"), app_directory)
    _consume_next(root)
    st["trial"] = "staged"
    state.save(root, st)
    return "reset"


def dispatch(st, reason, library_count):
    """Update mode and index. Return a page delta for the reading view."""
    if reason == "hold_back_menu":
        st["held_sync"] = True
        return 0
    if reason == "reed_closed":
        st["mode"] = "sleeping"
        return 0
    mode = st["mode"]
    if mode == "sleeping":
        if reason == "reed_closed":
            return 0
        # Cover open, or a press. Draw the current page on this step.
        if reason in ("idle", "timeout"):
            st["mode"] = "reading"
            return 0
        st["mode"] = "reading"
        if reason == "reed":
            return 0
        mode = "reading"
    if mode == "reading":
        if reason == "next":
            return 1
        if reason == "prev":
            return -1
        if reason == "menu":
            st["mode"] = "library"
            st["index"] = 0
        elif reason == "back":
            st["mode"] = "sleeping"
        return 0
    if mode == "menu":
        if reason == "next":
            st["index"] = min(int(st["index"]) + 1, len(MENU) - 1)
        elif reason == "prev":
            st["index"] = max(int(st["index"]) - 1, 0)
        elif reason == "back":
            st["mode"] = "reading"
        elif reason == "menu":
            index = int(st["index"])
            if index <= 0:
                st["mode"] = "reading"
            elif index == 1:
                st["mode"] = "library"
                st["index"] = 0
            else:
                st["open_setup"] = True
        return 0
    if mode == "library":
        last = library_count - 1
        if last < 0:
            last = 0
        if reason == "next":
            st["index"] = min(int(st["index"]) + 1, last)
        elif reason == "prev":
            st["index"] = max(int(st["index"]) - 1, 0)
        elif reason == "back":
            st["mode"] = "reading"
        elif reason == "menu" and library_count:
            st["pick"] = int(st["index"])
            st["mode"] = "reading"
        return 0
    return 0


def trial_limit(sd_root):
    path = _join(sd_root, "config.json")
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeError):
        return 3
    if isinstance(data, dict) and "trial_limit" in data:
        return int(data["trial_limit"])
    return 3


def _in_trial(st):
    return st.get("trial") == "trial" or int(st.get("pending_confirm") or 0) == 1


def good_sleep(sd_root):
    """First sleep that the new app actually reaches. Drops the backup."""
    st = state.load(sd_root)
    if not _in_trial(st):
        return False
    st["trial"] = ""
    st["trial_boots"] = 0
    st["pending_confirm"] = 0
    state.save(sd_root, st)
    update.clear_prev(sd_root)
    return True


def prepare(sd_root, app_dir, hw):
    """Trial and setup check. A missing reader.json stays offline."""
    menu = hw.pin_value("menu") == 0
    back = hw.pin_value("back") == 0
    if menu and back:
        return "setup"
    st = state.load(sd_root)
    if not _in_trial(st):
        return "ok"
    limit = trial_limit(sd_root)
    if int(st.get("trial_boots") or 0) >= limit:
        update.restore(sd_root, app_dir)
        st["trial"] = ""
        st["pending_confirm"] = 0
        st["trial_boots"] = 0
        state.save(sd_root, st)
        update.report(sd_root, hw, "rolled_back")
        return "rollback"
    st["trial_boots"] = int(st.get("trial_boots") or 0) + 1
    state.save(sd_root, st)
    return "trial"


def _persist(root, st):
    if st.get("trial") == "attempt":
        st["trial"] = ""
    state.save(root, st)
    good_sleep(root)


def wake_after_poll(hw):
    """True when the cover is open or any button is held."""
    if hw.pin_value("reed") == 1:
        return True
    for name in ("prev", "next", "menu", "back"):
        if hw.pin_value(name) == 0:
            return True
    return False


def sleep_until_open(hw, poll_ms, limit=None):
    """Timed lightsleep, then look at GP7 and the buttons.

    Cover still closed and no button: sleep again. No deep sleep.
    limit is for tests. The device passes none and waits.
    """
    polls = 0
    while True:
        hw.arm_and_sleep(poll_ms)
        polls += 1
        if wake_after_poll(hw):
            return "wake", polls
        if limit is not None and polls >= limit:
            return "asleep", polls


def _cpu_sleep(hw, cfg):
    poll_ms = int(cfg["sleep_poll_s"]) * 1000
    if hw.pin_value("reed") == 0:
        sleep_until_open(hw, poll_ms)
        return
    hw.arm_and_sleep(int(cfg["sleep_ms"]))


def _panel_off(hw, cfg):
    panel.Panel(hw, int(cfg["full_every"])).sleep()


def _sync_text(result, root, forced):
    """Screen after a setup sync: READY, or the cert, NTP, or gateway error."""
    reason = result.get("reason")
    if reason == "tls":
        return "cert verify failed"
    if not forced:
        return ""
    if reason == "ntp":
        return "ntp failed"
    if not result.get("ok"):
        return "gateway"
    if update.ready(root):
        return "READY"
    return ""


def _show(hw, cfg, st, image):
    view = panel.Panel(hw, int(cfg["full_every"]))
    st["partials"] = view.show(image, int(st["partials"]))
    hw.last_image = view.last_image
    hw.last_kind = view.last_kind
    return view


def _ensure_book(root, st):
    if st.get("book"):
        return
    files = library.list_books(root)
    if not files:
        return
    profile = library.load_profile(root, st["profile"])
    recent = library.last_read_list(profile)
    chosen = None
    if recent:
        chosen = library.pick_file(files, recent[0][0], recent[0][1].get("size_px"))
    if chosen is None:
        chosen = files[0]
    st["book"] = chosen["name"]


def step(hw):
    """One wake: reload state, handle one reason, save, sleep."""
    root = hw.sd_root
    cfg = load_config(root)
    action = boot_update(root, hw.app_dir)
    if not hw.fake:
        print("boot", action)
    if action == "reset":
        hw.reset()
        return
    st = state.load(root)
    if not st.get("profile"):
        st["profile"] = cfg["profile"]
    reason = input.read_reason(hw)
    if update.ready(root):
        record = update.read_ready(root)
        if reason == "menu":
            update.install(root, hw.app_dir, hw)
            hw.reset()
            return
        if reason == "back":
            update.skip(root)
        else:
            _show(hw, cfg, st, panel.message_image("update %s" % record.get("version", "")))
            _persist(root, st)
            _cpu_sleep(hw, cfg)
            return
    if gauge.low(hw, cfg["low_voltage"]):
        reading = gauge.read(hw)
        st["mode"] = "sleeping"
        st["partials"] = int(cfg["full_every"])
        _show(hw, cfg, st, panel.low_battery_image(reading))
        st["partials"] = int(cfg["full_every"])
        _persist(root, st)
        _panel_off(hw, cfg)
        _cpu_sleep(hw, cfg)
        return
    # Nothing new to show. A timeout must not turn a page or refresh the glass.
    if reason == "idle" and getattr(hw, "panel_awake", False) and st["mode"] != "sleeping":
        _persist(root, st)
        _cpu_sleep(hw, cfg)
        return
    files = library.list_books(root)
    was_sleeping = st["mode"] == "sleeping"
    delta = dispatch(st, reason, len(files))
    if was_sleeping and st["mode"] == "reading" and reason in ("idle", "timeout"):
        st["partials"] = int(cfg["full_every"])
    # Setup is only the menu choice. A missing reader.json keeps the book.
    if st.pop("open_setup", False):
        import setup_ap
        session = setup_ap.serve(hw, hw.app_dir)
        if session.closed != "saved":
            _persist(root, st)
            _cpu_sleep(hw, cfg)
            return
        st["pending_sync"] = 1
    forced = int(st.get("pending_sync") or 0) == 1
    if st.pop("held_sync", False) or forced:
        st["pending_sync"] = 0
        result = sync.sync_now(root, st.get("profile") or cfg["profile"], hw)
        text = _sync_text(result, root, forced)
        if text:
            _show(hw, cfg, st, panel.message_image(text))
            _persist(root, st)
            _cpu_sleep(hw, cfg)
            return
    picked = st.pop("pick", None)
    if picked is not None and 0 <= picked < len(files):
        if files[picked]["name"] != st.get("book"):
            st["page"] = 0
        st["book"] = files[picked]["name"]
    _ensure_book(root, st)
    if st["mode"] == "reading" and st.get("book"):
        path = _join(_join(root, "books"), st["book"])
        try:
            opened = book.Book(path)
        except (OSError, ValueError):
            _show(hw, cfg, st, panel.message_image("book unreadable"))
        else:
            profile = library.load_profile(root, st["profile"])
            page = int(st.get("page") or 0)
            if page < 0 or page >= opened.page_count:
                page = 0
            if delta > 0:
                page = min(page + 1, opened.page_count - 1)
            elif delta < 0:
                page = max(page - 1, 0)
            st["page"] = page
            _title, size = library.parse_filename(st["book"])
            if size is None:
                size = 0
            library.remember(
                profile, opened.book_id_hex(), opened.char_for_page(page),
                size, hw.epoch(),
            )
            library.save_profile(root, st["profile"], profile)
            raw = bytearray(opened.decode(page))
            panel.paint_status(raw, page, opened.page_count, gauge.read(hw))
            _show(hw, cfg, st, raw)
    elif st["mode"] == "menu":
        _show(hw, cfg, st, panel.menu_image(MENU, int(st["index"])))
    elif st["mode"] == "library":
        labels = []
        for item in files:
            if item["size_px"] is None:
                labels.append(item["title"])
            else:
                labels.append("%s %d" % (item["title"], item["size_px"]))
        if not labels:
            labels = ["(no books)"]
        st["index"] = min(int(st["index"]), len(labels) - 1)
        _show(hw, cfg, st, panel.menu_image(labels, int(st["index"]), "Library"))
    elif st["mode"] == "reading":
        _show(hw, cfg, st, panel.message_image("ready, no books"))
    else:
        st["mode"] = "sleeping"
        st["partials"] = int(cfg["full_every"])
    _persist(root, st)
    if st["mode"] == "sleeping":
        _panel_off(hw, cfg)
    _cpu_sleep(hw, cfg)


def _glass(hw, text):
    view = panel.Panel(hw, 10)
    view.show(panel.message_image(text), 10)
    hw.last_image = view.last_image
    hw.last_kind = view.last_kind


def _crash(hw, exc):
    """Draw the error, print the traceback, then sleep through arm_and_sleep."""
    import sys
    if hasattr(sys, "print_exception"):
        sys.print_exception(exc)
    else:
        sys.stderr.write("%s: %s\n" % (type(exc).__name__, exc))
        tb = getattr(exc, "__traceback__", None)
        while tb is not None:
            frame = tb.tb_frame
            sys.stderr.write("%s %s\n" % (frame.f_code.co_name, tb.tb_lineno))
            tb = tb.tb_next
    if hw is None:
        return
    text = "%s %s" % (type(exc).__name__, exc)
    try:
        _glass(hw, text)
    except Exception:
        pass
    try:
        hw.arm_and_sleep(3600000)
    except Exception:
        pass


def run(hw=None):
    print("reader start")
    try:
        if hw is None:
            hw = board.PicoHardware()
        hw.sleep_ms(3000)
        if hw.mount_sd() is False:
            _glass(hw, "no sd card")
            return
        action = prepare(hw.sd_root, hw.app_dir, hw)
        if action == "setup":
            import setup_ap
            setup_ap.serve(hw, hw.app_dir)
        while True:
            step(hw)
            if hw.once or hw.reset_requested:
                return
    except Exception as exc:
        _crash(hw, exc)


def main():
    run(None)


if __name__ == "__main__":
    main()
