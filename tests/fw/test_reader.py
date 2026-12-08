"""Two books: list, open, turn, back, open the other. Nine screens."""
import io
import json
import os
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware"))

import main

PAGE = 48000


class _Stop(BaseException):
    pass


def _run_latched(root, panel, pins):
    """Button loop for two polls. A third poll stops the reader."""
    import time
    previous = getattr(time, "sleep_ms", None)
    time.sleep_ms = lambda _ms: None
    saved = (main.mount_sd, main.make_pins, main.poll, main.make_cover)
    main.pressed["name"] = None

    def make_pins():
        for name, pin in pins:
            pin.irq(main.on_edge(name))
        return list(pins)

    def limited(pins_arg, last):
        limited.n += 1
        if limited.n > 2:
            raise _Stop
        return saved[2](pins_arg, last)

    limited.n = 0
    main.mount_sd = lambda: True
    main.make_pins = make_pins
    main.make_cover = lambda: (FakePin(), FakePin())
    main.poll = limited
    screens = []
    try:
        main.run(root=root, screens=screens, panel=panel)
    except _Stop:
        pass
    finally:
        main.mount_sd, main.make_pins, main.poll, main.make_cover = saved
        main.pressed["name"] = None
        if previous is None:
            del time.sleep_ms
        else:
            time.sleep_ms = previous
    return screens


def _entry(tmp, title, profile="default"):
    with open(os.path.join(tmp, "profiles", profile + ".json"), encoding="utf-8") as handle:
        data = json.load(handle)
    return data[main.hex_id(_ident(title))]


def _ident(title):
    raw = title.encode("utf-8")
    buf = bytearray(16)
    for i, value in enumerate(raw[:16]):
        buf[i] = value
    return bytes(buf)


def _book(path, markers, starts=None, ident=None):
    count = len(markers)
    table = 72
    data = table + count * 24
    pages = []
    entries = []
    cursor = data
    for i, marker in enumerate(markers):
        raw = bytearray(PAGE)
        raw[0] = marker
        pages.append(raw)
        start = i * 100 if starts is None else starts[i]
        entries.append(struct.pack("<IIIIIBBH", cursor, PAGE, 0, start, start, 0, 0, 0))
        cursor += PAGE
    if ident is None:
        ident = b"\x11" + (b"\x00" * 15)
    hdr = struct.pack(
        "<4sHHHHBBBBB3xIIIIIIII16s",
        b"EPBK", 0, 72, 800, 480, 1, 1, 0, 8, 4,
        count, table, 0, 0, 0, 0, data, cursor, ident,
    )
    hdr += struct.pack("<I", 0)
    with open(path, "wb") as handle:
        handle.write(hdr)
        for entry in entries:
            handle.write(entry)
        for raw in pages:
            handle.write(raw)


def _lib(tmp, title, markers, size=17, starts=None):
    folder = os.path.join(tmp, "books")
    if not os.path.isdir(folder):
        os.makedirs(folder)
    name = "%s.s%d.epbk" % (title, size)
    _book(os.path.join(folder, name), markers, starts, _ident(title))
    return name


class FakePin:
    """Level 1 is up. irq() stores the falling-edge handler."""

    def __init__(self):
        self.level = 1
        self.handler = None

    def value(self):
        return self.level

    def irq(self, handler, trigger=None):
        self.handler = handler

    def fall(self, release):
        if self.handler is None:
            raise AssertionError("irq handler was not armed")
        self.level = 0
        self.handler(self)
        if release:
            self.level = 1


class Panel:
    def __init__(self):
        self.calls = []
        self.width = 800
        self.height = 480

    def init(self):
        self.calls.append("init")

    def display(self, image):
        self.calls.append(("display", bytes(image[:1])))

    def display_epbk(self, image):
        self.calls.append(("display_epbk", bytes(image[:1])))

    def display_partial(self, image, x, y, w, h):
        self.calls.append(("display_partial", bytes(image[:1])))

    def sleep(self):
        self.calls.append("sleep")

    def power_off(self):
        self.calls.append("power_off")
        self.needs_full = True


class LevelPin:
    def __init__(self, level=1):
        self.level = level
        self.trigger = None
        self.handler = None

    def value(self):
        return self.level

    def init(self, mode=None, pull=None):
        return None

    def irq(self, handler, trigger=None):
        self.handler = handler
        self.trigger = trigger


class _Clock:
    def __init__(self):
        self.now = 0

    def ticks_ms(self):
        return self.now

    def ticks_diff(self, a, b):
        return a - b


def _install_pin_machine():
    import types
    machine = types.ModuleType("machine")

    class _Pin:
        IN = 0
        PULL_UP = 1
        IRQ_FALLING = 4
        IRQ_RISING = 8

    machine.Pin = _Pin
    sys.modules["machine"] = machine
    return machine


def _cover_pins(reed, usb):
    names = ("next", "prev", "menu", "home")
    pins = [(name, LevelPin()) for name in names]
    last = {}
    for name in names:
        last[name] = 1
    return LevelPin(reed), LevelPin(usb), pins, last


def _wait(pins, reed, usb, last, lightsleep, clock, sleep_ms):
    _install_pin_machine()
    main.pressed["name"] = None
    try:
        buf = io.StringIO()
        with redirect_stdout(buf):
            reason, key = main.wait_closed(
                pins, reed, usb, last,
                lightsleep=lightsleep,
                sleep_ms=sleep_ms,
                ticks_ms=clock.ticks_ms,
                ticks_diff=clock.ticks_diff,
            )
        return reason, key, buf.getvalue()
    finally:
        sys.modules.pop("machine", None)
        main.pressed["name"] = None


def _drive(root, panel, reed, usb, waits, polls, saves=None, snap=None, on_idle=None):
    """Device loop with a scripted cover. waits None means the cover stays open."""
    import time
    previous = getattr(time, "sleep_ms", None)
    time.sleep_ms = lambda _ms: None
    saved = (
        main.mount_sd, main.make_pins, main.make_cover,
        main.poll, main.wait_closed, main.save_place,
    )
    cover = LevelPin(reed)
    usb_pin = LevelPin(usb)
    names = ("next", "prev", "menu", "home")
    pins = [(name, LevelPin()) for name in names]
    real_save = main.save_place
    main.pressed["name"] = None
    main.mount_sd = lambda: True
    main.make_pins = lambda: pins
    main.make_cover = lambda: (cover, usb_pin)

    def save_place(path, profile_name, filename, page, size, book_key, offset, profile):
        if saves is not None:
            saves.append((filename, page))
        return real_save(path, profile_name, filename, page, size, book_key, offset, profile)

    def poll(_pins, _last):
        if not polls:
            raise _Stop
        item = polls.pop(0)
        if item == "idle":
            if on_idle is not None:
                on_idle()
            return None
        return item

    def wait_closed(_pins, _reed, _usb, last, *_extra, **_kwargs):
        if not waits:
            raise _Stop
        reason, key = waits.pop(0)
        if reason == "cover":
            cover.level = 1
            if snap is not None:
                with open(os.path.join(root, "profiles", "default.json"), encoding="utf-8") as handle:
                    snap.append(json.load(handle))
        if reason == "button" and key:
            last[key] = 0
        return reason, key

    def refused(*_args, **_kwargs):
        raise AssertionError("slept with the cover open")

    main.save_place = save_place
    main.poll = poll
    main.wait_closed = refused if waits is None else wait_closed
    screens = []
    try:
        main.run(root=root, screens=screens, panel=panel)
    except _Stop:
        pass
    finally:
        (
            main.mount_sd, main.make_pins, main.make_cover,
            main.poll, main.wait_closed, main.save_place,
        ) = saved
        main.pressed["name"] = None
        if previous is None:
            del time.sleep_ms
        else:
            time.sleep_ms = previous
    return screens


