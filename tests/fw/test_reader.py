"""Two books: list, open, turn, back, open the other. Nine screens."""
import io
import json
import os
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware"))

import main

PAGE = 48000


class _Stop(Exception):
    pass


def _run_latched(root, panel, pins):
    """Button loop for two polls. A third poll stops the reader."""
    import time
    previous = getattr(time, "sleep_ms", None)
    time.sleep_ms = lambda _ms: None
    saved = (main.mount_sd, main.make_pins, main.poll)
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
    main.poll = limited
    screens = []
    try:
        main.run(root=root, screens=screens, panel=panel)
    except _Stop:
        pass
    finally:
        main.mount_sd, main.make_pins, main.poll = saved
        main.pressed["name"] = None
        if previous is None:
            del time.sleep_ms
        else:
            time.sleep_ms = previous
    return screens


def _book(path, markers):
    count = len(markers)
    table = 72
    data = table + count * 24
    pages = []
    entries = []
    cursor = data
    for marker in markers:
        raw = bytearray(PAGE)
        raw[0] = marker
        pages.append(raw)
        entries.append(struct.pack("<IIIIIBBH", cursor, PAGE, 0, 0, 0, 0, 0, 0))
        cursor += PAGE
    hdr = struct.pack(
        "<4sHHHHBBBBB3xIIIIIIII16s",
        b"EPBK", 0, 72, 800, 480, 1, 1, 0, 8, 4,
        count, table, 0, 0, 0, 0, data, cursor, b"\x00" * 16,
    )
    hdr += struct.pack("<I", 0)
    with open(path, "wb") as handle:
        handle.write(hdr)
        for entry in entries:
            handle.write(entry)
        for raw in pages:
            handle.write(raw)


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


