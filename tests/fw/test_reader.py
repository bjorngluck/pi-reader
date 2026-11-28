"""Two books: list, open, turn, back, open the other. Nine screens."""
import os
import struct
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware"))

import main

PAGE = 48000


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


class Panel:
    def __init__(self):
        self.calls = []

    def display(self, image):
        self.calls.append(("display", bytes(image[:1])))

    def display_epbk(self, image):
        self.calls.append(("display_epbk", bytes(image[:1])))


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
        kinds = [kind for kind, _blob in panel.calls]
        self.assertEqual(kinds, [
            "display", "display", "display",
            "display_epbk", "display_epbk", "display_epbk",
            "display", "display",
            "display_epbk",
        ])
        pages = [blob for kind, blob in panel.calls if kind == "display_epbk"]
        self.assertEqual(pages, [b"\xa0", b"\xa1", b"\xa0", b"\xb0"])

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