def _drive_real_sleep(root, panel, lightsleep, clock):
    import time
    previous = {}
    for name in ("sleep_ms", "ticks_ms", "ticks_diff"):
        previous[name] = getattr(time, name, None)
    time.sleep_ms = lambda ms: clock.__setitem__("now", clock["now"] + ms)
    time.ticks_ms = lambda: clock["now"]
    time.ticks_diff = lambda a, b: a - b
    machine = _install_pin_machine()
    machine.lightsleep = lightsleep
    saved = (main.mount_sd, main.make_pins, main.make_cover)
    cover = LevelPin(0)
    names = ("next", "prev", "menu", "home")
    pins = [(name, LevelPin()) for name in names]
    main.pressed["name"] = None
    main.mount_sd = lambda: True
    main.make_pins = lambda: pins
    main.make_cover = lambda: (cover, LevelPin(0))
    screens = []
    try:
        with redirect_stdout(io.StringIO()):
            main.run(root=root, screens=screens, panel=panel)
    except _Stop:
        pass
    finally:
        main.mount_sd, main.make_pins, main.make_cover = saved
        main.pressed["name"] = None
        sys.modules.pop("machine", None)
        for name, old in previous.items():
            if old is None:
                delattr(time, name)
            else:
                setattr(time, name, old)
    return screens