class ReaderTests(unittest.TestCase):
    def test_nine_screens(self):
        with tempfile.TemporaryDirectory() as tmp:
            _book(os.path.join(tmp, "a.epbk"), (0xA0, 0xA1))
            _book(os.path.join(tmp, "b.epbk"), (0xB0, 0xB1))
            panel = Panel()
            screens = []
            presses = ["next", "prev", "menu", "next", "prev", "back", "next", "menu"]
            main.run(root=tmp, presses=presses, screens=screens, panel=panel)
        self.assertEqual(screens, [
            ("a.epbk", None),
            ("b.epbk", None),
            ("a.epbk", None),
            ("a.epbk", 0),
            ("a.epbk", 1),
            ("a.epbk", 0),
            ("a.epbk", None),
            ("b.epbk", None),
            ("b.epbk", 0),
        ])
        kinds = [call if call == "init" else call[0] for call in panel.calls]
        self.assertEqual(kinds, [
            "init", "display",
            "display_partial", "display_partial",
            "init", "display_epbk",
            "display_partial", "display_partial",
            "init", "display",
            "display_partial",
            "init", "display_epbk",
        ])
        self.assertEqual(panel.calls[5][1], b"\xa0")
        self.assertEqual(panel.calls[6][1], b"\x5e")
        self.assertEqual(panel.calls[7][1], b"\x5f")
        self.assertEqual(panel.calls[12][1], b"\xb0")

    def _two_books(self, tmp):
        _book(os.path.join(tmp, "a.epbk"), (0xA0, 0xA1))
        _book(os.path.join(tmp, "b.epbk"), (0xB0, 0xB1))

    def _run(self, tmp, presses):
        panel = Panel()
        screens = []
        main.run(root=tmp, presses=presses, screens=screens, panel=panel)
        return screens

    def test_saved_page_survives_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            first = self._run(tmp, ["menu", "next", "back", "menu"])
            self.assertEqual(first, [
                ("a.epbk", None),
                ("a.epbk", 0),
                ("a.epbk", 1),
                ("a.epbk", None),
                ("a.epbk", 1),
            ])
            second = self._run(tmp, ["menu"])
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
        self.assertEqual(second, [
            ("a.epbk", None),
            ("a.epbk", 1),
        ])
        self.assertEqual(saved, {"book": "a.epbk", "page": 1})

    def test_other_book_opens_at_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.epbk", "page": 1, "extra": 9}, handle)
            screens = self._run(tmp, ["next", "menu"])
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
        self.assertEqual(screens, [
            ("a.epbk", None),
            ("b.epbk", None),
            ("b.epbk", 0),
        ])
        self.assertEqual(saved, {"book": "b.epbk", "page": 0})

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
                screens = self._run(tmp, ["menu"])
            with open(config, "rb") as handle:
                self.assertEqual(handle.read(), raw)
        self.assertEqual(screens, [("a.epbk", None), ("a.epbk", 0)])
        self.assertIn("state ignored", out.getvalue())

    def test_list_move_and_stuck_page_do_not_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            writes = []
            real = main.save_state

            def wrapped(root, book, page):
                writes.append((book, page))
                return real(root, book, page)

            main.save_state = wrapped
            try:
                self._run(tmp, ["next"])
                self.assertEqual(writes, [])
                self.assertFalse(os.path.exists(os.path.join(tmp, "state.json")))
                self._run(tmp, ["menu", "prev"])
            finally:
                main.save_state = real
        self.assertEqual(writes, [("a.epbk", 0)])

    def test_page_past_the_end_opens_at_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._two_books(tmp)
            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                json.dump({"book": "a.epbk", "page": 9}, handle)
            screens = self._run(tmp, ["menu"])
            with open(os.path.join(tmp, "state.json"), encoding="utf-8") as handle:
                saved = json.load(handle)
        self.assertEqual(screens, [("a.epbk", None), ("a.epbk", 0)])
        self.assertEqual(saved, {"book": "a.epbk", "page": 0})

    def test_packbits_page_is_the_stored_bytes(self):
        run = 128
        payload = bytes([257 - run, 0xA0]) * (PAGE // run)
        dst = bytearray(PAGE)
        main.packbits_into(payload, dst)
        self.assertEqual(dst[0], 0xA0)
        self.assertEqual(dst[-1], 0xA0)
        self.assertEqual(bytes(main.partial_image(dst, 1)[:1]), b"\x5f")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "a.epbk")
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
            main.run(root=tmp, presses=["menu"], screens=[], panel=panel)
        self.assertEqual(panel.calls[3][1], b"\xa0")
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
            armed = main.make_pins()
            self.assertEqual([name for name, _pin in armed], ["next", "prev", "menu", "back"])
            for _name, pin in armed:
                self.assertEqual(pin.trigger, machine.Pin.IRQ_FALLING)
            main.pressed["name"] = None
            armed[0][1].handler(armed[0][1])
            self.assertEqual(main.pressed["name"], "next")
        finally:
            sys.modules.pop("machine", None)
            main.pressed["name"] = None

        def drive(during_paint):
            pins = [(name, FakePin()) for name in ("next", "prev", "menu", "back")]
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

            with tempfile.TemporaryDirectory() as tmp:
                for name in ("a.epbk", "b.epbk", "c.epbk"):
                    _book(os.path.join(tmp, name), (0x11,))
                screens = _run_latched(tmp, _Panel(), pins)
            self.assertEqual(screens, [("a.epbk", None), ("b.epbk", None)])

        # Down and up during the paint. The pin is high again before poll.
        drive(lambda pin: pin.fall(release=True))
        # Still held after the falling edge. The latch and the low level are one press.
        drive(lambda pin: pin.fall(release=False))
        # Held with no edge. The idle 1-to-0 sample still moves once.
        drive(lambda pin: setattr(pin, "level", 0))

    def test_main_has_no_radio_or_sleep(self):
        path = os.path.join(ROOT, "firmware", "main.py")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        for word in (
            "lightsleep", "deepsleep", "network", "wifi", "update",
            "sync", "tls", "setup_ap", "boot",
        ):
            self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
