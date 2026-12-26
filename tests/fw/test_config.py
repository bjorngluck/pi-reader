"""full_every from config.json, and the portrait list rotation."""
import io
import json
import os
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

from PIL import Image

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


def _run(root, presses):
    panel = Panel()
    out = io.StringIO()
    with redirect_stdout(out):
        main.run(root=root, presses=presses, screens=[], panel=panel)
    return panel.calls, out.getvalue()


class ConfigTests(unittest.TestCase):
    def _presses(self, turns):
        keys = ["menu"]
        for i in range(turns):
            keys.append("next" if i % 2 == 0 else "prev")
        return keys

    def _after_open(self, calls):
        """Turns after the open. One text size opens on the first menu press."""
        paints = [call for call in calls if call != "sleep"]
        for i, call in enumerate(paints):
            if isinstance(call, tuple) and call[0] == "display_partial":
                return paints[i + 1:]
        self.fail("book did not open")

    def test_missing_file_is_every_10(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "books")
            os.makedirs(folder)
            _book(os.path.join(folder, "a.s17.epbk"), (0xA0, 0xA1))
            calls, text = _run(tmp, self._presses(11))
        rest = self._after_open(calls)
        self.assertEqual(len(rest), 12)
        self.assertTrue(all(call[0] == "display_partial" for call in rest[:10]))
        self.assertEqual(rest[10], "init")
        self.assertEqual(rest[11][0], "display_epbk")
        self.assertEqual(text.strip(), "full_every 10\nmark none")

    def test_full_every_3_is_full_on_the_fourth_turn(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "books")
            os.makedirs(folder)
            _book(os.path.join(folder, "a.s17.epbk"), (0xA0, 0xA1))
            with open(os.path.join(tmp, "config.json"), "w", encoding="utf-8") as handle:
                json.dump({"full_every": 3, "other": 9}, handle)
            calls, text = _run(tmp, self._presses(4))
        rest = self._after_open(calls)
        self.assertTrue(all(call[0] == "display_partial" for call in rest[:3]))
        self.assertEqual(rest[3], "init")
        self.assertEqual(rest[4][0], "display_epbk")
        self.assertEqual(text.strip(), "mark none")

    def test_bad_json_is_every_10(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "books")
            os.makedirs(folder)
            _book(os.path.join(folder, "a.s17.epbk"), (0xA0, 0xA1))
            with open(os.path.join(tmp, "config.json"), "w", encoding="utf-8") as handle:
                handle.write("{")
            calls, text = _run(tmp, self._presses(11))
        rest = self._after_open(calls)
        self.assertTrue(all(call[0] == "display_partial" for call in rest[:10]))
        self.assertEqual(rest[10], "init")
        self.assertEqual(rest[11][0], "display_epbk")
        self.assertEqual(text.strip(), "full_every 10\nmark none")

    def test_rotated_list_matches_pil(self):
        portrait = bytearray(PAGE)
        portrait[0] = 0x80
        portrait[59] = 0x01
        portrait[60 * 100 + 10] = 0xAA
        portrait[60 * 799 + 30] = 0x0F
        img = Image.frombytes("1", (480, 800), bytes(portrait))
        rot90 = img.transpose(Image.Transpose.ROTATE_90)
        expect = rot90.transpose(Image.Transpose.ROTATE_180)
        rot270 = img.transpose(Image.Transpose.ROTATE_270)
        self.assertEqual(expect.tobytes(), rot270.tobytes())
        self.assertNotEqual(expect.tobytes(), rot90.tobytes())
        self.assertEqual(bytes(main.rotate270(portrait)), expect.tobytes())
        saved = main.portrait_text
        saved_menu = main.menu_portrait
        main.portrait_text = lambda lines: portrait
        main.menu_portrait = lambda names, cursor: portrait
        try:
            screens = (
                main.list_image(["a.epbk", "b.epbk"], 0),
                main.text_image(["no books"]),
                main.text_image(["no sd card"]),
            )
        finally:
            main.portrait_text = saved
            main.menu_portrait = saved_menu
        for got in screens:
            self.assertEqual(bytes(got), expect.tobytes())
            turned = Image.frombytes("1", (800, 480), bytes(got)).transpose(
                Image.Transpose.ROTATE_180
            )
            self.assertEqual(turned.tobytes(), rot90.tobytes())

    def test_device_rotate_is_viper(self):
        path = os.path.join(ROOT, "firmware", "main.py")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("@micropython.viper", text)
        self.assertIn("def _rotate270_into", text)
        self.assertIn("def _rotate270_py", text)


if __name__ == "__main__":
    unittest.main()