class ReaderTests(unittest.TestCase):
    def test_nine_screens(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1))
            _lib(tmp, "b", (0xB0, 0xB1))
            panel = Panel()
            screens = []
            presses = [
                "next", "prev", "menu", "menu", "next", "prev",
                "home", "next", "menu", "next", "menu", "menu",
            ]
            main.run(root=tmp, presses=presses, screens=screens, panel=panel)
        self.assertEqual(screens, [
            ("a", None),
            ("b", None),
            ("a", None),
            ("a.s17.epbk", 0),
            ("a.s17.epbk", 1),
            ("a.s17.epbk", 0),
            ("Continue reading", None),
            ("Books", None),
            ("a", None),
            ("b", None),
            ("b.s17.epbk", 0),
        ])
        kinds = [call if call in ("init", "sleep") else call[0] for call in panel.calls]
        self.assertEqual(kinds, ["init", "display"] + ["display_partial"] * 10)
        opened = [call for call in panel.calls if isinstance(call, tuple) and call[0] == "display_partial"]
        self.assertEqual(opened[2][1], b"\x5f")
        self.assertEqual(opened[9][1], b"\x4f")

    def _two_books(self, tmp):
        _lib(tmp, "a", (0xA0, 0xA1))
        _lib(tmp, "b", (0xB0, 0xB1))

    def _run(self, tmp, presses):
        panel = Panel()
        screens = []
        main.run(root=tmp, presses=presses, screens=screens, panel=panel)
        return screens

    def test_saved_page_survives_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            first = self._run(tmp, ["menu", "menu", "next", "home", "menu"])
            self.assertEqual(first, [
                ("a", None),
                ("a.s17.epbk", 0),
                ("a.s17.epbk", 1),
                ("Continue reading", None),
                ("a.s17.epbk", 1),
            ])
            second = self._run(tmp, [])
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
            entry = _entry(tmp, "a")
        self.assertEqual(second, [("a.s17.epbk", 1)])
        self.assertEqual(saved, {"profile": "default", "book": "a.s17.epbk", "page": 1})
        self.assertEqual(entry["offset"], 100)
        self.assertEqual(entry["page"], 1)
        self.assertEqual(entry["size_px"], 17)
        self.assertEqual(entry["last_read"], 0)

    def test_other_book_opens_at_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.s17.epbk", "page": 1, "extra": 9}, handle)
            screens = self._run(tmp, ["home", "next", "menu", "next", "menu", "menu"])
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
            got_a = _entry(tmp, "a")["offset"]
            got_b = _entry(tmp, "b")["offset"]
        self.assertEqual(screens, [
            ("a.s17.epbk", 1),
            ("Continue reading", None),
            ("Books", None),
            ("a", None),
            ("b", None),
            ("b.s17.epbk", 0),
        ])
        self.assertEqual(saved, {"profile": "default", "book": "b.s17.epbk", "page": 0})
        self.assertEqual(got_b, 0)
        self.assertEqual(got_a, 100)

    def test_bad_state_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            config = os.path.join(tmp, "config.json")
            raw = b'{"full_every": 3}\n'
            with open(config, "wb") as handle:
                handle.write(raw)
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                handle.write("{")
            out = io.StringIO()
            with redirect_stdout(out):
                screens = self._run(tmp, ["menu", "menu"])
            with open(config, "rb") as handle:
                self.assertEqual(handle.read(), raw)
        self.assertEqual(screens, [("a", None), ("a.s17.epbk", 0)])
        self.assertIn("state ignored", out.getvalue())

    def test_list_move_and_stuck_page_do_not_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            writes = []
            real = main.save_place

            def wrapped(root, profile_name, filename, page, size, book_key, offset, profile):
                writes.append((filename, page))
                return real(root, profile_name, filename, page, size, book_key, offset, profile)

            main.save_place = wrapped
            try:
                self._run(tmp, ["next"])
                self.assertEqual(writes, [])
                self._run(tmp, ["menu", "menu", "prev"])
            finally:
                main.save_place = real
        self.assertEqual(writes, [("a.s17.epbk", 0)])

    def test_page_past_the_end_opens_at_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.s17.epbk", "page": 9}, handle)
            screens = self._run(tmp, [])
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
            offset = _entry(tmp, "a")["offset"]
        self.assertEqual(screens, [("a.s17.epbk", 0)])
        self.assertEqual(saved, {"profile": "default", "book": "a.s17.epbk", "page": 0})
        self.assertEqual(offset, 0)

    def test_packbits_page_is_the_stored_bytes(self):
        run = 128
        payload = bytes([257 - run, 0xA0]) * (PAGE // run)
        dst = bytearray(PAGE)
        main.packbits_into(payload, dst)
        self.assertEqual(dst[0], 0xA0)
        self.assertEqual(dst[-1], 0xA0)
        self.assertEqual(bytes(main.partial_image(dst, 1)[:1]), b"\x5f")
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "books")
            os.makedirs(folder)
            path = os.path.join(folder, "a.s17.epbk")
            table = 72
            data = table + 24
            entry = struct.pack("<IIIIIBBH", data, len(payload), 0, 0, 0, 1, 0, 0)
            hdr = struct.pack(
                "<4sHHHHBBBBB3xIIIIIIII16s",
                b"EPBK", 0, 72, 800, 480, 1, 1, 0, 8, 4,
                1, table, 0, 0, 0, 0, data, data + len(payload), b"\x00" * 16,
            )
            hdr += struct.pack("<I", 0)
            with open(path, "wb") as handle:
                handle.write(hdr)
                handle.write(entry)
                handle.write(payload)
            panel = Panel()
            main.run(root=tmp, presses=["menu", "menu"], screens=[], panel=panel)
        opened = [call for call in panel.calls if isinstance(call, tuple) and call[0] == "display_partial"]
        self.assertEqual(opened[-1][1], b"\x5f")
        with open(os.path.join(ROOT, "firmware", "main.py"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("def _packbits_viper", text)
        self.assertIn("readinto", text)
        self.assertIn("def _invert_into", text)

    def test_press_during_display_moves_cursor_once(self):
        import sys
        import time
        import types
        machine = types.ModuleType("machine")

        class _Pin:
            IN = 0
            PULL_UP = 1
            IRQ_FALLING = 4

            def __init__(self, gp, mode, pull=None):
                self.handler = None
                self.trigger = None

            def init(self, mode, pull=None):
                pass

            def irq(self, handler, trigger=None):
                self.handler = handler
                self.trigger = trigger

            def value(self):
                return 1

        machine.Pin = _Pin
        sys.modules["machine"] = machine
        try:
            boxes = main.menu_layout(
                ["Continue reading", "Books", "Settings"], 1
            )
            self.assertEqual(len(boxes), 3)
            self.assertTrue(boxes[1][5])
            self.assertFalse(boxes[0][5])
            self.assertEqual(boxes[0][0], boxes[1][0])
            self.assertEqual(boxes[0][2], boxes[2][2])
            self.assertGreater(boxes[0][1], 80)
            self.assertLess(boxes[2][1] + boxes[2][3], 720)
            self.assertEqual(boxes[0][0], (main.PORTRAIT_W - boxes[0][2]) // 2)
            wide = main.menu_layout(["a"] * 40, 30)
            self.assertLessEqual(len(wide), 20)
            self.assertTrue(any(box[5] for box in wide))
            armed = main.make_pins()
            self.assertEqual(dict(main.BUTTONS)["next"], 15)
            letter, boxes = main.shelf_layout(["Apple", "Ant", "Zebra"], 0)
            self.assertEqual(letter, "1/3")
            self.assertEqual(len(boxes), 3)
            self.assertTrue(boxes[0][5])
            self.assertFalse(boxes[1][5])
            self.assertFalse(boxes[2][5])
            letter, boxes = main.shelf_layout(["Apple", "Ant", "Zebra"], 2)
            self.assertEqual(letter, "3/3")
            self.assertEqual(len(boxes), 3)
            self.assertTrue(boxes[2][5])
            self.assertEqual(boxes[2][4], ["Zebra"])
            one = main._press(
                ["default"], 0, ["a"], {"a": [(17, "a.s17.epbk")]},
                0, 0, "titles", "", 0, 0, "menu", {}, False,
            )
            self.assertEqual(one[3], "page")
            self.assertEqual(one[4], "a.s17.epbk")
            two = main._press(
                ["default"], 0, ["a"],
                {"a": [(17, "a.s17.epbk"), (24, "a.s24.epbk")]},
                0, 0, "titles", "", 0, 0, "menu", {}, False,
            )
            self.assertEqual(two[3], "sizes")
            self.assertEqual([name for name, _pin in armed], ["next", "prev", "menu", "home"])
            for _name, pin in armed:
                self.assertEqual(pin.trigger, machine.Pin.IRQ_FALLING)
            main.pressed["name"] = None
            armed[0][1].handler(armed[0][1])
            self.assertEqual(main.pressed["name"], "next")
        finally:
            sys.modules.pop("machine", None)
            main.pressed["name"] = None

        def drive(during_paint):
            pins = [(name, FakePin()) for name in ("next", "prev", "menu", "home")]
            nxt = pins[0][1]

            class _Panel:
                def __init__(self):
                    self.paints = 0
                    self.width = 800
                    self.height = 480

                def init(self):
                    pass

                def display(self, image):
                    self.paints += 1
                    if self.paints == 1:
                        during_paint(nxt)

                def display_partial(self, image, x, y, w, h):
                    self.paints += 1

                def display_epbk(self, image):
                    self.paints += 1

                def sleep(self):
                    return None

            with tempfile.TemporaryDirectory() as tmp:
                for name in ("a", "b", "c"):
                    _lib(tmp, name, (0x11,))
                screens = _run_latched(tmp, _Panel(), pins)
            self.assertEqual(screens, [("a", None), ("b", None)])

        # Down and up during the paint. The pin is high again before poll.
        drive(lambda pin: pin.fall(release=True))
        # Still held after the falling edge. The latch and the low level are one press.
        drive(lambda pin: pin.fall(release=False))
        # Held with no edge. The idle 1-to-0 sample still moves once.
        drive(lambda pin: setattr(pin, "level", 0))

    def test_release_bounce_does_not_turn_again(self):
        import time
        previous = getattr(time, "sleep_ms", None)
        time.sleep_ms = lambda _ms: None
        pin = LevelPin()
        pins = [("next", pin)]
        try:
            # Still considered held, then a falling edge as it releases.
            pin.level = 1
            last = {"next": 0}
            main.pressed["name"] = "next"
            self.assertIsNone(main.poll(pins, last))
            self.assertEqual(last["next"], 1)
            # A later tap, released before poll, still counts.
            main.pressed["name"] = "next"
            pin.level = 1
            self.assertEqual(main.poll(pins, last), "next")
            # Held with a fresh edge counts once. A repeat edge while low does not.
            pin.level = 0
            last["next"] = 1
            main.pressed["name"] = "next"
            self.assertEqual(main.poll(pins, last), "next")
            main.pressed["name"] = "next"
            self.assertIsNone(main.poll(pins, last))
        finally:
            main.pressed["name"] = None
            if previous is None:
                del time.sleep_ms
            else:
                time.sleep_ms = previous

    def test_mount_sd_accepts_an_existing_mount(self):
        original = os.listdir

        def listdir(path):
            if path == "/sd":
                return ["books"]
            return original(path)

        os.listdir = listdir
        try:
            self.assertIs(main.mount_sd(), True)
        finally:
            os.listdir = original

    def test_corner_mark_sits_left_of_the_charge(self):
        def native_set(image, px, py):
            nx = (main.PORTRAIT_H - 1) - py
            ny = px
            index = ny * (main.WIDTH // 8) + (nx >> 3)
            mask = 1 << (7 - (nx & 7))
            return (image[index] & mask) != 0

        self.assertEqual(main.MARK_TEXT["up"], "Wi-Fi")
        self.assertEqual(main.MARK_TEXT["wait"], "...")
        if main._glyph_ink("A"):
            plain = bytearray(b"\xff" * main.PAGE)
            main.stamp(plain, "", "83%", 0, "")
            image = bytearray(b"\xff" * main.PAGE)
            main.stamp(image, "", "83%", 0, "up")
            self.assertGreater(sum(a != b for a, b in zip(image, plain)), 0)

    def test_link_mode_names_the_radio(self):
        import sys
        import types
        import link

        net = types.ModuleType("network")

        class _Nic:
            def __init__(self):
                self.on = False
                self.joined = False
                self.code = 0

            def active(self, value=None):
                if value is None:
                    return self.on
                self.on = value
                return None

            def isconnected(self):
                return self.joined

            def status(self):
                return self.code

        ap = _Nic()
        sta = _Nic()
        net.AP_IF = 1
        net.STA_IF = 0
        net.WLAN = lambda kind=0: ap if kind == 1 else sta
        sys.modules["network"] = net
        try:
            self.assertEqual(link.mode(), "")
            sta.on = True
            sta.code = 1
            self.assertEqual(link.mode(), "wait")
            sta.joined = True
            self.assertEqual(link.mode(), "up")
            sta.joined = False
            sta.code = 2
            self.assertEqual(link.mode(), "up")
            sta.code = -2
            self.assertEqual(link.mode(), "down")
            self.assertEqual(main.MARK_TEXT["down"], "No")
            sta.on = False
            ap.on = True
            self.assertEqual(link.mode(), "ap")
            self.assertEqual(main.link_mark(), "ap")
        finally:
            sys.modules.pop("network", None)

    def test_main_has_no_radio(self):
        path = os.path.join(ROOT, "firmware", "main.py")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        for word in (
            "deepsleep", "network", "wifi", "update",
            "sync", "tls", "setup_ap", "boot",
        ):
            self.assertNotIn(word, text)
        self.assertIn("lightsleep(remain)", text)
        self.assertNotIn("lightsleep()", text)

    def test_make_cover_pins(self):
        import sys
        import types
        machine = types.ModuleType("machine")
        made = []

        class _Pin:
            IN = 0
            PULL_UP = 1

            def __init__(self, gp, mode, pull=None):
                made.append((gp, mode, pull))

        machine.Pin = _Pin
        sys.modules["machine"] = machine
        try:
            main.make_cover()
        finally:
            sys.modules.pop("machine", None)
        self.assertEqual(made, [(7, 0, 1), (6, 0, None)])

    def test_open_cover_keeps_partial_turns(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1))
            panel = Panel()
            screens = _drive(tmp, panel, reed=1, usb=1, waits=None, polls=["menu", "menu", "next"])
        self.assertEqual(screens, [
            ("a", None),
            ("a.s17.epbk", 0),
            ("a.s17.epbk", 1),
        ])
        kinds = [call if call == "init" or call == "sleep" else call[0] for call in panel.calls]
        self.assertEqual(kinds, [
            "init", "display",
            "display_partial",
            "display_partial",
        ])

    def test_cover_closed_sleeps_the_panel_once_per_wake(self):
        calls = []

        def lightsleep(ms):
            self.assertGreater(ms, 0)
            calls.append(ms)
            clock["now"] += ms
            if len(calls) >= 2:
                raise _Stop

        clock = {"now": 0}
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0,))
            panel = Panel()
            screens = _drive_real_sleep(tmp, panel, lightsleep, clock)
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                state = json.load(handle)
            with open(os.path.join(tmp, "profiles", "default.json"), encoding="utf-8") as handle:
                profile = json.load(handle)
        self.assertEqual(screens, [("a", None)])
        self.assertEqual(panel.calls.count("sleep"), 0)
        self.assertEqual(panel.calls.count("power_off"), 2)
        self.assertGreaterEqual(len(calls), 1)
        self.assertTrue(all(ms > 0 for ms in calls))
        self.assertEqual(state, {"profile": "default"})
        self.assertEqual(profile, {})

    def test_usb_present_polls_without_lightsleep(self):
        slept = []
        reed, usb, pins, last = _cover_pins(reed=0, usb=1)
        clock = _Clock()

        def sleep_ms(ms):
            clock.now += ms
            if clock.now > 500:
                pins[0][1].level = 0

        def lightsleep(ms):
            slept.append(ms)

        reason, key, text = _wait(pins, reed, usb, last, lightsleep, clock, sleep_ms)
        self.assertEqual(slept, [])
        self.assertEqual((reason, key), ("button", "next"))
        self.assertIn("cover closed", text)
        self.assertEqual(text.count("polling"), 1)

    def test_early_lightsleep_polls_until_the_cover_opens(self):
        reed, usb, pins, last = _cover_pins(reed=0, usb=0)
        clock = _Clock()
        calls = []

        def sleep_ms(ms):
            clock.now += ms
            if clock.now > 400:
                reed.level = 1

        def lightsleep(ms):
            calls.append(ms)
            clock.now += 1

        reason, key, text = _wait(pins, reed, usb, last, lightsleep, clock, sleep_ms)
        self.assertEqual(calls, [main.SLEEP_MS])
        self.assertEqual((reason, key), ("cover", None))
        self.assertEqual(text.count("polling"), 1)
        self.assertEqual(reed.trigger, 8)

    def test_irq_name_alone_does_not_press(self):
        reed, usb, pins, last = _cover_pins(reed=0, usb=0)
        clock = _Clock()
        calls = []

        def lightsleep(ms):
            calls.append(ms)
            if len(calls) == 1:
                main.pressed["name"] = "next"
                clock.now += 1000
            else:
                clock.now += ms

        reason, key, text = _wait(pins, reed, usb, last, lightsleep, clock, lambda ms: setattr(clock, "now", clock.now + ms) or None)
        self.assertEqual((reason, key), ("timeout", None))
        self.assertGreaterEqual(len(calls), 2)
        self.assertNotIn("polling", text)
        self.assertTrue(all(pin.level == 1 for _name, pin in pins))

    def test_held_button_presses_once_after_release(self):
        reed, usb, pins, last = _cover_pins(reed=0, usb=1)
        last["next"] = 0
        pins[0][1].level = 0
        clock = _Clock()
        seen_high = []

        def sleep_ms(ms):
            clock.now += ms
            if 800 <= clock.now < 1100:
                pins[0][1].level = 1
            elif clock.now >= 1100:
                pins[0][1].level = 0

        real_value = pins[0][1].value

        def value():
            level = real_value()
            if level == 1:
                seen_high.append(level)
            return level

        pins[0][1].value = value
        reason, key, _text = _wait(pins, reed, usb, last, lambda ms: None, clock, sleep_ms)
        self.assertEqual((reason, key), ("button", "next"))
        self.assertTrue(seen_high)
        self.assertGreaterEqual(clock.now, 1100)

    def test_opening_the_cover_redraws_without_writing_state(self):
        raw = b'{"full_every": 10, "extra": 1}\n'
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1))
            cfg = os.path.join(tmp, "config.json")
            with open(cfg, "wb") as handle:
                handle.write(raw)
            panel = Panel()
            saves = []
            screens = _drive(
                tmp, panel, reed=0, usb=0,
                waits=[("timeout", None), ("cover", None)],
                polls=[],
                saves=saves,
            )
            with open(cfg, "rb") as handle:
                after = handle.read()
            with open(os.path.join(tmp, "profiles", "default.json"), encoding="utf-8") as handle:
                self.assertEqual(json.load(handle), {})
            self.assertEqual(saves, [])
        self.assertEqual(after, raw)
        self.assertEqual(saves, [])
        self.assertEqual(screens, [("a", None), ("a", None)])
        self.assertEqual(panel.calls.count("sleep"), 0)
        kinds = [call if isinstance(call, str) else call[0] for call in panel.calls]
        self.assertEqual(kinds, [
            "init", "display",
            "power_off",
            "power_off",
            "init", "display",
        ])

    def test_button_under_the_cover_is_a_full_then_partials_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1, 0xA2))
            panel = Panel()
            saves = []
            snap = []
            screens = _drive(
                tmp, panel, reed=0, usb=1,
                waits=[
                    ("button", "menu"), ("button", "menu"), ("button", "next"),
                    ("timeout", None), ("cover", None),
                ],
                polls=["next"],
                saves=saves,
                snap=snap,
            )
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
            later = _entry(tmp, "a")["offset"]
        self.assertEqual(snap, [{
            main.hex_id(_ident("a")): {"offset": 100, "size_px": 17, "page": 1, "last_read": 0},
        }])
        self.assertEqual(saved, {"profile": "default", "book": "a.s17.epbk", "page": 2})
        self.assertEqual(later, 200)
        self.assertEqual(saves, [("a.s17.epbk", 0), ("a.s17.epbk", 1), ("a.s17.epbk", 2)])
        self.assertEqual(screens, [
            ("a", None),
            ("a.s17.epbk", 0),
            ("a.s17.epbk", 0),
            ("a.s17.epbk", 1),
            ("a.s17.epbk", 1),
            ("a.s17.epbk", 2),
        ])
        kinds = [call if isinstance(call, str) else call[0] for call in panel.calls]
        self.assertEqual(kinds, [
            "init", "display",
            "power_off",
            "init", "display_epbk",
            "power_off",
            "init", "display_epbk",
            "power_off",
            "init", "display_epbk",
            "power_off",
            "power_off",
            "init", "display_epbk",
            "display_partial",
        ])
        partials = [call for call in panel.calls if isinstance(call, tuple)]
        self.assertEqual(partials[-1][1], b"\x5d")

    def test_prev_on_the_first_page_resends_without_saving(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1))
            panel = Panel()
            saves = []
            screens = _drive(
                tmp, panel, reed=0, usb=0,
                waits=[("button", "menu"), ("button", "menu"), ("button", "prev")],
                polls=[],
                saves=saves,
            )
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
            offset = _entry(tmp, "a")["offset"]
        self.assertEqual(saved, {"profile": "default", "book": "a.s17.epbk", "page": 0})
        self.assertEqual(offset, 0)
        self.assertEqual(saves, [("a.s17.epbk", 0)])
        self.assertEqual(screens, [
            ("a", None),
            ("a.s17.epbk", 0),
            ("a.s17.epbk", 0),
            ("a.s17.epbk", 0),
        ])
        pages = [call for call in panel.calls if isinstance(call, tuple)]
        self.assertEqual(pages[-1][0], "display_epbk")
        self.assertEqual(pages[-1][1], pages[-2][1])
        self.assertEqual(pages[-1][1], b"\xa0")

    def test_refresh_timeout_keeps_the_loop_and_the_next_turn_is_full(self):
        class Timing(Panel):
            def __init__(self):
                super().__init__()
                self.partial_n = 0
                self.gp1 = 0
                self.needs_full = False
                self.rail_on = True

            def display_partial(self, image, x, y, w, h):
                self.partial_n += 1
                self.calls.append(("display_partial", bytes(image[:1])))
                if self.partial_n == 2:
                    raise OSError("busy timeout")

            def power_off(self):
                self.gp1 = 1
                self.calls.append("power_off")
                self.needs_full = True
                self.rail_on = False

        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1, 0xA2))
            panel = Timing()
            err = io.StringIO()
            with redirect_stderr(err):
                _drive(
                    tmp, panel, reed=1, usb=1, waits=None,
                    polls=["menu", "next", "next"],
                )
        self.assertIn("busy timeout", err.getvalue())
        self.assertEqual(panel.gp1, 1)
        off = panel.calls.index("power_off")
        after = [
            call if isinstance(call, str) else call[0]
            for call in panel.calls[off + 1:]
        ]
        self.assertEqual(after[0], "init")
        self.assertEqual(after[1], "display_epbk")

    def test_ctrl_c_leaves_gp1_high(self):
        class Stop(Panel):
            def __init__(self):
                super().__init__()
                self.gp1 = 0

            def display(self, image):
                raise KeyboardInterrupt

            def power_off(self):
                self.gp1 = 1
                self.calls.append("power_off")

        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0,))
            panel = Stop()
            with self.assertRaises(KeyboardInterrupt):
                _drive(tmp, panel, reed=1, usb=1, waits=None, polls=[])
        self.assertEqual(panel.gp1, 1)

    def test_forced_full_restarts_the_partial_count(self):
        class Rail(Panel):
            def __init__(self):
                super().__init__()
                self.partial_n = 0
                self.needs_full = False
                self.rail_on = True

            def display_partial(self, image, x, y, w, h):
                self.partial_n += 1
                self.calls.append(("display_partial", bytes(image[:1])))
                if self.partial_n == 2:
                    self.needs_full = True
                    self.rail_on = False

            def init(self):
                self.calls.append("init")
                self.rail_on = True

        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5, 0xA6, 0xA7))
            with open(os.path.join(tmp, "config.json"), "w", encoding="utf-8") as handle:
                handle.write('{"full_every": 3}\n')
            panel = Rail()
            _drive(
                tmp, panel, reed=1, usb=1, waits=None,
                polls=["menu"] + ["next"] * 6,
            )
        seen = []
        partials = 0
        for call in panel.calls:
            if not isinstance(call, tuple):
                continue
            if call[0] == "display_partial":
                partials += 1
                if partials > 2:
                    seen.append("partial")
            elif call[0] == "display_epbk" and partials >= 2:
                seen.append("full")
        self.assertEqual(seen, ["full", "partial", "partial", "partial", "full"])


class LabelTests(unittest.TestCase):
    def test_charge_matches_the_bench_scale(self):
        raw = 21256
        soc = raw / 256.0
        self.assertGreater(soc, 83.0)
        self.assertLess(soc, 83.1)
        self.assertEqual(main.charge_label(soc), "83%")
        self.assertEqual(main.charge_label(150), "100%")
        self.assertEqual(main.charge_label(-2), "0%")

    def test_vsys_matches_the_bench_scale(self):
        raw = 30772
        volts = raw * 3 * 3.3 / 65535
        self.assertEqual(main.vsys_label(raw), "%.2fV" % volts)
        self.assertEqual(main.vsys_label(raw), "4.65V")

    def test_missing_gauge_uses_vsys_and_restores_the_pin(self):
        class _Pin:
            def __init__(self, level):
                self.level = level
                self.inits = []

            def value(self):
                return self.level

            def init(self, mode=None, value=None):
                self.inits.append((mode, value))
                self.level = value

        pin = _Pin(0)
        self.assertEqual(main.sample_vsys(pin, lambda: 30772, 1, 7), 30772)
        self.assertEqual(pin.level, 0)
        self.assertEqual(pin.inits, [(7, 1), (7, 0)])
        held = _Pin(1)
        main.sample_vsys(held, lambda: 1, 1, 7)
        self.assertEqual(held.level, 1)

        def missing():
            raise OSError("absent")

        used = []

        def vsys():
            used.append("vsys")
            return main.vsys_label(30772)

        self.assertEqual(main.battery_from(lambda: "83%", vsys), "83%")
        self.assertEqual(used, [])
        self.assertEqual(main.battery_from(missing, vsys), "4.65V")
        self.assertEqual(main.battery_from(missing, missing), "")
        with open(os.path.join(ROOT, "firmware", "main.py"), encoding="utf-8") as handle:
            source = handle.read()
        body = source.split("def battery_text():", 1)[1].split("\ndef ", 1)[0]
        self.assertNotIn("sample_vsys", body)
        self.assertNotIn("Pin(25)", body)
        self.assertNotIn("ADC(29)", body)

    def test_book_caption_and_clip(self):
        self.assertEqual(main.book_caption("Title.epbk"), "Title")
        self.assertEqual(main.book_caption("Title.EPBK"), "Title")
        self.assertEqual(main.book_caption("notes.txt"), "notes.txt")
        battery = "83%"
        clipped = main.clip_caption("N" * 80, battery)
        self.assertTrue(clipped.endswith("..."))
        name_end = main.LABEL_MARGIN + main.GLYPH * len(clipped)
        batt_x = main.PORTRAIT_W - main.LABEL_MARGIN - main.GLYPH * len(battery)
        self.assertLessEqual(name_end + main.LABEL_GAP, batt_x)
        marked = main.clip_caption("N" * 80, battery, "up")
        mark_x = batt_x - main.LABEL_GAP - main.MARK_W
        marked_end = main.LABEL_MARGIN + main.GLYPH * len(marked)
        self.assertLessEqual(marked_end + main.LABEL_GAP, mark_x)
        self.assertLess(len(marked), len(clipped))

    def test_portrait_corners_match_rotate270(self):
        portrait = bytearray(main.PAGE)
        for px, py in ((20, 12), (470, 10)):
            portrait[py * main.PORTRAIT_ROW + (px >> 3)] |= 1 << (7 - (px & 7))
        native = main.rotate270(portrait)
        other = bytearray(main.PAGE)
        for px, py in ((20, 12), (470, 10)):
            main._native_bit(other, px, py, True)
        self.assertEqual(bytes(other), bytes(native))
        self.assertEqual(other[0], 0)

    def test_open_page_shows_the_name_and_stays_partial(self):
        seen = []
        real = main.stamp

        def wrap(image, caption, battery, polarity, mark=""):
            real(image, caption, battery, polarity, mark)
            seen.append((caption, battery, polarity, image[0]))

        main.stamp = wrap
        try:
            with tempfile.TemporaryDirectory() as tmp:
                raw = b'{"full_every": 10, "extra": 1}\n'
                cfg = os.path.join(tmp, "config.json")
                with open(cfg, "wb") as handle:
                    handle.write(raw)
                _lib(tmp, "Title", (0xA0, 0xA1))
                panel = Panel()
                screens = []
                main.run(
                    root=tmp, presses=["menu", "menu", "next"], screens=screens, panel=panel,
                )
                with open(cfg, "rb") as handle:
                    after = handle.read()
                with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                    saved = json.load(handle)
                title_entry = _entry(tmp, "Title")
        finally:
            main.stamp = real
        self.assertEqual(after, raw)
        self.assertEqual(saved, {"profile": "default", "book": "Title.s17.epbk", "page": 1})
        self.assertEqual(title_entry, {"offset": 100, "size_px": 17, "page": 1, "last_read": 0})
        self.assertEqual(screens, [
            ("Title", None),
            ("Title.s17.epbk", 0),
            ("Title.s17.epbk", 1),
        ])
        self.assertEqual(seen[0][0], "")
        self.assertEqual(seen[1][0], "Title")
        self.assertEqual(seen[2][0], "Title")
        self.assertEqual(seen[1][3], 0xA0)
        self.assertEqual(seen[1][2], 1)
        kinds = [call if isinstance(call, str) else call[0] for call in panel.calls]
        self.assertEqual(kinds, [
            "init", "display",
            "display_partial",
            "display_partial",
        ])


class LibraryTests(unittest.TestCase):
    def test_one_title_two_sizes_and_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "pride", (0x11,), size=20)
            _lib(tmp, "pride", (0x11,), size=17)
            _lib(tmp, "pride", (0x11,), size=7)
            folder = os.path.join(tmp, "books")
            _book(os.path.join(folder, "pride.s07.epbk"), (0x22,))
            with open(os.path.join(folder, "notes.epbk"), "wb") as handle:
                handle.write(b"EPBK")
            with open(os.path.join(folder, "pride.s18.epbk"), "wb") as handle:
                handle.write(b"PK\x03\x04")
            with open(os.path.join(tmp, "root.s17.epbk"), "wb") as handle:
                handle.write(b"EPBK")
            titles, files = main.list_library(tmp)
        self.assertEqual(titles, ["pride"])
        self.assertEqual([size for size, _name in files["pride"]], [7, 17, 20])
        self.assertEqual(files["pride"][0][1], "pride.s07.epbk")

    def test_size_change_uses_start_char(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "pride", (0x11, 0x12, 0x13), size=17, starts=(0, 100, 250))
            _lib(tmp, "pride", (0x21, 0x22, 0x23, 0x24), size=20, starts=(0, 80, 200, 400))
            _lib(tmp, "other", (0x31,))
            screens = []
            panel = Panel()
            main.run(
                root=tmp,
                presses=[
                    "next", "menu", "menu", "next",
                    "home", "next", "menu", "menu", "next", "menu",
                ],
                screens=screens,
                panel=panel,
            )
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
            pride = _entry(tmp, "pride")
        self.assertEqual(screens[0], ("other", None))
        self.assertEqual(screens[3], ("pride.s17.epbk", 0))
        self.assertEqual(screens[4], ("pride.s17.epbk", 1))
        self.assertEqual(screens[-1], ("pride.s20.epbk", 1))
        self.assertEqual(saved, {"profile": "default", "book": "pride.s20.epbk", "page": 1})
        self.assertEqual(pride, {"offset": 80, "size_px": 20, "page": 1, "last_read": 0})
        kinds = [call if isinstance(call, str) else call[0] for call in panel.calls]
        self.assertIn("display_partial", kinds)

    def test_same_size_keeps_the_page_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1, 0xA2))
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.s17.epbk", "page": 1}, handle)
            screens = []
            main.run(root=tmp, presses=[], screens=screens, panel=Panel())
        self.assertEqual(screens, [("a.s17.epbk", 1)])

    def _screens(self, tmp, presses):
        screens = []
        main.run(root=tmp, presses=presses, screens=screens, panel=Panel())
        return screens

    def test_refresh_keeps_other_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0,))
            path = os.path.join(tmp, "config.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"full_every": 10, "other": 1}, handle)
            self._screens(tmp, ["home", "next", "next", "menu", "menu", "next", "menu"])
            with open(path, encoding="utf-8") as handle:
                saved = json.load(handle)
            self.assertFalse(main.save_full_every(tmp, 0))
            with open(path, encoding="utf-8") as handle:
                again = json.load(handle)
        self.assertEqual(saved["full_every"], 11)
        self.assertEqual(saved["other"], 1)
        self.assertEqual(again["full_every"], 11)

    def test_idle_minutes_save_beside_full_every(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "config.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"full_every": 4, "other": 2}, handle)
            self.assertEqual(main.load_idle_min(tmp), main.home.IDLE_MIN)
            self.assertFalse(main.save_idle_min(tmp, 0))
            self.assertFalse(main.save_idle_min(tmp, 61))
            self.assertTrue(main.save_idle_min(tmp, 5))
            with open(path, encoding="utf-8") as handle:
                saved = json.load(handle)
            self.assertEqual(main.load_idle_min(tmp), 5)
        self.assertEqual(saved["idle_min"], 5)
        self.assertEqual(saved["full_every"], 4)
        self.assertEqual(saved["other"], 2)

    def test_idle_row_saves_the_minutes(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0,))
            path = os.path.join(tmp, "config.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"full_every": 10, "other": 1}, handle)
            self._screens(tmp, [
                "home", "next", "next", "menu",
                "next", "menu",
                "next", "menu",
            ])
            with open(path, encoding="utf-8") as handle:
                saved = json.load(handle)
        self.assertEqual(saved["idle_min"], 6)
        self.assertEqual(saved["full_every"], 10)
        self.assertEqual(saved["other"], 1)

    def test_idle_cut_then_the_next_page_is_full(self):
        import time
        clock = {"now": 0}
        previous = (
            getattr(time, "ticks_ms", None),
            getattr(time, "ticks_diff", None),
        )
        time.ticks_ms = lambda: clock["now"]
        time.ticks_diff = lambda a, b: a - b

        class IdlePanel(Panel):
            def __init__(self):
                super().__init__()
                self.rail_on = True
                self.needs_full = False

            def rail_off(self):
                self.calls.append("rail_off")
                self.rail_on = False
                self.needs_full = True

            def init(self):
                self.calls.append("init")
                self.rail_on = True
                self.needs_full = False

        try:
            with tempfile.TemporaryDirectory() as tmp:
                _lib(tmp, "a", (0xA0, 0xA1))
                with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                    json.dump({"book": "a.s17.epbk", "page": 0}, handle)
                panel = IdlePanel()
                _drive(
                    tmp, panel, reed=1, usb=1, waits=None,
                    polls=["idle", "next"],
                    on_idle=lambda: clock.__setitem__("now", 5 * 60 * 1000),
                )
        finally:
            if previous[0] is None:
                del time.ticks_ms
            else:
                time.ticks_ms = previous[0]
            if previous[1] is None:
                del time.ticks_diff
            else:
                time.ticks_diff = previous[1]
        self.assertIn("rail_off", panel.calls)
        after = panel.calls[panel.calls.index("rail_off") + 1:]
        kinds = [call if isinstance(call, str) else call[0] for call in after]
        self.assertEqual(kinds[0], "init")
        self.assertEqual(kinds[1], "display_epbk")

    def test_idle_cut_stays_off_when_the_mark_changes(self):
        import time
        clock = {"now": 0}
        marks = {"value": ""}
        previous = (
            getattr(time, "ticks_ms", None),
            getattr(time, "ticks_diff", None),
            main.link_mark,
        )
        time.ticks_ms = lambda: clock["now"]
        time.ticks_diff = lambda a, b: a - b
        main.link_mark = lambda: marks["value"]

        class IdlePanel(Panel):
            def __init__(self):
                super().__init__()
                self.rail_on = True
                self.needs_full = False

            def rail_off(self):
                self.calls.append("rail_off")
                self.rail_on = False
                self.needs_full = True

        def move_mark():
            clock["now"] = 5 * 60 * 1000
            marks["value"] = "sta"

        try:
            with tempfile.TemporaryDirectory() as tmp:
                _lib(tmp, "a", (0xA0, 0xA1))
                with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                    json.dump({"book": "a.s17.epbk", "page": 0}, handle)
                panel = IdlePanel()
                _drive(
                    tmp, panel, reed=1, usb=1, waits=None,
                    polls=["idle", "idle"],
                    on_idle=move_mark,
                )
        finally:
            if previous[0] is None:
                del time.ticks_ms
            else:
                time.ticks_ms = previous[0]
            if previous[1] is None:
                del time.ticks_diff
            else:
                time.ticks_diff = previous[1]
            main.link_mark = previous[2]
        self.assertIn("rail_off", panel.calls)
        after = panel.calls[panel.calls.index("rail_off") + 1:]
        self.assertEqual(after, [])

    def test_later_rows_do_not_start_setup(self):
        called = []
        real = main.home.offer
        main.home.offer = lambda *_a, **_k: called.append("offer")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _lib(tmp, "a", (0xA0,))
                screens = self._screens(tmp, [
                    "home", "next", "next", "menu", "next", "next", "next", "menu", "menu",
                ])
        finally:
            main.home.offer = real
        self.assertEqual(called, [])
        self.assertEqual(screens[-2], ("Not joined", None))
        self.assertEqual(screens[-1][0], "Sync books")

    def test_wifi_row_opens_the_confirm_screen(self):
        called = []
        real = main.home.offer
        def fake(panel=None):
            called.append(panel)

        main.home.offer = fake
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _lib(tmp, "a", (0xA0,))
                screens = self._screens(tmp, ["home", "next", "next", "menu", "next", "next", "menu"])
        finally:
            main.home.offer = real
        self.assertEqual(len(called), 1)
        self.assertIsNotNone(called[0])
        self.assertNotIn("power_off", called[0].calls)
        self.assertTrue(screens[-1][0].startswith("Wi-Fi"))

    def test_check_row_shows_the_result(self):
        seen = []
        real = main.home.check

        def fake(root, panel=None):
            seen.append((root, panel))
            return ["Up to date"]

        main.home.check = fake
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _lib(tmp, "a", (0xA0,))
                screens = self._screens(tmp, [
                    "home", "next", "next", "menu", "next", "next", "next", "next", "menu",
                ])
        finally:
            main.home.check = real
        self.assertEqual(seen[0][0], tmp)
        self.assertIsNotNone(seen[0][1])
        self.assertNotIn("power_off", seen[0][1].calls)
        self.assertEqual(screens[-1], ("Up to date", None))

    def test_sync_reloads_the_shelf(self):
        real = main.home.fetch_books

        def fake(root, panel=None):
            self.assertIsNotNone(panel)
            _lib(root, "New", (0xB0,), size=16)
            return ["Synced", "1"]

        main.home.fetch_books = fake
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _lib(tmp, "Old", (0xA0,))
                screens = self._screens(tmp, [
                    "home", "next", "next", "menu",
                    "next", "next", "next", "menu",
                    "home", "prev", "menu",
                ])
        finally:
            main.home.fetch_books = real
        self.assertIn(("New", None), screens)

    def test_home_on_a_page_opens_the_top_list(self):
        files = {"a": [(17, "a.s17.epbk")]}
        stayed = main._press(
            ["default"], 0, ["a"], files, 0, 0, "page", "a.s17.epbk", 1, 2,
            "menu", {}, False)
        self.assertEqual(stayed[3], "page")
        self.assertFalse(stayed[7])
        titles = main._press(
            ["default"], 0, ["a"], files, 0, 0, "page", "a.s17.epbk", 1, 2,
            "home", {}, False)
        self.assertEqual(titles[3], "shelf")
        profiles = main._press(
            ["ann", "bo"], 0, ["a"], files, 0, 0, "page", "a.s17.epbk", 1, 2,
            "home", {}, True)
        self.assertEqual(profiles[3], "profiles")

    def test_other_title_opens_at_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1), starts=(0, 50))
            _lib(tmp, "b", (0xB0, 0xB1), starts=(0, 10))
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.s17.epbk", "page": 1}, handle)
            screens = []
            main.run(
                root=tmp, presses=["home", "next", "menu", "next", "menu", "menu"],
                screens=screens, panel=Panel(),
            )
        self.assertEqual(screens[0], ("a.s17.epbk", 1))
        self.assertEqual(screens[-1], ("b.s17.epbk", 0))

    def test_same_start_keeps_the_page_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1, 0xA2), starts=(0, 0, 161))
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.s17.epbk", "page": 0}, handle)
            screens = []
            main.run(root=tmp, presses=[], screens=screens, panel=Panel())
        self.assertEqual(screens, [("a.s17.epbk", 0)])

    def test_one_saved_book_opens_on_power_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1), starts=(0, 40))
            folder = os.path.join(tmp, "profiles")
            os.makedirs(folder)
            key = main.hex_id(_ident("a"))
            with open(os.path.join(folder, "default.json"), "w", encoding="utf-8") as handle:
                json.dump({key: {"offset": 40, "size_px": 17, "last_read": 0}}, handle)
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"profile": "default"}, handle)
            screens = []
            main.run(root=tmp, presses=[], screens=screens, panel=Panel())
        self.assertEqual(screens, [("a.s17.epbk", 1)])

    def test_missing_profiles_creates_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0,))
            screens = []
            main.run(root=tmp, presses=[], screens=screens, panel=Panel())
            with open(os.path.join(tmp, "profiles", "default.json"), encoding="utf-8") as handle:
                profile = json.load(handle)
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                state = json.load(handle)
        self.assertEqual(screens, [("a", None)])
        self.assertEqual(profile, {})
        self.assertEqual(state, {"profile": "default"})

    def test_two_profiles_keep_separate_places(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1), starts=(0, 100))
            folder = os.path.join(tmp, "profiles")
            os.makedirs(folder)
            for name in ("ada", "default"):
                with open(os.path.join(folder, name + ".json"), "w", encoding="utf-8") as handle:
                    handle.write("{}")
            screens = []
            main.run(
                root=tmp,
                presses=[
                    "menu", "next", "menu", "menu", "menu", "next",
                    "home", "prev", "menu", "next", "menu", "menu", "menu",
                ],
                screens=screens,
                panel=Panel(),
            )
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                state = json.load(handle)
            ada = _entry(tmp, "a", "ada")
            default = _entry(tmp, "a", "default")
        self.assertEqual(screens[0], ("default", None))
        self.assertEqual(screens[5], ("a.s17.epbk", 1))
        self.assertEqual(screens[-1], ("a.s17.epbk", 0))
        self.assertEqual(default, {"offset": 100, "size_px": 17, "page": 1, "last_read": 0})
        self.assertEqual(ada, {"offset": 0, "size_px": 17, "page": 0, "last_read": 0})
        self.assertEqual(state, {"profile": "ada", "book": "a.s17.epbk", "page": 0})

    def test_bad_profile_is_ignored(self):
        raw = b'{"full_every": 4}\n'
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1))
            folder = os.path.join(tmp, "profiles")
            os.makedirs(folder)
            with open(os.path.join(folder, "default.json"), "w", encoding="utf-8") as handle:
                handle.write("{")
            cfg = os.path.join(tmp, "config.json")
            with open(cfg, "wb") as handle:
                handle.write(raw)
            out = io.StringIO()
            screens = []
            with redirect_stdout(out):
                main.run(root=tmp, presses=["menu", "menu"], screens=screens, panel=Panel())
            with open(cfg, "rb") as handle:
                after = handle.read()
        self.assertIn("profile ignored", out.getvalue())
        self.assertEqual(after, raw)
        self.assertEqual(screens[-1], ("a.s17.epbk", 0))

    def test_old_state_migrates_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            _lib(tmp, "a", (0xA0, 0xA1), starts=(0, 80))
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.s17.epbk", "page": 1}, handle)
            screens = []
            main.run(root=tmp, presses=[], screens=screens, panel=Panel())
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                state = json.load(handle)
            entry = _entry(tmp, "a")
        self.assertEqual(screens, [("a.s17.epbk", 1)])
        self.assertEqual(state, {"profile": "default", "book": "a.s17.epbk", "page": 1})
        self.assertEqual(entry, {"offset": 80, "size_px": 17, "page": 1, "last_read": 0})


if __name__ == "__main__":
    unittest.main()
